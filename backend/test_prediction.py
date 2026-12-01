"""
Plant Disease Prediction & Output Analysis Verification Script
Runs end-to-end inference on test images or sample foliage matrices, outputs full JSON diagnosis, 
and prints human-readable breakdown for how to read the result for any plant disease.
"""

import os
import sys
import json
from PIL import Image, ImageDraw

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.models.resnet_model import DISEASE_CLASSES, classify_segmented_leaf
from backend.services.disease_service import process_disease_detection

def create_sample_leaf_image(filename="sample_leaf.jpg", disease_type="tomato_early_blight"):
    """Generates a synthetic sample leaf image with characteristic disease symptoms for testing."""
    img_dir = os.path.join(os.path.dirname(__file__), 'uploads')
    os.makedirs(img_dir, exist_ok=True)
    filepath = os.path.join(img_dir, filename)

    # Base green leaf canvas
    img = Image.new('RGB', (224, 224), color=(34, 139, 34))
    draw = ImageDraw.Draw(img)

    # Draw leaf shape contour
    draw.ellipse([20, 10, 204, 214], fill=(46, 139, 87), outline=(0, 100, 0))

    if "early_blight" in disease_type:
        # Concentric brown target spots
        draw.ellipse([70, 70, 110, 110], fill=(139, 69, 19), outline=(255, 215, 0))
        draw.ellipse([80, 80, 100, 100], fill=(101, 67, 33))
        draw.ellipse([130, 120, 160, 150], fill=(139, 69, 19), outline=(255, 215, 0))
    elif "powdery_mildew" in disease_type:
        # Dusty white mildew patches
        draw.ellipse([50, 50, 120, 110], fill=(240, 240, 240))
        draw.ellipse([110, 100, 170, 160], fill=(230, 230, 250))
    elif "rust" in disease_type:
        # Cinnamon orange rust pustules
        for cx, cy in [(60, 80), (80, 120), (140, 90), (110, 150), (150, 140)]:
            draw.ellipse([cx-8, cy-8, cx+8, cy+8], fill=(210, 105, 30), outline=(255, 140, 0))
    
    img.save(filepath)
    return filepath

class DummyFile:
    """Mock Flask FileStorage object for service testing."""
    def __init__(self, filepath):
        self.filename = os.path.basename(filepath)
        self._filepath = filepath

    def save(self, target_path):
        img = Image.open(self._filepath)
        img.save(target_path)

def run_test_inference():
    print("=========================================================")
    print("       REAL PLANT LEAF DISEASE MODEL TEST")
    print("=========================================================")

    from backend.app import create_app

    app = create_app()

    # CHANGE THIS to your actual image filename
    image_filename = "tomato_leaf.jpg"

    image_path = os.path.join(
        os.path.dirname(__file__),
        "uploads",
        image_filename
    )

    if not os.path.exists(image_path):
        print(f"[ERROR] Image not found:")
        print(image_path)
        return

    print(f"\n[Test Image]")
    print(f"Path: {image_path}")

    dummy = DummyFile(image_path)

    with app.app_context():
        result = process_disease_detection(dummy)

    print("\n==========================================")
    print("        REAL IMAGE PREDICTION")
    print("==========================================")

    print(f"Success Status      : {result.get('success')}")
    print(f"Status              : {result.get('status')}")
    print(f"Detected Plant      : {result.get('plant')}")
    print(f"Predicted Disease   : {result.get('disease')}")
    print(f"Possible Disease    : {result.get('possible_disease')}")
    print(f"Confidence Score    : {result.get('confidence_pct')}%")
    print(f"Model Architecture  : {result.get('model_version')}")

    print("\n[Top Predictions]")

    for idx, candidate in enumerate(
        result.get('top_predictions', []), 1
    ):
        print(
            f"{idx}. "
            f"{candidate.get('disease')} "
            f"-> {candidate.get('confidence_pct')}%"
        )

    if result.get("success"):
        print("\n[Symptoms]")

        for symptom in result.get("symptoms", []):
            print(f"  - {symptom}")

        print("\n[Recommended Action]")
        print(f"  {result.get('recommended_action')}")

    print("\n==========================================")

if __name__ == '__main__':
    run_test_inference()
