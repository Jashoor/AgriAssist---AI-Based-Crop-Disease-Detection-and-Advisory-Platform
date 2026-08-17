import os, io
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

try:
    import torch
    import torch.nn as nn
    from torchvision import models, transforms
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

NUM_CLASSES = 38

if TORCH_AVAILABLE:
    TRANSFORM = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

def build_efficientnet_b0(num_classes=NUM_CLASSES):
    if not TORCH_AVAILABLE:
        return None
    m = models.efficientnet_b0(weights=None)
    m.classifier[1] = nn.Linear(m.classifier[1].in_features, num_classes)
    return m

def load_efficientnet_b0(model_path=None):
    if not TORCH_AVAILABLE:
        return None
    m = build_efficientnet_b0()
    if model_path and os.path.exists(model_path):
        m.load_state_dict(torch.load(model_path, map_location="cpu"))
    m.eval()
    return m

def predict_efficientnet_b0(model, image_bytes: bytes):
    if not TORCH_AVAILABLE or model is None:
        return None
    from PIL import Image
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = TRANSFORM(image).unsqueeze(0)
    with torch.no_grad():
        return torch.softmax(model(tensor), dim=1).squeeze(0)
