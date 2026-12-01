from flask import Blueprint, request, jsonify
from backend.services.crop_service import get_price_aware_crop_recommendations

crop_bp = Blueprint('crop', __name__)

@crop_bp.route('/crop-recommendation', methods=['POST'])
def recommend_crop():
    try:
        data = request.get_json() or {}
        soil = data.get('soil', 'Loamy')
        season = data.get('season', 'Kharif')
        state = data.get('state', 'Maharashtra')
        district = data.get('district', None)
        acreage = float(data.get('acreage', 1.0))

        result = get_price_aware_crop_recommendations(
            soil_type=soil,
            season=season,
            state=state,
            district=district,
            acreage=acreage
        )
        return jsonify(result), 200

    except Exception as e:
        return jsonify({'error': f"Crop recommendation failed: {str(e)}"}), 400
