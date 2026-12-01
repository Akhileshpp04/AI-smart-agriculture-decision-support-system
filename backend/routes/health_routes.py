from flask import Blueprint, jsonify
from backend.config import Config

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'system': 'AI-Based Smart Agriculture Decision Support System',
        'version': '2.0.0',
        'api_key_configured': bool(Config.MARKET_PRICE_API_KEY)
    }), 200
