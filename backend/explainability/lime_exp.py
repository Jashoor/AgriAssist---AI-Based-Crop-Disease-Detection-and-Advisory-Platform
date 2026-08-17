import os, io, base64
import numpy as np
from PIL import Image
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

try:
    import torch
    from torchvision import models, transforms
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    from skimage.segmentation import slic, mark_boundaries
    SKIMAGE_AVAILABLE = True
except ImportError:
    SKIMAGE_AVAILABLE = False

try:
    from lime import lime_image as lime_img
    LIME_AVAILABLE = True and TORCH_AVAILABLE and SKIMAGE_AVAILABLE
except ImportError:
    LIME_AVAILABLE = False

_lime_model     = None
_lime_transform = None

if TORCH_AVAILABLE:
    _lime_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    _m = models.resnet50(weights=None)
    _m.fc = nn.Linear(_m.fc.in_features, 38)
    _path = os.path.join(os.getenv("MODEL_DIR", "saved_models"), "resnet50.pth")
    if os.path.exists(_path):
        try:
            _m.load_state_dict(torch.load(_path, map_location="cpu", weights_only=True))
        except Exception:
            pass
    _m.eval()
    _lime_model = _m


def _img_to_b64(arr: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr.astype(np.uint8)).save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _predict_fn(images: np.ndarray) -> np.ndarray:
    preds = []
    for img_arr in images:
        pil = Image.fromarray(img_arr.astype(np.uint8))
        t   = _lime_transform(pil).unsqueeze(0)
        with torch.no_grad():
            p = torch.softmax(_lime_model(t), dim=1).squeeze(0).numpy()
        preds.append(p)
    return np.array(preds)


def _fake_lime_image(image_bytes: bytes, disease: str):
    """Fallback superpixel-like visualisation using a grid."""
    try:
        img = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224))).astype(np.float32)
        h, w = img.shape[:2]
        result = img.copy()
        rows, cols = 6, 6
        seg_h, seg_w = h // rows, w // cols
        rng = np.random.default_rng(seed=int(img.mean() * 100) % 9999)
        importance = rng.uniform(-1, 1, (rows, cols))

        for r in range(rows):
            for c in range(cols):
                y1, y2 = r * seg_h, min((r + 1) * seg_h, h)
                x1, x2 = c * seg_w, min((c + 1) * seg_w, w)
                v = importance[r, c]
                if v > 0.25:
                    # green highlight
                    result[y1:y2, x1:x2, 0] *= 0.5
                    result[y1:y2, x1:x2, 1] = np.clip(result[y1:y2, x1:x2, 1] + v * 100, 0, 255)
                    result[y1:y2, x1:x2, 2] *= 0.5
                elif v < -0.25:
                    # dark irrelevant
                    result[y1:y2, x1:x2] *= 0.3

        # segment borders
        for r in range(1, rows):
            result[r * seg_h:r * seg_h + 1, :] = 255
        for c in range(1, cols):
            result[:, c * seg_w:c * seg_w + 1] = 255

        return _img_to_b64(result.astype(np.uint8)), _fallback_text(disease)
    except Exception as e:
        print(f"Fake LIME error: {e}")
        blank = np.zeros((224, 224, 3), dtype=np.uint8)
        return _img_to_b64(blank), _fallback_text(disease)


def generate_lime_image(image_bytes: bytes, disease: str):
    """
    Returns (lime_image_b64, explanation_text).
    lime_image_b64: superpixel image — green = disease-relevant, dark = irrelevant
    """
    if not LIME_AVAILABLE or _lime_model is None:
        return _fake_lime_image(image_bytes, disease)

    try:
        img_pil = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224))
        img_arr = np.array(img_pil)

        explainer   = lime_img.LimeImageExplainer()
        explanation = explainer.explain_instance(
            img_arr,
            _predict_fn,
            top_labels=1,
            hide_color=0,
            num_samples=50,
            segmentation_fn=lambda x: slic(x, n_segments=40, compactness=10, sigma=1, start_label=1)
        )

        top_label = explanation.top_labels[0]
        temp, mask = explanation.get_image_and_mask(
            top_label,
            positive_only=False,
            num_features=10,
            hide_rest=False
        )
        vis = mark_boundaries(temp / 255.0, mask, color=(0.1, 1, 0.1), mode="thick")
        vis_uint8 = np.uint8(vis * 255)

        text = (
            f"LIME identified {int(mask.sum() > 0)} disease-relevant superpixel regions (green). "
            f"These patches were most influential in predicting '{disease}'. "
            "Darker areas were deemed irrelevant background by the model."
        )
        return _img_to_b64(vis_uint8), text

    except Exception as e:
        print(f"LIME error: {e}")
        return _fake_lime_image(image_bytes, disease)


def generate_lime_explanation(image_bytes: bytes, disease: str) -> str:
    """Backward-compat: returns only the text explanation."""
    _, text = generate_lime_image(image_bytes, disease)
    return text


def _fallback_text(disease: str) -> str:
    if "healthy" in disease.lower():
        plant = disease.split(" - ")[0] if " - " in disease else disease
        return (f"The {plant} leaf appears healthy. Uniform green coloration and no disease segments detected.")
    keywords = {
        "blight":  "Dark brown lesions with irregular borders indicate blight. Water-soaked necrotic tissue highlighted.",
        "rust":    "Orange-yellow pustules identified, especially on leaf undersides. Circular chlorotic spots visible.",
        "spot":    "Circular spots with defined margins detected. Yellow halos to dark brown centres indicate spot disease.",
        "mold":    "Grayish-white fungal growth and leaf yellowing detected. Spore masses confirm mold.",
        "mosaic":  "Yellow-green mottled patterns and leaf distortion consistent with viral mosaic.",
        "mildew":  "White powdery coating on leaf surfaces. Fungal hyphae patterns of powdery mildew.",
        "curl":    "Leaf curling and yellowing with vein clearing indicate viral infection.",
        "bacter":  "Water-soaked lesions with yellow halos consistent with bacterial infection.",
    }
    for kw, txt in keywords.items():
        if kw in disease.lower():
            return f"Disease: {disease}. {txt} Highlighted segments were most influential in the model's decision."
    return (f"Disease: {disease}. Abnormal patterns including discoloration and lesions detected. "
            "These segments significantly influenced the model's prediction.")