import os
import argparse
import random
import sys

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms
from PIL import Image


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

sys.path.append(PROJECT_ROOT)

from backend.models.resnet_model import DISEASE_CLASSES


# ============================================================
# SETTINGS
# ============================================================

IMAGE_SIZE = 224
NUM_WORKERS = 0          # 0 is safer on Windows
SEED = 42


# ============================================================
# REPRODUCIBILITY
# ============================================================

random.seed(SEED)
torch.manual_seed(SEED)


# ============================================================
# DATASET
# ============================================================

class CropDiseaseDataset(Dataset):

    def __init__(self, samples, transform=None):
        self.samples = samples
        self.transform = transform

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):

        image_path, label = self.samples[index]

        try:
            image = Image.open(image_path).convert("RGB")

            if self.transform:
                image = self.transform(image)

            return image, label

        except Exception as e:
            print(f"\n[Warning] Could not read image: {image_path}")
            print(f"Error: {e}")

            # Return a black image if one image is corrupted
            image = Image.new(
                "RGB",
                (IMAGE_SIZE, IMAGE_SIZE),
                (0, 0, 0)
            )

            if self.transform:
                image = self.transform(image)

            return image, label


# ============================================================
# LOAD IMAGE PATHS
# ============================================================

def load_samples(dataset_dir):

    samples = []

    print("\n[Dataset] Scanning dataset...")

    for class_idx, disease_info in enumerate(DISEASE_CLASSES):

        class_id = disease_info["id"]

        class_folder = os.path.join(
            dataset_dir,
            class_id
        )

        if not os.path.isdir(class_folder):
            print(
                f"[Warning] Missing folder: {class_id}"
            )
            continue

        class_count = 0

        for root, _, files in os.walk(class_folder):

            for filename in files:

                if filename.lower().endswith(
                    (".jpg", ".jpeg", ".png", ".bmp", ".webp")
                ):

                    image_path = os.path.join(
                        root,
                        filename
                    )

                    samples.append(
                        (image_path, class_idx)
                    )

                    class_count += 1

        print(
            f"  {class_idx:02d} | "
            f"{class_id:<35} | "
            f"{class_count}"
        )

    return samples


# ============================================================
# STRATIFIED TRAIN / VALIDATION SPLIT
# ============================================================

def create_stratified_split(
    samples,
    val_split=0.2
):

    class_samples = {}

    for sample in samples:

        image_path, label = sample

        if label not in class_samples:
            class_samples[label] = []

        class_samples[label].append(
            sample
        )

    train_samples = []
    val_samples = []

    rng = random.Random(SEED)

    for label, items in class_samples.items():

        rng.shuffle(items)

        if len(items) <= 1:
            val_count = 0
        else:
            val_count = max(
                1,
                int(len(items) * val_split)
            )

        val_items = items[:val_count]
        train_items = items[val_count:]

        train_samples.extend(train_items)
        val_samples.extend(val_items)

    rng.shuffle(train_samples)
    rng.shuffle(val_samples)

    return train_samples, val_samples


# ============================================================
# CLASS WEIGHTS
# ============================================================

def calculate_class_weights(
    train_samples,
    num_classes
):

    counts = [0] * num_classes

    for _, label in train_samples:
        counts[label] += 1

    print("\n[Class Distribution]")

    for idx, count in enumerate(counts):

        disease_id = DISEASE_CLASSES[idx]["id"]

        print(
            f"  {idx:02d} | "
            f"{disease_id:<35} | "
            f"{count}"
        )

    # Inverse square-root weighting.
    # This helps minority classes without giving
    # extremely large weights to tiny classes.

    weights = []

    for count in counts:

        if count == 0:
            weight = 0.0
        else:
            weight = 1.0 / (count ** 0.5)

        weights.append(weight)

    weights = torch.tensor(
        weights,
        dtype=torch.float32
    )

    # Normalize average weight to approximately 1
    nonzero = weights > 0

    if torch.any(nonzero):

        weights[nonzero] = (
            weights[nonzero]
            / weights[nonzero].mean()
        )

    return weights


# ============================================================
# TRAINING
# ============================================================

