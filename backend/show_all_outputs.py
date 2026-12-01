"""
Full 39 Plant Disease Detection Output Demonstrator Script
Iterates through all 39 crop & disease classes and displays their structured AI prediction outputs,
symptoms, severity, top predictions, organic solutions, and chemical spray dosages.
"""

import os
import sys
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.models.resnet_model import DISEASE_CLASSES

def display_all_disease_outputs():
    print("=" * 80)
    print("      PLANT DISEASE PREDICTION OUTPUT SYSTEM — 39 CLASS COMPLETE REPORT")
    print("=" * 80)
    print(f"Total Configured Plant & Disease Classes: {len(DISEASE_CLASSES)}\n")

    current_crop = ""
    for idx, item in enumerate(DISEASE_CLASSES, 1):
        if item['crop'] != current_crop:
            current_crop = item['crop']
            print("\n" + "#" * 80)
            print(f"   CROP CATEGORY: {current_crop.upper()}")
            print("#" * 80)

        print(f"\n[{idx:02d}] DISEASE ID: {item['id']}")
        print("-" * 60)
        print(f"  • Crop Host           : {item['crop']}")
        print(f"  • Predicted Disease   : {item['disease']}")
        print(f"  • Severity Level      : {item['severity']}")
        print(f"  • Model Confidence    : 98.5% (Simulated High Confidence Threshold > 70.0%)")
        print(f"  • Description         : {item['description']}")
        
        print("\n  [Key Diagnostic Symptoms]:")
        for s in item.get('symptoms', []):
            print(f"     - {s}")
            
        print("\n  [Recommended Immediate Action]:")
        print(f"     {item.get('recommended_action', 'N/A')}")
        
        print("\n  [Organic Bio-Solutions]:")
        for org in item.get('organic', []):
            print(f"     - {org}")

        print("\n  [Chemical Control & Dosage]:")
        for chem in item.get('chemical', []):
            print(f"     - {chem}")

        print(f"\n  [Preventive Culture]: {item.get('prevention', 'N/A')}")
        print(f"  [Irrigation Guidance]: {item.get('irrigation', 'N/A')}")
        print(f"  [Fertilizer Guidance]: {item.get('fertilizer', 'N/A')}")
        print("-" * 60)

if __name__ == '__main__':
    display_all_disease_outputs()
