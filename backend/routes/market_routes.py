from flask import Blueprint, request, jsonify
from backend.services.market_price_service import (
    get_market_prices,
    get_historical_market_prices,
    get_available_commodities,
    get_available_markets
)

market_bp = Blueprint('market', __name__)

@market_bp.route('/market-prices', methods=['GET'])

def fetch_market_prices():
    try:
        state = request.args.get('state')
        district = request.args.get('district')
        market = request.args.get('market')
        commodity = request.args.get('commodity')
        variety = request.args.get('variety')
        date = request.args.get('date')

        result = get_market_prices(
            state=state,
            district=district,
            market=market,
            commodity=commodity,
            variety=variety,
            date=date
        )
        return jsonify(result), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'error',
            'message': 'Failed to retrieve market prices. Please try again later.'
        }), 500


@market_bp.route('/market-prices/history', methods=['GET'])
def fetch_market_history():
    try:
        commodity = request.args.get('commodity', 'Tomato')
        state = request.args.get('state', 'Maharashtra')
        district = request.args.get('district')
        timeframe = request.args.get('timeframe', '30d')

        result = get_historical_market_prices(
            commodity=commodity,
            state=state,
            district=district,
            timeframe=timeframe
        )
        return jsonify(result), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'error',
            'message': 'Failed to fetch market history. Please try again later.'
        }), 500


@market_bp.route('/market-prices/commodities', methods=['GET'])
def fetch_commodities():
    commodities = get_available_commodities()
    return jsonify({'success': True, 'commodities': commodities}), 200


@market_bp.route('/market-prices/markets', methods=['GET'])
def fetch_markets():
    state = request.args.get('state')
    markets = get_available_markets(state)
    return jsonify({'success': True, 'markets': markets}), 200
