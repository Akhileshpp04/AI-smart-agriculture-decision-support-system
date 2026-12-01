import os

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms


# ============================================================
# SETTINGS
# ============================================================

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "weights",
    "leaf_gate.pth"
)

IMAGE_SIZE = 224

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ============================================================
# GLOBAL MODEL
# ============================================================

_leaf_gate_model = None


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

LEAF_GATE_TRANSFORM = transforms.Compose([
    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ============================================================
# LOAD MODEL
# ============================================================

def load_leaf_gate_model():

    global _leaf_gate_model

    if _leaf_gate_model is not None:
        return _leaf_gate_model

    if not os.path.exists(MODEL_PATH):
        print(
            f"[Leaf Gate] Model not found: {MODEL_PATH}"
        )
        return None

    try:

        # Same architecture used during training
        model = models.mobilenet_v3_small(
            weights=None
        )

        model.classifier[3] = nn.Linear(
            model.classifier[3].in_features,
            2
        )

        checkpoint = torch.load(
            MODEL_PATH,
            map_location=DEVICE
        )

        # Our training script saved a dictionary
        if isinstance(checkpoint, dict):

            if "model_state_dict" in checkpoint:
                state_dict = checkpoint["model_state_dict"]

            else:
                state_dict = checkpoint

        else:
            state_dict = checkpoint

        model.load_state_dict(
            state_dict,
            strict=True
        )

        model.to(DEVICE)
        model.eval()

        _leaf_gate_model = model

        print(
            f"[Leaf Gate] Model loaded successfully: {MODEL_PATH}"
        )

        return _leaf_gate_model

    except Exception as e:

        print(
            f"[Leaf Gate] Model loading error: {e}"
        )

        return None


# ============================================================
# LEAF / NOT-LEAF PREDICTION
# ============================================================

def check_leaf_image(pil_img):

    model = load_leaf_gate_model()

    if model is None:

        return {
            "success": False,
            "is_leaf": False,
            "confidence": 0.0,
            "message": "Leaf validation model could not be loaded."
        }

    try:

        image = pil_img.convert("RGB")

        tensor = LEAF_GATE_TRANSFORM(image)

        tensor = tensor.unsqueeze(0).to(DEVICE)

        with torch.no_grad():

            output = model(tensor)

            probabilities = torch.softmax(
                output,
                dim=1
            )[0]

        # ImageFolder creates classes alphabetically:
        #
        # 0 = leaf
        # 1 = not_leaf
        #
        leaf_probability = float(
            probabilities[0].item()
        )

        not_leaf_probability = float(
            probabilities[1].item()
        )

        is_leaf = leaf_probability >= 0.60

        if is_leaf:

            message = "Leaf image detected."

        else:

            message = "Please upload a clear plant leaf image."

        print(
            "\n=========================================="
        )
        print(
            "             LEAF GATE"
        )
        print(
            "=========================================="
        )
        print(
            f"Leaf probability     : {leaf_probability * 100:.2f}%"
        )
        print(
            f"Not-leaf probability: {not_leaf_probability * 100:.2f}%"
        )
        print(
            f"Result               : "
            f"{'LEAF' if is_leaf else 'NOT LEAF'}"
        )
        print(
            "==========================================\n"
        )

        return {
            "success": True,
            "is_leaf": is_leaf,
            "confidence": round(
                leaf_probability if is_leaf
                else not_leaf_probability,
                4
            ),
            "leaf_probability": round(
                leaf_probability,
                4
            ),
            "not_leaf_probability": round(
                not_leaf_probability,
                4
            ),
            "message": message
        }

    except Exception as e:

        print(
            f"[Leaf Gate] Prediction error: {e}"
        )

        return {
            "success": False,
            "is_leaf": False,
            "confidence": 0.0,
            "message": "Unable to validate the uploaded image."
        }