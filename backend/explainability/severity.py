"""
Disease Severity Detection
Uses the GradCAM activation map to estimate the percentage of leaf area infected.
Severity levels: Mild / Moderate / Severe / Critical
"""
import io
import numpy as np
from PIL import Image

try:
    import torch
    import torch.nn.functional as F
    from torchvision import models, transforms
    import torch.nn as nn
    import cv2
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

import os

_sev_model     = None
_sev_transform = None

if TORCH_AVAILABLE:
    _sev_transform = transforms.Compose([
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
    _sev_model = _m


def _severity_label(pct: float) -> tuple:
    """Return (severity_label, color_emoji, description) based on infected %."""
    if pct <= 0:
        return "None", "✅", "No visible infection detected"
    elif pct < 15:
        return "Mild", "🟢", "Early stage — limited leaf area affected"
    elif pct < 35:
        return "Moderate", "🟡", "Noticeable infection — act within 3–5 days"
    elif pct < 60:
        return "Severe", "🔴", "Significant infection — immediate treatment required"
    else:
        return "Critical", "🚨", "Extensive infection — plant may be beyond recovery"


def _estimate_from_image(image_bytes: bytes, disease: str) -> float:
    """
    Pixel-ratio fallback:
    Segments non-green / discoloured pixels as 'infected' using HSV colour space.
    """
    try:
        img = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224)))

        if TORCH_AVAILABLE:
            img_cv  = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
            hsv     = cv2.cvtColor(img_cv, cv2.COLOR_BGR2HSV)
            # Healthy green range
            lower_green = np.array([25, 40, 40])
            upper_green = np.array([90, 255, 255])
            green_mask  = cv2.inRange(hsv, lower_green, upper_green)
            total       = img.shape[0] * img.shape[1]
            green_pct   = green_mask.sum() / 255 / total
            infected_pct = max(0.0, min(100.0, (1.0 - green_pct) * 100))
        else:
            # Pure numpy: count pixels where green channel is NOT dominant
            r, g, b    = img[:,:,0].astype(float), img[:,:,1].astype(float), img[:,:,2].astype(float)
            green_dom  = (g > r * 1.1) & (g > b * 1.1) & (g > 60)
            total      = img.shape[0] * img.shape[1]
            infected_pct = max(0.0, min(100.0, (1.0 - green_dom.sum() / total) * 100))

        # Clamp to realistic range — background/brown stems inflate the number
        infected_pct = min(infected_pct, 85.0)
        return round(infected_pct, 1)
    except Exception as e:
        print(f"Severity pixel-ratio error: {e}")
        return 30.0   # safe fallback


def _estimate_from_gradcam(image_bytes: bytes, disease: str) -> float:
    """
    Uses the GradCAM activation map.
    Pixels with activation > threshold are counted as 'infected area'.
    """
    if not TORCH_AVAILABLE or _sev_model is None:
        return _estimate_from_image(image_bytes, disease)

    try:
        image        = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        input_tensor = _sev_transform(image).unsqueeze(0)

        activations, gradients = {}, {}
        def fwd_hook(m, i, o):   activations["feat"] = o.detach()
        def bwd_hook(m, gi, go): gradients["grad"]   = go[0].detach()

        target_layer = _sev_model.layer4[-1].conv3
        h1 = target_layer.register_forward_hook(fwd_hook)
        h2 = target_layer.register_full_backward_hook(bwd_hook)

        output    = _sev_model(input_tensor)
        class_idx = output.argmax(dim=1).item()
        _sev_model.zero_grad()
        one_hot = torch.zeros_like(output)
        one_hot[0][class_idx] = 1
        output.backward(gradient=one_hot)

        h1.remove(); h2.remove()

        weights = gradients["grad"].mean(dim=[2, 3], keepdim=True)
        cam = F.relu((weights * activations["feat"]).sum(dim=1, keepdim=True))
        cam = F.interpolate(cam, size=(224, 224), mode="bilinear", align_corners=False)
        cam = cam.squeeze().numpy()
        cam = (cam - cam.min()) / (cam.max() - cam.min() + 1e-8)

        # Threshold at 0.4 — pixels above this are "activated" (diseased)
        threshold        = 0.40
        infected_pixels  = (cam > threshold).sum()
        total_pixels     = cam.size
        infected_pct     = round((infected_pixels / total_pixels) * 100, 1)

        return min(infected_pct, 90.0)

    except Exception as e:
        print(f"GradCAM severity error: {e}")
        return _estimate_from_image(image_bytes, disease)


def detect_severity(image_bytes: bytes, disease: str) -> dict:
    """
    Main entry point.
    Returns:
      {
        "label":       "Moderate",
        "emoji":       "🟡",
        "percent":     45.2,
        "description": "Noticeable infection — act within 3–5 days",
        "color":       "yellow"    # for frontend styling
      }
    """
    if "healthy" in disease.lower():
        return {
            "label":       "None",
            "emoji":       "✅",
            "percent":     0.0,
            "description": "Plant appears healthy — no infection detected",
            "color":       "green"
        }

    pct   = _estimate_from_gradcam(image_bytes, disease)
    label, emoji, description = _severity_label(pct)

    color_map = {"None": "green", "Mild": "green", "Moderate": "yellow",
                 "Severe": "red", "Critical": "red"}

    return {
        "label":       label,
        "emoji":       emoji,
        "percent":     pct,
        "description": description,
        "color":       color_map.get(label, "yellow")
    }