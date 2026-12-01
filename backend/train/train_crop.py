import os
import json
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms, models
from torchvision.models import MobileNet_V3_Large_Weights


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)

DATASET_DIR = os.path.join(
    BASE_DIR,
    "dataset",
    "plant_village"
)

WEIGHTS_DIR = os.path.join(
    BASE_DIR,
    "backend",
    "models",
    "weights"
)

os.makedirs(WEIGHTS_DIR, exist_ok=True)

OUTPUT_MODEL = os.path.join(
    WEIGHTS_DIR,
    "mobilenet_crop.pth"
)

OUTPUT_CLASSES = os.path.join(
    WEIGHTS_DIR,
    "crop_classes.json"
)


# ============================================================
# 15 CROP MAPPING
# ============================================================

CROP_MAPPING = {

    "apple_scab": "Apple",
    "apple_black_rot": "Apple",
    "apple_cedar_rust": "Apple",
    "apple_healthy": "Apple",

    "blueberry_healthy": "Blueberry",

    "cherry_powdery_mildew": "Cherry",
    "cherry_healthy": "Cherry",

    "corn_cercospora_leaf_spot": "Maize",
    "corn_common_rust": "Maize",
    "corn_northern_leaf_blight": "Maize",
    "corn_healthy": "Maize",

    "grape_black_rot": "Grape",
    "grape_esca": "Grape",
    "grape_leaf_blight": "Grape",
    "grape_healthy": "Grape",

    "citrus_greening": "Citrus",

    "peach_bacterial_spot": "Peach",
    "peach_healthy": "Peach",

    "pepper_bacterial_spot": "Pepper",
    "pepper_healthy": "Pepper",

    "potato_early_blight": "Potato",
    "potato_late_blight": "Potato",
    "potato_healthy": "Potato",

    "raspberry_healthy": "Raspberry",

    "soybean_healthy": "Soybean",

    "squash_powdery_mildew": "Squash",

    "strawberry_leaf_scorch": "Strawberry",
    "strawberry_healthy": "Strawberry",

    "tomato_bacterial_spot": "Tomato",
    "tomato_early_blight": "Tomato",
    "tomato_late_blight": "Tomato",
    "tomato_leaf_mold": "Tomato",
    "tomato_septoria_spot": "Tomato",
    "tomato_spider_mites": "Tomato",
    "tomato_target_spot": "Tomato",
    "tomato_yellow_leaf_curl": "Tomato",
    "tomato_mosaic_virus": "Tomato",
    "tomato_healthy": "Tomato",

    "wheat_leaf_rust": "Wheat"
}


# ============================================================
# CREATE CROP DATASET
# ============================================================

print("=" * 60)
print("CREATING CROP CLASSIFIER DATASET")
print("=" * 60)

if not os.path.exists(DATASET_DIR):
    raise FileNotFoundError(
        f"Dataset not found:\n{DATASET_DIR}"
    )


crop_root = os.path.join(
    BASE_DIR,
    "dataset",
    "crop_classifier"
)

os.makedirs(crop_root, exist_ok=True)


# ============================================================
# COPY IMAGES INTO CROP FOLDERS
# ============================================================

from shutil import copy2


for disease_folder, crop_name in CROP_MAPPING.items():

    source_dir = os.path.join(
        DATASET_DIR,
        disease_folder
    )

    if not os.path.exists(source_dir):
        print(
            f"[WARNING] Missing folder: {disease_folder}"
        )
        continue

    destination_dir = os.path.join(
        crop_root,
        crop_name
    )

    os.makedirs(destination_dir, exist_ok=True)

    files = [
        f for f in os.listdir(source_dir)
        if f.lower().endswith(
            (".jpg", ".jpeg", ".png", ".webp")
        )
    ]

    print(
        f"{disease_folder:35s} -> "
        f"{crop_name:12s} : {len(files)} images"
    )

    for filename in files:

        source_file = os.path.join(
            source_dir,
            filename
        )

        destination_file = os.path.join(
            destination_dir,
            disease_folder + "_" + filename
        )

        if not os.path.exists(destination_file):
            copy2(
                source_file,
                destination_file
            )


# ============================================================
# TRANSFORMS
# ============================================================

