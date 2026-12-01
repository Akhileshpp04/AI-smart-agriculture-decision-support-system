
from flask import Blueprint, request, jsonify
from backend.services.disease_service import process_disease_detection
from backend.models.resnet_model import DISEASE_CLASSES

disease_bp = Blueprint('disease', __name__)


# ============================================================
# RICE DISEASE TREATMENT RECORDS
# Kept separate from DISEASE_CLASSES so the existing AI
# model's class-label mapping is not changed.
# ============================================================

RICE_DISEASE_SOLUTIONS = [
    {
        "id": "rice_blast",
        "crop": "Rice",
        "disease": "Rice Blast",
        "severity": "High",
        "description": (
            "Rice blast is a fungal disease caused by "
            "Magnaporthe oryzae. It can affect leaves, "
            "nodes and panicles, reducing grain formation."
        ),
        "symptoms": [
            "Spindle-shaped leaf spots with grey centers and dark brown margins",
            "Black lesions on stem nodes",
            "Darkened panicle necks and poorly filled grains"
        ],
        "organic": [
            "Use resistant or locally recommended tolerant varieties.",
            "Avoid excessive nitrogen fertilizer.",
            "Ask a local agricultural extension officer about suitable biological control options."
        ],
        "chemical": [
            "Consult local agricultural guidance for a registered rice-blast fungicide suitable for your crop stage.",
            "Follow the product label for dose, protective equipment and waiting period before harvest."
        ],
        "prevention": (
            "Use healthy seed, maintain field sanitation, "
            "and apply nitrogen in balanced split doses."
        ),
        "recommended_action": (
            "Inspect affected plants early and seek confirmation "
            "before applying a fungicide."
        ),
        "irrigation": (
            "Maintain appropriate water management for the crop "
            "and avoid stressing plants through poor water management."
        ),
        "fertilizer": (
            "Apply balanced nutrients based on soil testing; "
            "avoid excess nitrogen."
        )
    },
    {
        "id": "rice_bacterial_leaf_blight",
        "crop": "Rice",
        "disease": "Rice Bacterial Leaf Blight",
        "severity": "High",
        "description": (
            "A bacterial disease caused by Xanthomonas oryzae "
            "pv. oryzae. It can cause leaf drying and severe "
            "damage under favorable conditions."
        ),
        "symptoms": [
            "Water-soaked lesions starting near leaf edges",
            "Yellow or straw-colored lesions extending along leaves",
            "Leaves drying from the tips or margins"
        ],
        "organic": [
            "Use disease-free seed and locally recommended varieties.",
            "Avoid injuring plants during field operations.",
            "Ask an agricultural extension officer about locally recommended biological or botanical measures."
        ],
        "chemical": [
            "Because this is a bacterial disease, do not use a fungicide intended only for fungal diseases.",
            "Confirm locally registered and appropriate management options with an agricultural extension officer."
        ],
        "prevention": (
            "Use healthy planting material, avoid excessive nitrogen, "
            "and maintain field hygiene."
        ),
        "recommended_action": (
            "Confirm bacterial blight before treatment and seek "
            "local advice on appropriate management."
        ),
        "irrigation": (
            "Manage field water appropriately and avoid unnecessary "
            "movement of contaminated plant material between fields."
        ),
        "fertilizer": (
            "Use balanced fertilizer and avoid excessive nitrogen."
        )
    },
    {
        "id": "rice_brown_spot",
        "crop": "Rice",
        "disease": "Rice Brown Spot",
        "severity": "Medium",
        "description": (
            "Rice brown spot is a fungal disease caused by "
            "Bipolaris oryzae. It produces brown lesions on leaves "
            "and may affect grain quality."
        ),
        "symptoms": [
            "Round or oval brown spots on leaves",
            "Spots with darker margins or yellowish halos",
            "Brown lesions on glumes and grain discoloration"
        ],
        "organic": [
            "Use healthy seed and maintain field sanitation.",
            "Improve crop nutrition based on soil testing.",
            "Ask local agricultural guidance about suitable biological management options."
        ],
        "chemical": [
            "Consult local agricultural guidance for a registered fungicide suitable for rice brown spot.",
            "Follow the approved product label and harvest waiting period."
        ],
        "prevention": (
            "Use healthy seed, maintain balanced crop nutrition, "
            "and monitor fields regularly."
        ),
        "recommended_action": (
            "Check the symptoms and crop condition, then select "
            "a locally recommended treatment."
        ),
        "irrigation": (
            "Maintain suitable soil moisture and avoid water stress."
        ),
        "fertilizer": (
            "Maintain balanced nutrition; correct nutrient "
            "deficiencies based on soil testing."
        )
    }
]


# ============================================================
# DISEASE DETECTION
# ============================================================

@disease_bp.route('/disease-detection', methods=['POST'])
@disease_bp.route('/disease/predict/', methods=['POST'])
def detect_disease():
    try:
        if 'image' not in request.files and 'file' not in request.files:
            return jsonify({
                'success': False,
                'status': 'invalid_image',
                'message': 'Please upload a clear plant leaf image.'
            }), 400

        file_obj = request.files.get('image') or request.files.get('file')
        result = process_disease_detection(file_obj)

        status_code = 200

        if not result.get('success', False):
            if result.get('status') == 'invalid_image':
                status_code = 400
            elif result.get('status') == 'low_confidence':
                status_code = 200

        return jsonify(result), status_code

    except ValueError as ve:
        return jsonify({
            'success': False,
            'status': 'error',
            'message': str(ve)
        }), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'error',
            'message': f"Disease detection pipeline error: {str(e)}"
        }), 500


# ============================================================
# GET ALL DISEASES
# ============================================================

@disease_bp.route('/diseases/', methods=['GET'])
def get_all_diseases():
    return jsonify({
        'success': True,
        'count': len(DISEASE_CLASSES),
        'diseases': DISEASE_CLASSES
    }), 200


# ============================================================
# GET DISEASE SOLUTIONS
# ============================================================

@disease_bp.route('/disease-solutions', methods=['GET'])
@disease_bp.route('/disease-solutions/', methods=['GET'])
def get_disease_solutions():
    solutions = []

    # Add existing disease records, excluding healthy classes.
    for disease in DISEASE_CLASSES:
        disease_id = str(disease.get('id', '')).lower()

        if 'healthy' in disease_id:
            continue

        solutions.append(disease)

    # Add the three Rice records ONCE, outside the loop.
    solutions.extend(RICE_DISEASE_SOLUTIONS)

    # Get unique crop names.
    crops = []

    for disease in solutions:
        crop = disease.get('crop')

        if crop and crop not in crops:
            crops.append(crop)

    return jsonify({
        'success': True,
        'count': len(solutions),
        'crops': crops,
        'solutions': solutions
    }), 200


# ============================================================
# GET DISEASE BY ID
# ============================================================

@disease_bp.route('/diseases/<disease_id>', methods=['GET'])
def get_disease_by_id(disease_id):
    target_id = disease_id.lower()

    match = [
        d for d in DISEASE_CLASSES
        if d['id'].lower() == target_id
        or (
            target_id in ['cereal_leaf_rust', 'leaf_rust']
            and d['id'] == 'wheat_leaf_rust'
        )
    ]

    if match:
        return jsonify({
            'success': True,
            'disease': match[0]
        }), 200

    return jsonify({
        'success': False,
        'message': f"Disease record with ID '{disease_id}' not found."
    }), 404
