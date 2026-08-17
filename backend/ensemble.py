import os
import io
import json
import random
import numpy as np
from PIL import Image

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

try:
    import torch
    from torchvision import models, transforms as T
    TORCH_AVAILABLE = True
    print("PyTorch + torchvision loaded successfully.")
except ImportError as e:
    TORCH_AVAILABLE = False
    print(f"WARNING: PyTorch/torchvision not available ({e}). Running in MOCK mode.")

# ── Class names: load from saved_models/class_names.json if available,
#    otherwise fall back to the built-in PlantVillage 38-class list ──────────
_BUILTIN_CLASS_NAMES = [
    "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust", "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew", "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot", "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight", "Corn_(maize)___healthy",
    "Grape___Black_rot", "Grape___Esca_(Black_Measles)", "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot", "Peach___healthy",
    "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy",
    "Potato___Early_blight", "Potato___Late_blight", "Potato___healthy",
    "Raspberry___healthy", "Soybean___healthy", "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch", "Strawberry___healthy",
    "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight",
    "Tomato___Leaf_Mold", "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite", "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus", "Tomato___healthy"
]

MODEL_DIR = os.getenv("MODEL_DIR", "saved_models")
_class_names_path = os.path.join(MODEL_DIR, "class_names.json")

if os.path.exists(_class_names_path):
    with open(_class_names_path, "r") as f:
        CLASS_NAMES = json.load(f)
    print(f"Class names loaded from {_class_names_path} ({len(CLASS_NAMES)} classes)")
else:
    CLASS_NAMES = _BUILTIN_CLASS_NAMES
    print(f"Using built-in class names ({len(CLASS_NAMES)} classes)")

DISPLAY_NAMES = {c: c.replace("___", " - ").replace("_", " ") for c in CLASS_NAMES}
NUM_CLASSES   = len(CLASS_NAMES)

TRANSFORM          = None
resnet_model       = None
densenet_model     = None
efficientnet_model = None

if TORCH_AVAILABLE:
    import torch.nn as nn

    TRANSFORM = T.Compose([
        T.Resize((224, 224)),
        T.ToTensor(),
        T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    def _load(builder, path, name):
        model = builder()
        if os.path.exists(path):
            try:
                model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
                print(f"  {name} weights loaded from {path}")
            except Exception as e:
                print(f"  {name} weight load failed ({e}), using random init.")
        else:
            print(f"  {name}: no weights found at {path}, using random init (demo mode).")
        model.eval()
        return model

    def _resnet50():
        m = models.resnet50(weights=None)
        m.fc = nn.Linear(m.fc.in_features, NUM_CLASSES)
        return m

    def _densenet121():
        m = models.densenet121(weights=None)
        m.classifier = nn.Linear(m.classifier.in_features, NUM_CLASSES)
        return m

    def _efficientnet():
        m = models.efficientnet_b0(weights=None)
        m.classifier[1] = nn.Linear(m.classifier[1].in_features, NUM_CLASSES)
        return m

    print("Loading ensemble models...")
    resnet_model       = _load(_resnet50,     os.path.join(MODEL_DIR, "resnet50.pth"),        "ResNet50")
    densenet_model     = _load(_densenet121,  os.path.join(MODEL_DIR, "densenet121.pth"),     "DenseNet121")
    efficientnet_model = _load(_efficientnet, os.path.join(MODEL_DIR, "efficientnet_b0.pth"), "EfficientNetB0")
    print("Models ready.")


def _predict_single(model, image_bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = TRANSFORM(image).unsqueeze(0)
    with torch.no_grad():
        probs = torch.softmax(model(tensor), dim=1).squeeze(0).numpy()
    return probs


def _mock_predict(image_bytes):
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((64, 64))
        arr   = np.array(image, dtype=np.float32)
        seed  = int(arr.mean() * 1000) % (2**31)
        rng   = random.Random(seed)
        idx   = rng.randint(0, NUM_CLASSES - 1)
        conf  = round(rng.uniform(0.72, 0.97), 4)
    except Exception:
        idx  = 29  # Tomato Early blight fallback
        conf = 0.85
    return CLASS_NAMES[idx], conf


def predict_disease(image_bytes: bytes):
    if not TORCH_AVAILABLE:
        raw_class, confidence = _mock_predict(image_bytes)
        return DISPLAY_NAMES[raw_class], confidence, None

    p1 = _predict_single(resnet_model,       image_bytes)
    p2 = _predict_single(densenet_model,     image_bytes)
    p3 = _predict_single(efficientnet_model, image_bytes)
    ensemble = (p1 + p2 + p3) / 3.0

    idx          = int(np.argmax(ensemble))
    confidence   = float(ensemble[idx])
    disease_name = DISPLAY_NAMES[CLASS_NAMES[idx]]

    image     = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    processed = TRANSFORM(image).unsqueeze(0)
    return disease_name, confidence, processed
