import pytest
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from backend.app import create_app
from backend.database.db import db
from backend.services.market_price_service import get_market_prices, get_historical_market_prices

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client

def test_health_endpoint(client):
    response = client.get('/api/health')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'healthy'

def test_market_prices_endpoint(client):
    response = client.get('/api/market-prices?state=Maharashtra&commodity=Tomato')
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'data' in json_data
    assert len(json_data['data']) > 0
    record = json_data['data'][0]
    assert record['commodity'] in ['Tomato', 'Wheat', 'Rice', 'Cotton', 'Soybean', 'Onion', 'Potato', 'Maize']
    assert 'modal_price' in record

def test_historical_prices_endpoint(client):
    response = client.get('/api/market-prices/history?commodity=Tomato&timeframe=30d')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['commodity'] == 'Tomato'
    assert 'history' in json_data
    assert len(json_data['history']) > 0
    assert 'percentage_change' in json_data
