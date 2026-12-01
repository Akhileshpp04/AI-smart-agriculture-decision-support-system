import os

import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image


# ============================================================
# PATHS
# ============================================================

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "models",
    "weights",
    "mobilenet_disease.pth"
)

IMAGE_PATH = os.path.join(
    os.path.dirname(__file__),
    "uploads",
    "dataset_tomato_early_blight.jpg"
)


# ============================================================
# 39 CLASS NAMES
# ============================================================

CLASS_NAMES = [
    "apple_scab",
    "apple_black_rot",
    "apple_cedar_rust",
    "apple_healthy",
    "blueberry_healthy",
    "cherry_powdery_mildew",
    "cherry_healthy",
    "corn_cercospora_leaf_spot",
    "corn_common_rust",
    "corn_northern_leaf_blight",
    "corn_healthy",
    "grape_black_rot",
    "grape_esca",
    "grape_leaf_blight",
    "grape_healthy",
    "citrus_greening",
    "peach_bacterial_spot",
    "peach_healthy",
    "pepper_bacterial_spot",
    "pepper_healthy",
    "potato_early_blight",
    "potato_late_blight",
    "potato_healthy",
    "raspberry_healthy",
    "soybean_healthy",
    "squash_powdery_mildew",
    "strawberry_leaf_scorch",
    "strawberry_healthy",
    "tomato_bacterial_spot",
    "tomato_early_blight",
    "tomato_late_blight",
    "tomato_leaf_mold",
    "tomato_septoria_spot",
    "tomato_spider_mites",
    "tomato_target_spot",
    "tomato_yellow_leaf_curl",
    "tomato_mosaic_virus",
    "tomato_healthy",
    "wheat_leaf_rust",
]


# ============================================================
# HEADER
# ============================================================

print("==============================================")
print("       RAW MOBILENETV3 MODEL TEST")
print("==============================================")


# ============================================================
# CHECK MODEL FILE
# ============================================================

if not os.path.exists(MODEL_PATH):

    print("[ERROR] Model not found:")
    print(MODEL_PATH)

    raise SystemExit


# ============================================================
# LOAD MODEL
# ============================================================

model = models.mobilenet_v3_large(
    weights=None
)

in_features = model.classifier[3].in_features

model.classifier[3] = nn.Linear(
    in_features,
    39
)


checkpoint = torch.load(
    MODEL_PATH,
    map_location="cpu"
)


state_dict = checkpoint.get(
    "model_state_dict",
    checkpoint
)


model.load_state_dict(
    state_dict,
    strict=True
)

model.eval()

print("[OK] MobileNetV3 weights loaded")


# ============================================================
# CHECK IMAGE
# ============================================================

if not os.path.exists(IMAGE_PATH):

    print("[ERROR] Image not found:")
    print(IMAGE_PATH)

    raise SystemExit


# ============================================================
# LOAD IMAGE
# ============================================================

image = Image.open(
    IMAGE_PATH
).convert("RGB")

print("[OK] Image loaded:")
print(IMAGE_PATH)

print(
    "Image size:",
    image.size
)


# ============================================================
# PREPROCESSING
# ============================================================

transform = transforms.Compose([

    transforms.Resize(
        (224, 224)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[
            0.485,
            0.456,
            0.406
        ],

        std=[
            0.229,
            0.224,
            0.225
        ]
    )
])


input_tensor = transform(
    image
).unsqueeze(0)


# ============================================================
# PREDICTION
# ============================================================

with torch.no_grad():

    logits = model(
        input_tensor
    )

    probabilities = torch.softmax(
        logits,
        dim=1
    )[0]


# ============================================================
# TOP 10 PREDICTIONS
# ============================================================

values, indices = torch.topk(
    probabilities,
    k=10
)


print()

print("==============================================")
print("              RAW MODEL OUTPUT")
print("==============================================")


for rank, (prob, idx) in enumerate(
    zip(values, indices),
    start=1
):

    class_index = idx.item()

    confidence = (
        prob.item() * 100
    )

    print(
        f"{rank:2d}. "
        f"Index {class_index:2d} | "
        f"{CLASS_NAMES[class_index]:35s} | "
        f"{confidence:.6f}%"
    )


# ============================================================
# FINAL PREDICTION
# ============================================================

print()

print("==============================================")
print("              FINAL PREDICTION")
print("==============================================")


top_index = indices[0].item()

top_confidence = (
    probabilities[top_index].item()
    * 100
)


print(
    "Predicted index :",
    top_index
)

print(
    "Predicted class :",
    CLASS_NAMES[top_index]
)

print(
    "Confidence      :",
    f"{top_confidence:.6f}%"
)

print("==============================================")