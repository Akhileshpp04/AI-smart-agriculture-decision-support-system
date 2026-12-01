import os
import uuid

from PIL import Image

from backend.config import Config

from backend.models.leaf_gate import check_leaf_image

from backend.models.resnet_model import (
    classify_segmented_leaf,
    validate_plant_image
)

from backend.database.db import db
from backend.database.models import DiseaseDetectionHistory


# ============================================================
# DISEASE DETECTION
# ============================================================

def process_disease_detection(file_obj):
    """
    Plant disease detection pipeline.

    Pipeline:

    1. File validation
    2. Save uploaded image
    3. File size validation
    4. Load image
    5. Leaf Gate validation
    6. Basic plant-image validation
    7. Disease classification
    8. Confidence evaluation
    9. Database history
    10. Structured response

    IMPORTANT:
    The old U-Net validation is intentionally not used here.

    The current U-Net weights were not trained with a valid
    leaf-segmentation dataset and can incorrectly classify the
    entire image as foreground.

    The trained Leaf Gate model is now responsible for deciding
    whether the uploaded image is a leaf or not.
    """

    # =========================================================
    # STEP 1 — FILE VALIDATION
    # =========================================================

    if not file_obj or not file_obj.filename:

        return {
            "success": False,
            "status": "invalid_image",
            "message": (
                "No image file provided. "
                "Please upload a clear plant leaf image."
            )
        }

    ext = (
        file_obj.filename.rsplit(".", 1)[-1].lower()
        if "." in file_obj.filename
        else ""
    )

    if ext not in Config.ALLOWED_IMAGE_EXTENSIONS:

        return {
            "success": False,
            "status": "invalid_image",
            "message": (
                "Invalid file format. "
                "Please upload a clear plant leaf image "
                "(JPG, PNG, WEBP)."
            )
        }

    # =========================================================
    # STEP 2 — SAVE FILE
    # =========================================================

    os.makedirs(
        Config.UPLOAD_FOLDER,
        exist_ok=True
    )

    filename = (
        f"{uuid.uuid4().hex}_{file_obj.filename}"
    )

    filepath = os.path.join(
        Config.UPLOAD_FOLDER,
        filename
    )

    try:

        file_obj.save(filepath)

    except Exception as e:

        return {
            "success": False,
            "status": "upload_error",
            "message": f"Unable to save uploaded image: {e}"
        }

    # =========================================================
    # STEP 3 — FILE SIZE VALIDATION
    # =========================================================

    try:

        if (
            os.path.getsize(filepath)
            > Config.MAX_CONTENT_LENGTH
        ):

            if os.path.exists(filepath):
                os.remove(filepath)

            return {
                "success": False,
                "status": "invalid_image",
                "message": (
                    f"Image file exceeds maximum allowed size "
                    f"of {Config.MAX_IMAGE_SIZE_MB}MB."
                )
            }

    except Exception as e:

        print(
            f"[File Size Validation Warning] {e}"
        )

    # =========================================================
    # STEP 4 — LOAD IMAGE
    # =========================================================

    try:

        pil_img = Image.open(
            filepath
        ).convert("RGB")

    except Exception as e:

        if os.path.exists(filepath):
            os.remove(filepath)

        return {
            "success": False,
            "status": "invalid_image",
            "message": (
                f"Invalid image format: {e}. "
                "Please upload a clear plant leaf image."
            )
        }

    # =========================================================
    # STEP 5 — LEAF GATE
    # =========================================================
    #
    # THIS IS THE NEW IMPORTANT STEP.
    #
    # The Leaf Gate is a binary classifier:
    #
    #       LEAF / NOT_LEAF
    #
    # It replaces the old U-Net validation gate.
    # =========================================================

    try:

        leaf_result = check_leaf_image(
            pil_img
        )

    except Exception as e:

        print(
            f"[Leaf Gate Error] {e}"
        )

        if os.path.exists(filepath):
            os.remove(filepath)

        return {
            "success": False,
            "status": "leaf_validation_error",
            "message": (
                "Unable to validate the uploaded image. "
                "Please try again."
            )
        }

    print(
        "\n=========================================="
    )
    print(
        "             LEAF GATE RESULT"
    )
    print(
        "=========================================="
    )
    print(
        f"Is leaf: {leaf_result.get('is_leaf')}"
    )
    print(
        f"Leaf probability: "
        f"{leaf_result.get('leaf_probability', 0) * 100:.2f}%"
    )
    print(
        f"Not-leaf probability: "
        f"{leaf_result.get('not_leaf_probability', 0) * 100:.2f}%"
    )
    print(
        "==========================================\n"
    )

    # ---------------------------------------------------------
    # Reject NOT-LEAF images
    # ---------------------------------------------------------

    if (
        not leaf_result.get("success", False)
        or not leaf_result.get("is_leaf", False)
    ):

        if os.path.exists(filepath):
            os.remove(filepath)

        return {
            "success": False,
            "status": "invalid_image",
            "message": (
                "Please upload a clear plant leaf image."
            ),
            "leaf_validation": {
                "is_leaf": False,
                "confidence": leaf_result.get(
                    "confidence",
                    0.0
                ),
                "leaf_probability": leaf_result.get(
                    "leaf_probability",
                    0.0
                ),
                "not_leaf_probability": leaf_result.get(
                    "not_leaf_probability",
                    0.0
                )
            }
        }

    # =========================================================
    # STEP 6 — BASIC PLANT IMAGE VALIDATION
    # =========================================================
    #
    # This is only a secondary sanity check.
    #
    # It is NOT using U-Net.
    # =========================================================

    try:

        is_plant, plant_msg = validate_plant_image(
            pil_img
        )

    except Exception as e:

        print(
            f"[Plant Validation Warning] {e}"
        )

        is_plant = True
        plant_msg = ""

    if not is_plant:

        if os.path.exists(filepath):
            os.remove(filepath)

        return {
            "success": False,
            "status": "invalid_image",
            "message": plant_msg or (
                "Please upload a clear plant leaf image."
            ),
            "leaf_validation": {
                "is_leaf": True,
                "confidence": leaf_result.get(
                    "confidence",
                    0.0
                ),
                "leaf_probability": leaf_result.get(
                    "leaf_probability",
                    0.0
                ),
                "not_leaf_probability": leaf_result.get(
                    "not_leaf_probability",
                    0.0
                )
            }
        }

    # =========================================================
    # STEP 7 — DISEASE CLASSIFICATION
    # =========================================================
    #
    # IMPORTANT:
    #
    # We now classify the ORIGINAL IMAGE.
    #
    # We do NOT pass the image through the broken U-Net.
    #
    # This avoids:
    #
    #     original image
    #          ↓
    #        U-Net
    #          ↓
    #     bad mask
    #          ↓
    #     wrong image
    #
    # =========================================================

    try:

        classification_result = (
            classify_segmented_leaf(
                pil_img
            )
        )

    except Exception as e:

        print(
            f"[Disease Classification Error] {e}"
        )

        if os.path.exists(filepath):
            os.remove(filepath)

        return {
            "success": False,
            "status": "classification_error",
            "message": (
                "Unable to classify the uploaded leaf. "
                "Please try another clear leaf image."
            )
        }

    # =========================================================
    # STEP 8 — CONFIDENCE
    # =========================================================

    confidence_val = float(
        classification_result.get(
            "confidence",
            0.0
        )
    )

    threshold = float(
        Config.DISEASE_CONFIDENCE_THRESHOLD
    )

    # =========================================================
    # STEP 9 — DATABASE HISTORY
    # =========================================================

    try:

        from flask import has_app_context

        if has_app_context():

            history_entry = DiseaseDetectionHistory(

                filename=filename,

                crop=classification_result.get(
                    "crop",
                    "Unknown"
                ),

                predicted_disease=classification_result.get(
                    "disease",
                    "Unknown"
                ),

                confidence=confidence_val,

                status=(
                    "success"
                    if confidence_val >= threshold
                    else "low_confidence"
                ),

                model_version=classification_result.get(
                    "model_version",
                    "MobileNetV3-LeafGate-PlantVillage-v2.1"
                )
            )

            db.session.add(
                history_entry
            )

            db.session.commit()

    except Exception as db_err:

        print(
            f"[Database Warning] {db_err}"
        )

        try:

            db.session.rollback()

        except Exception:

            pass

    # =========================================================
    # STEP 10 — LOW CONFIDENCE
    # =========================================================

    if confidence_val < threshold:

        return {
            "success": False,

            "status": "low_confidence",

            "message": (
                "Unable to confidently identify the disease. "
                "Please upload a clearer image of the affected leaf."
            ),

            "confidence": confidence_val,

            "confidence_pct": round(
                confidence_val * 100.0,
                1
            ),

            "confidence_threshold": threshold,

            "plant": classification_result.get(
                "crop",
                "Unknown"
            ),

            "possible_disease": classification_result.get(
                "disease",
                "Unknown"
            ),

            "model_version": classification_result.get(
                "model_version",
                "MobileNetV3-LeafGate-PlantVillage-v2.1"
            ),

            "top_predictions": classification_result.get(
                "top_predictions",
                []
            ),

            "leaf_validation": {
                "is_leaf": True,
                "confidence": leaf_result.get(
                    "confidence",
                    0.0
                ),
                "leaf_probability": leaf_result.get(
                    "leaf_probability",
                    0.0
                ),
                "not_leaf_probability": leaf_result.get(
                    "not_leaf_probability",
                    0.0
                )
            }
        }

    # =========================================================
    # STEP 11 — SUCCESSFUL DIAGNOSIS
    # =========================================================

    response = {

        "success": True,

        "status": "success",

        # -----------------------------------------------------
        # Crop
        # -----------------------------------------------------

        "plant": classification_result.get(
            "crop",
            "Unknown"
        ),

        # -----------------------------------------------------
        # Disease
        # -----------------------------------------------------

        "disease": classification_result.get(
            "disease",
            "Unknown"
        ),

        # -----------------------------------------------------
        # Confidence
        # -----------------------------------------------------

        "confidence": confidence_val,

        "confidence_pct": classification_result.get(
            "confidence_pct",
            round(
                confidence_val * 100.0,
                1
            )
        ),

        # -----------------------------------------------------
        # Severity
        # -----------------------------------------------------

        "severity": classification_result.get(
            "severity",
            "Moderate"
        ),

        # -----------------------------------------------------
        # Description
        # -----------------------------------------------------

        "description": classification_result.get(
            "description",
            ""
        ),

        # -----------------------------------------------------
        # Symptoms
        # -----------------------------------------------------

        "symptoms": classification_result.get(
            "symptoms",
            []
        ),

        # -----------------------------------------------------
        # Treatment
        # -----------------------------------------------------

        "treatment": classification_result.get(
            "treatment",
            classification_result.get(
                "organic",
                []
            )
            +
            classification_result.get(
                "chemical",
                []
            )
        ),

        # -----------------------------------------------------
        # Organic solutions
        # -----------------------------------------------------

        "organic_solutions": classification_result.get(
            "organic",
            []
        ),

        # -----------------------------------------------------
        # Chemical controls
        # -----------------------------------------------------

        "chemical_controls": classification_result.get(
            "chemical",
            []
        ),

        # -----------------------------------------------------
        # Prevention
        # -----------------------------------------------------

        "prevention": classification_result.get(
            "prevention",
            ""
        ),

        # -----------------------------------------------------
        # Recommended action
        # -----------------------------------------------------

        "recommended_action": classification_result.get(
            "recommended_action",
            ""
        ),

        # -----------------------------------------------------
        # Irrigation
        # -----------------------------------------------------

        "irrigation_guidance": classification_result.get(
            "irrigation",
            ""
        ),

        # -----------------------------------------------------
        # Fertilizer
        # -----------------------------------------------------

        "fertilizer_guidance": classification_result.get(
            "fertilizer",
            ""
        ),

        # -----------------------------------------------------
        # Model
        # -----------------------------------------------------

        "model_version": classification_result.get(
            "model_version",
            "MobileNetV3-LeafGate-PlantVillage-v2.1"
        ),

        # -----------------------------------------------------
        # Top predictions
        # -----------------------------------------------------

        "top_predictions": classification_result.get(
            "top_predictions",
            []
        ),

        # -----------------------------------------------------
        # Leaf gate information
        # -----------------------------------------------------

        "leaf_validation": {

            "is_leaf": True,

            "confidence": leaf_result.get(
                "confidence",
                0.0
            ),

            "leaf_probability": leaf_result.get(
                "leaf_probability",
                0.0
            ),

            "not_leaf_probability": leaf_result.get(
                "not_leaf_probability",
                0.0
            )
        },

        # -----------------------------------------------------
        # Segmentation
        # -----------------------------------------------------
        #
        # U-Net is currently disabled because its existing
        # weights are not suitable for reliable segmentation.
        #
        # This prevents the frontend from receiving a false
        # "segmented leaf" result.
        #
        "segmentation": {
           "mask_image_b64": "",
           "segmented_leaf_b64": ""
       },

       "mask_statistics": {}
       
    }

    # =========================================================
    # STEP 12 — RETURN RESPONSE
    # =========================================================

    return response