def train_resnet(
    dataset_dir,
    epochs=5,
    batch_size=16,
    lr=0.001,
    val_split=0.2,
):

    print("=" * 60)
    print("   PLANT DISEASE CNN MODEL TRAINING PIPELINE")
    print("=" * 60)

    # --------------------------------------------------------
    # DEVICE
    # --------------------------------------------------------

    device = torch.device(
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    print(
        f"[Hardware Setup] Computing Device: {device}"
    )

    if device.type == "cpu":
        print(
            "[Training Mode] CPU optimized / classifier-only"
        )
    else:
        print(
            "[Training Mode] GPU detected"
        )

    # --------------------------------------------------------
    # DATASET PATH
    # --------------------------------------------------------

    dataset_dir = os.path.abspath(dataset_dir)

    print(
        f"[Dataset Path] {dataset_dir}"
    )

    if not os.path.exists(dataset_dir):

        print(
            f"\n[ERROR] Dataset directory does not exist:"
        )

        print(dataset_dir)

        return

    # --------------------------------------------------------
    # LOAD SAMPLES
    # --------------------------------------------------------

    samples = load_samples(
        dataset_dir
    )

    if len(samples) == 0:

        print(
            "\n[ERROR] No images found."
        )

        return

    print(
        f"\n[Dataset Loaded] Total Images: {len(samples)}"
    )

    # --------------------------------------------------------
    # STRATIFIED SPLIT
    # --------------------------------------------------------

    train_samples, val_samples = create_stratified_split(
        samples,
        val_split
    )

    print(
        f"[Training Set]   {len(train_samples)} images"
    )

    print(
        f"[Validation Set] {len(val_samples)} images"
    )

    # --------------------------------------------------------
    # TRANSFORMS
    # --------------------------------------------------------

    train_transform = transforms.Compose([

        transforms.Resize(
            (IMAGE_SIZE, IMAGE_SIZE)
        ),

        transforms.RandomHorizontalFlip(
            p=0.5
        ),

        transforms.RandomRotation(
            10
        ),

        transforms.ColorJitter(
            brightness=0.1,
            contrast=0.1,
            saturation=0.1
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

    val_transform = transforms.Compose([

        transforms.Resize(
            (IMAGE_SIZE, IMAGE_SIZE)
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

    # --------------------------------------------------------
    # DATASETS
    # --------------------------------------------------------

    train_dataset = CropDiseaseDataset(
        train_samples,
        transform=train_transform
    )

    val_dataset = CropDiseaseDataset(
        val_samples,
        transform=val_transform
    )

    # --------------------------------------------------------
    # DATA LOADERS
    # --------------------------------------------------------

    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=NUM_WORKERS,
        pin_memory=False
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=NUM_WORKERS,
        pin_memory=False
    )

    print(
        f"\n[DataLoader] Training Batches: "
        f"{len(train_loader)}"
    )

    print(
        f"[DataLoader] Validation Batches: "
        f"{len(val_loader)}"
    )

    # --------------------------------------------------------
    # MODEL
    # --------------------------------------------------------

    print(
        "\n[Model] Loading MobileNetV3 Large..."
    )

    model = models.mobilenet_v3_large(
        weights=models.MobileNet_V3_Large_Weights.DEFAULT
    )

    # --------------------------------------------------------
    # FREEZE FEATURE EXTRACTOR
    # --------------------------------------------------------

    print(
        "[Model] Freezing MobileNetV3 feature extractor..."
    )

    for parameter in model.features.parameters():
        parameter.requires_grad = False

    # --------------------------------------------------------
    # REPLACE CLASSIFIER
    # --------------------------------------------------------

    in_features = model.classifier[3].in_features

    model.classifier[3] = nn.Linear(
        in_features,
        len(DISEASE_CLASSES)
    )

    model = model.to(device)

    print(
        f"[Model] Number of Classes: "
        f"{len(DISEASE_CLASSES)}"
    )

    print(
        f"[Model] Classifier Input Features: "
        f"{in_features}"
    )

    # --------------------------------------------------------
    # CLASS WEIGHTS
    # --------------------------------------------------------

    class_weights = calculate_class_weights(
        train_samples,
        len(DISEASE_CLASSES)
    )

    class_weights = class_weights.to(device)

    # --------------------------------------------------------
    # LOSS
    # --------------------------------------------------------

    criterion = nn.CrossEntropyLoss(
        weight=class_weights
    )

    # --------------------------------------------------------
    # OPTIMIZER
    # --------------------------------------------------------

    optimizer = optim.Adam(
        model.classifier.parameters(),
        lr=lr
    )

    # --------------------------------------------------------
    # SAVE DIRECTORY
    # --------------------------------------------------------

    save_dir = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "models",
            "weights"
        )
    )

    os.makedirs(
        save_dir,
        exist_ok=True
    )

    save_path = os.path.join(
        save_dir,
        "mobilenet_disease.pth"
    )

    best_val_accuracy = 0.0

    print(
        "\n" + "=" * 60
    )

    print(
        f"STARTING TRAINING FOR {epochs} EPOCHS"
    )

    print(
        "=" * 60
    )

    # ========================================================
    # EPOCH LOOP
    # ========================================================

    for epoch in range(epochs):

        # ----------------------------------------------------
        # TRAINING
        # ----------------------------------------------------

        model.train()

        running_loss = 0.0
        correct = 0
        total = 0

        print(
            f"\n[Epoch {epoch + 1}/{epochs}]"
        )

        print(
            "[Training] Starting..."
        )

        for batch_idx, (images, labels) in enumerate(
            train_loader
        ):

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

            # Show progress every 50 batches

            if (
                batch_idx == 0
                or (batch_idx + 1) % 50 == 0
                or batch_idx + 1 == len(train_loader)
            ):

                current_loss = (
                    running_loss / total
                )

                current_accuracy = (
                    100.0 * correct / total
                )

                print(
                    f"\r  Batch "
                    f"{batch_idx + 1:4d}/"
                    f"{len(train_loader)} | "
                    f"Loss: {current_loss:.4f} | "
                    f"Accuracy: "
                    f"{current_accuracy:.2f}%",
                    end=""
                )

        train_loss = (
            running_loss / total
        )

        train_accuracy = (
            100.0 * correct / total
        )

        print()

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        model.eval()

        val_loss_total = 0.0
        val_correct = 0
        val_total = 0

        print(
            "[Validation] Starting..."
        )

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

                val_total += labels.size(0)

                val_correct += (
                    predicted == labels
                ).sum().item()

        val_loss = (
            val_loss_total / val_total
        )

        val_accuracy = (
            100.0
            * val_correct
            / val_total
        )

        # ----------------------------------------------------
        # PRINT EPOCH RESULTS
        # ----------------------------------------------------

        print(
            "\n--------------------------------------------"
        )

        print(
            f"Epoch: {epoch + 1}/{epochs}"
        )

        print(
            f"Training Loss:   {train_loss:.4f}"
        )

        print(
            f"Training Accuracy: "
            f"{train_accuracy:.2f}%"
        )

        print(
            f"Validation Loss: "
            f"{val_loss:.4f}"
        )

        print(
            f"Validation Accuracy: "
            f"{val_accuracy:.2f}%"
        )

        print(
            "--------------------------------------------"
        )

        # ----------------------------------------------------
        # SAVE BEST MODEL
        # ----------------------------------------------------

        if val_accuracy > best_val_accuracy:

            best_val_accuracy = val_accuracy

            torch.save(
                {
                    "model_state_dict":
                        model.state_dict(),

                    "class_names": [
                        item["id"]
                        for item in DISEASE_CLASSES
                    ],

                    "val_accuracy":
                        val_accuracy
                },
                save_path
            )

            print(
                f"[Model Saved] "
                f"Best model saved!"
            )

            print(
                f"[Model Path] "
                f"{save_path}"
            )

    # ========================================================
    # FINISHED
    # ========================================================

    print(
        "\n" + "=" * 60
    )

    print(
        "TRAINING COMPLETED"
    )

    print(
        "=" * 60
    )

    print(
        f"Best Validation Accuracy: "
        f"{best_val_accuracy:.2f}%"
    )

    print(
        f"Model saved at:"
    )

    print(
        save_path
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Train Plant Disease MobileNetV3 Model"
    )

    parser.add_argument(
        "--dataset_dir",
        type=str,
        default=os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                "..",
                "dataset",
                "plant_village"
            )
        )
    )

    parser.add_argument(
        "--epochs",
        type=int,
        default=5
    )

    parser.add_argument(
        "--batch_size",
        type=int,
        default=16
    )

    parser.add_argument(
        "--lr",
        type=float,
        default=0.001
    )

    parser.add_argument(
        "--val_split",
        type=float,
        default=0.2
    )

    args = parser.parse_args()

    train_resnet(
        dataset_dir=args.dataset_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        val_split=args.val_split
    )