import os, io, base64
import numpy as np
from PIL import Image
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

try:
    import torch
    import torch.nn.functional as F
    from torchvision import models, transforms
    import cv2
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

TRANSFORM = None
_gradcam_model = None

if TORCH_AVAILABLE:
    import torch.nn as nn
    TRANSFORM = transforms.Compose([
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
    _gradcam_model = _m


def _img_to_b64(arr: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr.astype(np.uint8)).save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _fake_gradcam(image_bytes: bytes):
    """Fallback returning (overlay_b64, heatmap_b64) when torch not available."""
    try:
        img = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224)))
        h, w = img.shape[:2]
        Y, X = np.ogrid[:h, :w]
        cx, cy = w // 2, h // 2
        sigma = min(w, h) * 0.35
        cam = np.exp(-((X - cx)**2 + (Y - cy)**2) / (2 * sigma**2)).astype(np.float32)
        cam_uint8 = np.uint8(255 * cam)

        if TORCH_AVAILABLE:
            heatmap_bgr = cv2.applyColorMap(cam_uint8, cv2.COLORMAP_JET)
            heatmap_rgb = cv2.cvtColor(heatmap_bgr, cv2.COLOR_BGR2RGB)
        else:
            r = np.clip(1.5 - np.abs(4 * cam - 3), 0, 1)
            g = np.clip(1.5 - np.abs(4 * cam - 2), 0, 1)
            b = np.clip(1.5 - np.abs(4 * cam - 1), 0, 1)
            heatmap_rgb = np.uint8(np.stack([r, g, b], axis=-1) * 255)

        overlay = np.uint8(0.6 * img + 0.4 * heatmap_rgb)
        return _img_to_b64(overlay), _img_to_b64(heatmap_rgb)
    except Exception as e:
        print(f"Fake GradCAM error: {e}")
        blank = np.zeros((224, 224, 3), dtype=np.uint8)
        b = _img_to_b64(blank)
        return b, b


def generate_gradcam(image_bytes: bytes, disease: str):
    """
    Returns (overlay_b64, heatmap_b64).
    overlay  = original blended with JET colourmap
    heatmap  = pure JET activation map
    """
    if not TORCH_AVAILABLE or _gradcam_model is None:
        return _fake_gradcam(image_bytes)

    try:
        image        = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image_224    = image.resize((224, 224))
        original_arr = np.array(image_224)
        input_tensor = TRANSFORM(image).unsqueeze(0)

        activations, gradients = {}, {}

        def fwd_hook(m, i, o):   activations["feat"] = o.detach()
        def bwd_hook(m, gi, go): gradients["grad"]   = go[0].detach()

        target_layer = _gradcam_model.layer4[-1].conv3
        h1 = target_layer.register_forward_hook(fwd_hook)
        h2 = target_layer.register_full_backward_hook(bwd_hook)

        output    = _gradcam_model(input_tensor)
        class_idx = output.argmax(dim=1).item()
        _gradcam_model.zero_grad()
        one_hot = torch.zeros_like(output)
        one_hot[0][class_idx] = 1
        output.backward(gradient=one_hot)

        h1.remove(); h2.remove()

        weights = gradients["grad"].mean(dim=[2, 3], keepdim=True)
        cam = F.relu((weights * activations["feat"]).sum(dim=1, keepdim=True))
        cam = F.interpolate(cam, size=(224, 224), mode="bilinear", align_corners=False)
        cam = cam.squeeze().numpy()
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)

        heatmap_bgr = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
        heatmap_rgb = cv2.cvtColor(heatmap_bgr, cv2.COLOR_BGR2RGB)
        overlay     = np.uint8(0.6 * original_arr + 0.4 * heatmap_rgb)

        return _img_to_b64(overlay), _img_to_b64(heatmap_rgb)

    except Exception as e:
        print(f"GradCAM error: {e}")
        return _fake_gradcam(image_bytes)