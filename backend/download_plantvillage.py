import os
import zipfile
import requests

# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

DATASET_DIR = os.path.join(
    PROJECT_ROOT,
    "dataset",
    "plant_village"
)

DOWNLOAD_DIR = os.path.join(
    PROJECT_ROOT,
    "dataset",
    "plantvillage_download"
)

os.makedirs(DATASET_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


# ============================================================
# DATASET URL
# ============================================================

DATA_URL = (
    "https://huggingface.co/datasets/"
    "mohanty/PlantVillage/resolve/main/data.zip"
)

ZIP_FILE = os.path.join(
    DOWNLOAD_DIR,
    "data.zip"
)


# ============================================================
# DOWNLOAD
# ============================================================

print("=" * 70)
print("PLANTVILLAGE DATASET DOWNLOAD")
print("=" * 70)

print("\nDataset size is approximately 2.2 GB.")
print("Make sure you have enough disk space.\n")


if os.path.exists(ZIP_FILE):

    print("data.zip already exists.")
    print("Skipping download.")

else:

    print("Downloading PlantVillage data.zip...")
    print("This may take some time.\n")

    response = requests.get(
        DATA_URL,
        stream=True,
        timeout=120
    )

    response.raise_for_status()

    total_size = int(
        response.headers.get(
            "content-length",
            0
        )
    )

    downloaded = 0

    with open(ZIP_FILE, "wb") as f:

        for chunk in response.iter_content(
            chunk_size=1024 * 1024
        ):

            if chunk:

                f.write(chunk)

                downloaded += len(chunk)

                if total_size:

                    percent = (
                        downloaded /
                        total_size
                    ) * 100

                    print(
                        f"\rDownloaded: "
                        f"{percent:.1f}%",
                        end=""
                    )

    print("\n\nDownload complete.")


# ============================================================
# EXTRACT
# ============================================================

EXTRACT_DIR = os.path.join(
    DOWNLOAD_DIR,
    "extracted"
)

os.makedirs(
    EXTRACT_DIR,
    exist_ok=True
)

print("\nExtracting dataset...")

with zipfile.ZipFile(
    ZIP_FILE,
    "r"
) as zip_ref:

    zip_ref.extractall(
        EXTRACT_DIR
    )

print("Extraction complete.")


# ============================================================
# FIND COLOR FOLDER
# ============================================================

print("\nSearching for color dataset...")

color_folder = None

for root, dirs, files in os.walk(
    EXTRACT_DIR
):

    for directory in dirs:

        if directory.lower() == "color":

            color_folder = os.path.join(
                root,
                directory
            )

            break

    if color_folder:
        break


if color_folder is None:

    print(
        "\nERROR: Could not find "
        "the color folder."
    )

    print(
        "Please send me the folder "
        "structure shown inside:"
    )

    print(EXTRACT_DIR)

    exit()


print("\nColor dataset found:")
print(color_folder)


# ============================================================
# SHOW ORIGINAL CLASSES
# ============================================================

print("\nOriginal PlantVillage classes:")

classes = []

for name in sorted(
    os.listdir(color_folder)
):

    path = os.path.join(
        color_folder,
        name
    )

    if os.path.isdir(path):

        classes.append(name)

        print(
            f"  {len(classes):02d}. {name}"
        )


print(
    f"\nTotal classes found: "
    f"{len(classes)}"
)


# ============================================================
# CLASS MAPPING
# ============================================================

CLASS_MAPPING = {
    "Apple___Apple_scab":
        "apple_scab",

    "Apple___Black_rot":
        "apple_black_rot",

    "Apple___Cedar_apple_rust":
        "apple_cedar_rust",

    "Apple___healthy":
        "apple_healthy",

    "Blueberry___healthy":
        "blueberry_healthy",

    "Cherry_(including_sour)___Powdery_mildew":
        "cherry_powdery_mildew",

    "Cherry_(including_sour)___healthy":
        "cherry_healthy",

    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot":
        "corn_cercospora_leaf_spot",

    "Corn_(maize)___Common_rust_":
        "corn_common_rust",

    "Corn_(maize)___Northern_Leaf_Blight":
        "corn_northern_leaf_blight",

    "Corn_(maize)___healthy":
        "corn_healthy",

    "Grape___Black_rot":
        "grape_black_rot",

    "Grape___Esca_(Black_Measles)":
        "grape_esca",

    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)":
        "grape_leaf_blight",

    "Grape___healthy":
        "grape_healthy",

    "Orange___Haunglongbing_(Citrus_greening)":
        "citrus_greening",

    "Peach___Bacterial_spot":
        "peach_bacterial_spot",

    "Peach___healthy":
        "peach_healthy",

    "Pepper,_bell___Bacterial_spot":
        "pepper_bacterial_spot",

    "Pepper,_bell___healthy":
        "pepper_healthy",

    "Potato___Early_blight":
        "potato_early_blight",

    "Potato___Late_blight":
        "potato_late_blight",

    "Potato___healthy":
        "potato_healthy",

    "Raspberry___healthy":
        "raspberry_healthy",

    "Soybean___healthy":
        "soybean_healthy",

    "Squash___Powdery_mildew":
        "squash_powdery_mildew",

    "Strawberry___Leaf_scorch":
        "strawberry_leaf_scorch",

    "Strawberry___healthy":
        "strawberry_healthy",

    "Tomato___Bacterial_spot":
        "tomato_bacterial_spot",

    "Tomato___Early_blight":
        "tomato_early_blight",

    "Tomato___Late_blight":
        "tomato_late_blight",

    "Tomato___Leaf_Mold":
        "tomato_leaf_mold",

    "Tomato___Septoria_leaf_spot":
        "tomato_septoria_spot",

    "Tomato___Spider_mites Two-spotted_spider_mite":
        "tomato_spider_mites",

    "Tomato___Target_Spot":
        "tomato_target_spot",

    "Tomato___Tomato_Yellow_Leaf_Curl_Virus":
        "tomato_yellow_leaf_curl",

    "Tomato___Tomato_mosaic_virus":
        "tomato_mosaic_virus",

    "Tomato___healthy":
        "tomato_healthy",
}