train_transform = transforms.Compose([
    transforms.Resize((224, 224)),

    transforms.RandomHorizontalFlip(),

    transforms.RandomRotation(15),

    transforms.ColorJitter(
        brightness=0.2,
        contrast=0.2,
        saturation=0.2,
        hue=0.05
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


val_transform = transforms.Compose([
    transforms.Resize((224, 224)),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


# ============================================================
# LOAD DATASET
# ============================================================

print("\nLoading crop dataset...")

full_dataset = datasets.ImageFolder(
    crop_root,
    transform=train_transform
)

print(
    f"Total images: {len(full_dataset)}"
)

print(
    f"Number of crops: {len(full_dataset.classes)}"
)

print(
    "Crops:",
    full_dataset.classes
)


# ============================================================
# SAVE CROP CLASS NAMES
# ============================================================

with open(
    OUTPUT_CLASSES,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        full_dataset.classes,
        f,
        indent=4
    )

print(
    f"\nCrop classes saved to:\n{OUTPUT_CLASSES}"
)


# ============================================================
# TRAIN / VALIDATION SPLIT
# ============================================================

total_size = len(full_dataset)

train_size = int(
    total_size * 0.8
)

val_size = total_size - train_size


train_dataset, val_dataset = random_split(
    full_dataset,
    [train_size, val_size],
    generator=torch.Generator().manual_seed(42)
)


# ============================================================
# VALIDATION TRANSFORM
# ============================================================

val_dataset.dataset.transform = val_transform


# ============================================================
# DATALOADERS
# ============================================================

BATCH_SIZE = 32

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=0
)

val_loader = DataLoader(
    val_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=0
)


# ============================================================
# DEVICE
# ============================================================

device = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)

print(
    f"\nTraining device: {device}"
)


# ============================================================
# MOBILE NET V3
# ============================================================

print("\nCreating MobileNetV3 model...")

model = models.mobilenet_v3_large(
    weights=MobileNet_V3_Large_Weights.DEFAULT
)


# Number of crop classes

num_classes = len(
    full_dataset.classes
)


in_features = model.classifier[3].in_features


model.classifier[3] = nn.Linear(
    in_features,
    num_classes
)


model = model.to(device)


# ============================================================
# LOSS / OPTIMIZER
# ============================================================

criterion = nn.CrossEntropyLoss()

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=0.0001,
    weight_decay=0.0001
)


# ============================================================
# TRAINING
# ============================================================

EPOCHS = 8


best_accuracy = 0.0


print("\n")
print("=" * 60)
print("STARTING CROP CLASSIFIER TRAINING")
print("=" * 60)


for epoch in range(EPOCHS):

    # --------------------------------------------------------
    # TRAIN
    # --------------------------------------------------------

    model.train()

    running_loss = 0.0

    correct = 0

    total = 0


    for images, labels in train_loader:

        images = images.to(device)

        labels = labels.to(device)


        optimizer.zero_grad()


        outputs = model(images)


        loss = criterion(
            outputs,
            labels
        )


        loss.backward()


        optimizer.step()


        running_loss += (
            loss.item()
            * images.size(0)
        )


        _, predicted = torch.max(
            outputs,
            1
        )


        total += labels.size(0)

        correct += (
            predicted == labels
        ).sum().item()


    train_loss = (
        running_loss / total
    )

    train_accuracy = (
        correct / total
    ) * 100


    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    model.eval()

    correct = 0

    total = 0

    val_loss_total = 0.0


    with torch.no_grad():

        for images, labels in val_loader:

            images = images.to(device)

            labels = labels.to(device)


            outputs = model(images)


            loss = criterion(
                outputs,
                labels
            )


            val_loss_total += (
                loss.item()
                * images.size(0)
            )


            _, predicted = torch.max(
                outputs,
                1
            )


            total += labels.size(0)

            correct += (
                predicted == labels
            ).sum().item()


    val_loss = (
        val_loss_total / total
    )

    val_accuracy = (
        correct / total
    ) * 100


    print(
        f"Epoch {epoch + 1}/{EPOCHS} | "
        f"Train Loss: {train_loss:.4f} | "
        f"Train Acc: {train_accuracy:.2f}% | "
        f"Val Loss: {val_loss:.4f} | "
        f"Val Acc: {val_accuracy:.2f}%"
    )


    # --------------------------------------------------------
    # SAVE BEST MODEL
    # --------------------------------------------------------

    if val_accuracy > best_accuracy:

        best_accuracy = val_accuracy

        torch.save(
            {
                "model_state_dict": model.state_dict(),
                "classes": full_dataset.classes,
                "num_classes": num_classes,
                "model_architecture": "MobileNetV3-Large",
                "best_val_accuracy": best_accuracy
            },
            OUTPUT_MODEL
        )


        print(
            f"  ✓ Best model saved "
            f"({best_accuracy:.2f}%)"
        )


# ============================================================
# FINISHED
# ============================================================

print("\n")
print("=" * 60)
print("CROP CLASSIFIER TRAINING COMPLETE")
print("=" * 60)

print(
    f"Best validation accuracy: "
    f"{best_accuracy:.2f}%"
)

print(
    f"Model saved at:\n{OUTPUT_MODEL}"
)

print(
    f"Classes saved at:\n{OUTPUT_CLASSES}"
)