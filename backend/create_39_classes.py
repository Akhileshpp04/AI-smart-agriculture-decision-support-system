import os

# Project root
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

DATASET_DIR = os.path.join(
    PROJECT_ROOT,
    "dataset",
    "plant_village"
)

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
    "wheat_leaf_rust"
    "rice_blast",
    "rice_bacterial_leaf_blight",
    "rice_brown_spot",
    "rice_healthy",
]

os.makedirs(DATASET_DIR, exist_ok=True)

print("=" * 60)
print("CREATING 39 PLANT DISEASE CLASS FOLDERS")
print("=" * 60)

for index, class_name in enumerate(CLASS_NAMES):
    folder = os.path.join(DATASET_DIR, class_name)
    os.makedirs(folder, exist_ok=True)
    print(f"{index:02d} -> {class_name}")

print("=" * 60)
print(f"Created {len(CLASS_NAMES)} class folders")
print(f"Location: {DATASET_DIR}")
print("=" * 60)