# ============================================================
# COPY IMAGES
# ============================================================

print("\nCopying images into project folders...")

import shutil

total = 0

for original_class, new_class in CLASS_MAPPING.items():

    source_folder = os.path.join(
        color_folder,
        original_class
    )

    destination_folder = os.path.join(
        DATASET_DIR,
        new_class
    )

    if not os.path.exists(
        source_folder
    ):

        print(
            f"\nWARNING: Missing:"
            f" {original_class}"
        )

        continue

    os.makedirs(
        destination_folder,
        exist_ok=True
    )

    files = [
        f
        for f in os.listdir(
            source_folder
        )
        if f.lower().endswith(
            (".jpg", ".jpeg", ".png")
        )
    ]

    print(
        f"{new_class:40} "
        f"{len(files):6} images"
    )

    for file in files:

        source = os.path.join(
            source_folder,
            file
        )

        destination = os.path.join(
            destination_folder,
            file
        )

        if not os.path.exists(
            destination
        ):

            shutil.copy2(
                source,
                destination
            )

            total += 1


# ============================================================
# FINAL
# ============================================================

print("\n" + "=" * 70)

print(
    "PLANTVILLAGE PREPARATION COMPLETE"
)

print("=" * 70)

print(
    f"\nTotal images copied: {total}"
)

print(
    f"\nDataset location:"
)

print(DATASET_DIR)

print("""
IMPORTANT:

PlantVillage provides the standard classes used above.

Your project has an additional:

    wheat_leaf_rust

That folder is intentionally still empty.

DO NOT TRAIN YET.
""")