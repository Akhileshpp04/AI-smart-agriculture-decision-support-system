import os
import random

import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image


# ============================================================
# SETTINGS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "models", "weights", "mobilenet_disease.pth")

DATASET_FOLDER = os.path.abspath(
    os.path.join(BASE_DIR, "..", "dataset", "plant_village", "tomato_early_blight")
)

EXPECTED_CLASS = "tomato_early_blight"

EXPECTED_INDEX = 29

TEST_IMAGES = 20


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


# ============================================================
# TRANSFORM
# ============================================================

transform = transforms.Compose([
    transforms.Resize((224, 224)),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ============================================================
# FIND IMAGES
# ============================================================

images = []

for root, _, files in os.walk(DATASET_FOLDER):

    for filename in files:

        if filename.lower().endswith(
            (".jpg", ".jpeg", ".png", ".bmp", ".webp")
        ):

            images.append(
                os.path.join(root, filename)
            )


if len(images) == 0:

    print("[ERROR] No images found.")

    raise SystemExit


random.seed(42)

random.shuffle(images)

images = images[:TEST_IMAGES]


print("==============================================")
print("       CLASS ACCURACY TEST")
print("==============================================")

print("Expected class :", EXPECTED_CLASS)
print("Expected index :", EXPECTED_INDEX)
print("Images tested  :", len(images))

print("==============================================")


# ============================================================
# TEST
# ============================================================

correct = 0

for number, image_path in enumerate(
    images,
    start=1
):

    image = Image.open(
        image_path
    ).convert("RGB")

    input_tensor = transform(
        image
    ).unsqueeze(0)

    with torch.no_grad():

        logits = model(
            input_tensor
        )

        probabilities = torch.softmax(
            logits,
            dim=1
        )[0]

    predicted_index = torch.argmax(
        probabilities
    ).item()

    confidence = (
        probabilities[predicted_index].item()
        * 100
    )

    predicted_class = (
        "tomato_early_blight"
        if predicted_index == 29
        else f"index_{predicted_index}"
    )

    is_correct = (
        predicted_index == EXPECTED_INDEX
    )

    if is_correct:
        correct += 1
        result = "CORRECT"
    else:
        result = "WRONG"

    print(
        f"{number:2d}. "
        f"{result:7s} | "
        f"Predicted index: {predicted_index:2d} | "
        f"Confidence: {confidence:6.2f}% | "
        f"{os.path.basename(image_path)}"
    )


# ============================================================
# RESULT
# ============================================================

accuracy = (
    correct / len(images)
) * 100


print()
print("==============================================")
print("              TEST RESULT")
print("==============================================")

print(
    f"Correct: {correct}/{len(images)}"
)

print(
    f"Accuracy: {accuracy:.2f}%"
)

print("==============================================")