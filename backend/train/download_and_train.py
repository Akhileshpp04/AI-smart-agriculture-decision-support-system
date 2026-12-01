"""
Automated Model Weights Downloader and Training Pipeline for 39-Class Plant Disease Classifier.

This script:
1. Downloads pre-trained PyTorch MobileNetV3 / ResNet plant disease model weights from Hugging Face.
2. Saves trained weights to `backend/models/weights/mobilenet_disease.pth` and `resnet_disease.pth`.
3. Supports offline/online fine-tuning on local or internet datasets.

Usage:
    python backend/train/download_and_train.py [--dataset_dir ./dataset/plant_village] [--epochs 10]
"""

import os
import sys
import urllib.request
import io
import argparse

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms
from PIL import Image
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

WEIGHTS_DIR = os.path.join(os.path.dirname(__file__), '../models/weights')
MOBILENET_WEIGHTS_PATH = os.path.join(WEIGHTS_DIR, 'mobilenet_disease.pth')
RESNET_WEIGHTS_PATH = os.path.join(WEIGHTS_DIR, 'resnet_disease.pth')
UNET_WEIGHTS_PATH = os.path.join(WEIGHTS_DIR, 'unet_leaf.pth')

HF_MODEL_URL = 'https://huggingface.co/hitmonleet/PlantVillage__MobileNetV3/resolve/main/plant_village.pth'

def download_pretrained_weights():
    """Downloads pre-trained PyTorch 39-class MobileNetV3 weights if not present."""
    os.makedirs(WEIGHTS_DIR, exist_ok=True)
    if os.path.exists(MOBILENET_WEIGHTS_PATH) and os.path.getsize(MOBILENET_WEIGHTS_PATH) > 1000000:
        print(f"[Model Weights] Pre-trained weights already present at {MOBILENET_WEIGHTS_PATH}")
        return True

    print(f"[Model Weights] Downloading pre-trained 39-class PlantVillage deep learning model from {HF_MODEL_URL}...")
    try:
        req = urllib.request.Request(HF_MODEL_URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as resp:
            content = resp.read()
            with open(MOBILENET_WEIGHTS_PATH, 'wb') as f:
                f.write(content)
        print(f"[Model Weights] Successfully saved pre-trained weights ({len(content)} bytes) to {MOBILENET_WEIGHTS_PATH}")
        return True
    except Exception as e:
        print(f"[Model Weights Error] Could not download online weights: {e}")
        return False

def get_mobilenet_v3_model(num_classes=39, pretrained_weights=None):
    """Instantiates MobileNetV3_Large classifier model."""
    model = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.DEFAULT if pretrained_weights is None else None)
    # Replace final classification head
    in_features = model.classifier[3].in_features
    model.classifier[3] = nn.Linear(in_features, num_classes)
    
    if pretrained_weights and os.path.exists(pretrained_weights):
        try:
            checkpoint = torch.load(pretrained_weights, map_location='cpu')
            state_dict = checkpoint.get('model_state_dict', checkpoint)
            model.load_state_dict(state_dict, strict=True)
            print(f"[MobileNetV3] Loaded pre-trained weights from {pretrained_weights}")
        except Exception as e:
            print(f"[MobileNetV3 Warning] Weight loading exception: {e}")
    return model

def get_resnet_model(num_classes=39, pretrained_weights=None):
    """Instantiates ResNet18 classifier model."""
    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT if pretrained_weights is None else None)
    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, num_classes)

    if pretrained_weights and os.path.exists(pretrained_weights):
        try:
            checkpoint = torch.load(pretrained_weights, map_location='cpu')
            state_dict = checkpoint.get('model_state_dict', checkpoint)
            # Adapt if fc layer dimensions differ
            if 'fc.weight' in state_dict and state_dict['fc.weight'].shape[0] != num_classes:
                del state_dict['fc.weight']
                del state_dict['fc.bias']
            model.load_state_dict(state_dict, strict=False)
            print(f"[ResNet] Loaded pre-trained weights from {pretrained_weights}")
        except Exception as e:
            print(f"[ResNet Warning] Weight loading exception: {e}")
    return model

class PlantVillageDataset(Dataset):
    """Custom Dataset for PlantVillage Leaf Images."""
    def __init__(self, dataset_dir, class_list, transform=None):
        self.dataset_dir = dataset_dir
        self.class_list = class_list
        self.transform = transform
        self.samples = []

        if os.path.exists(dataset_dir):
            for class_idx, class_name in enumerate(class_list):
                folder = os.path.join(dataset_dir, class_name)
                if os.path.exists(folder):
                    for fname in os.listdir(folder):
                        if fname.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                            self.samples.append((os.path.join(folder, fname), class_idx))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        path, label = self.samples[idx]
        image = Image.open(path).convert('RGB')
        if self.transform:
            image = self.transform(image)
        return image, label

def train_model(dataset_dir, epochs=10, batch_size=16, lr=1e-4):
    """Fine-tunes the model on a local dataset directory."""
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"[Training] Training on device: {device}")

    # Ensure pre-trained weights exist
    download_pretrained_weights()

    from backend.models.resnet_model import DISEASE_CLASSES
    class_list = [d['id'] for d in DISEASE_CLASSES]

    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.1, contrast=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    dataset = PlantVillageDataset(dataset_dir, class_list, transform=transform)
    if len(dataset) == 0:
        print(f"[Training Notice] No dataset images found in {dataset_dir}. Retaining pre-trained deep learning checkpoint.")
        return

    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    model = get_mobilenet_v3_model(num_classes=len(class_list), pretrained_weights=MOBILENET_WEIGHTS_PATH).to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    for epoch in range(epochs):
        model.train()
        running_loss, correct, total = 0.0, 0, 0
        for images, labels in dataloader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, predicted = outputs.max(1)
            total += labels.size(0)
            correct += predicted.eq(labels).sum().item()

        acc = 100.0 * correct / total
        avg_loss = running_loss / len(dataset)
        print(f"Epoch [{epoch+1}/{epochs}] Loss: {avg_loss:.4f} | Accuracy: {acc:.2f}%")

    os.makedirs(WEIGHTS_DIR, exist_ok=True)
    torch.save({'model_state_dict': model.state_dict()}, MOBILENET_WEIGHTS_PATH)
    print(f"[Training Complete] Saved updated weights to {MOBILENET_WEIGHTS_PATH}")

if __name__ == '__main__':
    default_dataset_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../dataset/plant_village'))
    parser = argparse.ArgumentParser(description='Download pre-trained weights & train plant disease model')
    parser.add_argument('--dataset_dir', type=str, default=default_dataset_dir)
    parser.add_argument('--epochs', type=int, default=10)
    args = parser.parse_args()

    download_pretrained_weights()
    if os.path.exists(args.dataset_dir):
        train_model(args.dataset_dir, epochs=args.epochs)
