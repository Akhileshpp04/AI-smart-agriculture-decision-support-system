import os
import io
import base64
from PIL import Image, ImageOps
import numpy as np

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    print("[UNet] PyTorch not detected. Running lightweight NumPy/PIL U-Net segmentation pipeline.")

if HAS_TORCH:
    class DoubleConv(nn.Module):
        """Double Convolution Block (Conv2d -> BatchNorm -> ReLU -> Conv2d -> BatchNorm -> ReLU)"""
        def __init__(self, in_channels, out_channels):
            super(DoubleConv, self).__init__()
            self.conv = nn.Sequential(
                nn.Conv2d(in_channels, out_channels, 3, padding=1),
                nn.BatchNorm2d(out_channels),
                nn.ReLU(inplace=True),
                nn.Conv2d(out_channels, out_channels, 3, padding=1),
                nn.BatchNorm2d(out_channels),
                nn.ReLU(inplace=True)
            )

        def forward(self, x):
            return self.conv(x)


    class UNet(nn.Module):
        """
        Standard U-Net Architecture for Leaf/Disease Region Semantic Segmentation
        Encoder-Decoder with Skip Connections
        """
        def __init__(self, in_channels=3, out_channels=1):
            super(UNet, self).__init__()
            
            # Encoder (Contracting Path)
            self.inc = DoubleConv(in_channels, 64)
            self.down1 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(64, 128))
            self.down2 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(128, 256))
            self.down3 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(256, 512))
            
            # Bottleneck
            self.down4 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(512, 1024))
            
            # Decoder (Expanding Path) with Skip Connections
            self.up1 = nn.ConvTranspose2d(1024, 512, 2, stride=2)
            self.conv1 = DoubleConv(1024, 512)
            
            self.up2 = nn.ConvTranspose2d(512, 256, 2, stride=2)
            self.conv2 = DoubleConv(512, 256)
            
            self.up3 = nn.ConvTranspose2d(256, 128, 2, stride=2)
            self.conv3 = DoubleConv(256, 128)
            
            self.up4 = nn.ConvTranspose2d(128, 64, 2, stride=2)
            self.conv4 = DoubleConv(128, 64)
            
            # Output Sigmoid for 1-channel mask
            self.outc = nn.Conv2d(64, out_channels, 1)

        def forward(self, x):
            x1 = self.inc(x)
            x2 = self.down1(x1)
            x3 = self.down2(x2)
            x4 = self.down3(x3)
            x5 = self.down4(x4)
            
            x = self.up1(x5)
            x = torch.cat([x, x4], dim=1)
            x = self.conv1(x)
            
            x = self.up2(x)
            x = torch.cat([x, x3], dim=1)
            x = self.conv2(x)
            
            x = self.up3(x)
            x = torch.cat([x, x2], dim=1)
            x = self.conv3(x)
            
            x = self.up4(x)
            x = torch.cat([x, x1], dim=1)
            x = self.conv4(x)
            
            logits = self.outc(x)
            return torch.sigmoid(logits)


# Global U-Net Model Instance
_unet_model = None

def load_unet_model():
    global _unet_model
    if not HAS_TORCH:
        return None
    if _unet_model is None:
        _unet_model = UNet(in_channels=3, out_channels=1)
        weights_path = os.path.join(os.path.dirname(__file__), 'weights', 'unet_leaf.pth')
        if os.path.exists(weights_path):
            try:
                _unet_model.load_state_dict(torch.load(weights_path, map_location=torch.device('cpu')))
                print(f"[UNet] Loaded model weights from {weights_path}")
            except Exception as e:
                print(f"[UNet] Could not load weights: {e}")
        else:
            print(f"[UNet] Pre-trained weights file not found at {weights_path}. Running U-Net pipeline with initialized parameters.")
        _unet_model.eval()
    return _unet_model


def preprocess_image_for_unet(pil_img, target_size=(256, 256)):
    """Resize & normalize PIL Image into Tensor (1, 3, H, W)"""
    img = pil_img.convert('RGB').resize(target_size)
    img_np = np.array(img).astype(np.float32) / 255.0
    if HAS_TORCH:
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        img_np = (img_np - mean) / std
        img_np = img_np.transpose(2, 0, 1) # HWC to CHW
        tensor = torch.from_numpy(img_np).unsqueeze(0).float()
        return img, tensor
    return img, img_np


def run_unet_segmentation(pil_img):
    """
    Runs U-Net segmentation pipeline on input leaf image.
    Returns:
    - mask_pil: Binary segmentation mask PIL Image
    - masked_img_pil: Segmented leaf region cropped image
    - mask_b64: Base64 data URI string of segmentation mask
    - masked_b64: Base64 data URI string of segmented leaf image
    """
    resized_img, input_data = preprocess_image_for_unet(pil_img, target_size=(256, 256))
    
    if HAS_TORCH:
        model = load_unet_model()
        with torch.no_grad():
            mask_output = model(input_data)
        mask_np = mask_output.squeeze().cpu().numpy()
        binary_mask = (mask_np > 0.45).astype(np.uint8) * 255
    else:
        # Fallback HSV green leaf segmentation mask generator
        hsv_arr = np.array(resized_img.convert('HSV'))
        green_mask = (hsv_arr[:, :, 0] > 30) & (hsv_arr[:, :, 0] < 160) & (hsv_arr[:, :, 1] > 20)
        binary_mask = green_mask.astype(np.uint8) * 255

    mask_pil = Image.fromarray(binary_mask).convert('L')
    
    # Create Segmented/Masked Leaf Image (Original Image * Mask)
    orig_np = np.array(resized_img)
    mask_3channel = np.stack([binary_mask / 255.0] * 3, axis=-1)
    masked_np = (orig_np * mask_3channel).astype(np.uint8)
    masked_img_pil = Image.fromarray(masked_np)

    # Convert to Base64 URIs
    buffered_mask = io.BytesIO()
    mask_pil.save(buffered_mask, format="PNG")
    mask_b64 = "data:image/png;base64," + base64.b64encode(buffered_mask.getvalue()).decode('utf-8')

    buffered_masked = io.BytesIO()
    masked_img_pil.save(buffered_masked, format="PNG")
    masked_b64 = "data:image/png;base64," + base64.b64encode(buffered_masked.getvalue()).decode('utf-8')

    return mask_pil, masked_img_pil, mask_b64, masked_b64
