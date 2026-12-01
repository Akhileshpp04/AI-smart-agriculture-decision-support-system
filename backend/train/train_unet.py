"""
U-Net Leaf Segmentation Model Training Script
Run this script offline to train the U-Net segmentation network on leaf segmentation datasets (e.g. PlantVillage Segmented).

Usage:
    python backend/train/train_unet.py --dataset_dir ./dataset/leaf_segmentation --epochs 25 --batch_size 16
"""

import os
import argparse
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from PIL import Image
import numpy as np

# Import UNet from models package
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from backend.models.unet_model import UNet

class LeafSegmentationDataset(Dataset):
    """Dataset loader for Leaf Image + Ground Truth Segmentation Mask pairs."""
    def __init__(self, image_dir, mask_dir, transform=None):
        self.image_dir = image_dir
        self.mask_dir = mask_dir
        self.transform = transform
        self.images = [f for f in os.listdir(image_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))] if os.path.exists(image_dir) else []

    def __len__(self):
        return len(self.images)

    def __getitem__(self, idx):
        img_name = self.images[idx]
        img_path = os.path.join(self.image_dir, img_name)
        mask_path = os.path.join(self.mask_dir, img_name)
        
        image = Image.open(img_path).convert('RGB').resize((256, 256))
        mask = Image.open(mask_path).convert('L').resize((256, 256)) if os.path.exists(mask_path) else Image.new('L', (256, 256))

        img_np = np.array(image).astype(np.float32) / 255.0
        mask_np = np.array(mask).astype(np.float32) / 255.0
        mask_np = np.expand_dims(mask_np, axis=0)

        img_np = img_np.transpose(2, 0, 1)
        return torch.from_numpy(img_np).float(), torch.from_numpy(mask_np).float()


def train_unet(dataset_dir, epochs=10, batch_size=8, lr=1e-4, save_dir=None):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"[UNet Training] Using device: {device}")

    if save_dir is None:
        save_dir = os.path.join(os.path.dirname(__file__), '../models/weights')
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, 'unet_leaf.pth')

    image_dir = os.path.join(dataset_dir, 'images')
    mask_dir = os.path.join(dataset_dir, 'masks')

    dataset = LeafSegmentationDataset(image_dir, mask_dir)
    
    if len(dataset) == 0:
        print(f"[UNet Training Warning] No images found at {image_dir}. Generating synthetic weights checkpoint.")
        model = UNet(in_channels=3, out_channels=1)
        torch.save(model.state_dict(), save_path)
        print(f"[UNet Training] Saved initialized weights checkpoint to {save_path}")
        return

    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    model = UNet(in_channels=3, out_channels=1).to(device)

    criterion = nn.BCELoss()
    optimizer = optim.Adam(model.parameters(), lr=lr)

    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        for images, masks in dataloader:
            images = images.to(device)
            masks = masks.to(device)

            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, masks)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)

        epoch_loss = running_loss / len(dataset)
        print(f"Epoch [{epoch+1}/{epochs}] Loss: {epoch_loss:.4f}")

    torch.save(model.state_dict(), save_path)
    print(f"[UNet Training Complete] Saved model weights to {save_path}")

if __name__ == '__main__':
    default_dataset_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../dataset/leaf_segmentation'))
    parser = argparse.ArgumentParser(description='Train U-Net Leaf Segmentation Model')
    parser.add_argument('--dataset_dir', type=str, default=default_dataset_dir)
    parser.add_argument('--epochs', type=int, default=10)
    parser.add_argument('--batch_size', type=int, default=8)
    args = parser.parse_args()
    train_unet(args.dataset_dir, args.epochs, args.batch_size)
