import io
import json
import os
import sys
import pytest
from PIL import Image

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from backend.app import create_app
from backend.database.db import db
from backend.database.models import MarketPrice

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client

def create_dummy_image(color=(34, 139, 34), size=(200, 200)):
    """Creates a green leaf-like PIL image buffer."""
    img = Image.new('RGB', size, color=color)
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)
    return buf

def create_non_plant_image(color=(255, 0, 0), size=(200, 200)):
    """Creates a solid red non-vegetation PIL image buffer."""
    img = Image.new('RGB', size, color=color)
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    buf.seek(0)
    return buf

def test_disease_detection_non_plant_image(client):
    """Test 2: Uploading non-plant image must be rejected."""
    img_buf = create_non_plant_image()
    data = {'image': (img_buf, 'test_car.jpg')}
    response = client.post('/api/disease-detection', data=data, content_type='multipart/form-data')
    assert response.status_code in [400, 200]
    res_json = response.get_json()
    assert res_json['success'] is False
    assert res_json['status'] == 'invalid_image'
    assert 'Please upload a clear plant leaf image.' in res_json['message']

def test_disease_detection_valid_leaf(client):
    """Test 1: Uploading valid green leaf image."""
    img_buf = create_dummy_image()
    data = {'image': (img_buf, 'test_leaf.jpg')}
    response = client.post('/api/disease-detection', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    res_json = response.get_json()
    assert res_json['success'] is True
    assert 'disease' in res_json

def test_disease_predict_alias_route(client):
    """Test alias endpoint /api/disease/predict/."""
    img_buf = create_dummy_image()
    data = {'image': (img_buf, 'test_leaf2.jpg')}
    response = client.post('/api/disease/predict/', data=data, content_type='multipart/form-data')
    assert response.status_code == 200

def test_diseases_knowledge_base_endpoints(client):
    """Test GET /api/diseases/ and GET /api/diseases/<id>."""
    res1 = client.get('/api/diseases/')
    assert res1.status_code == 200
    assert len(res1.get_json()['diseases']) > 0

    res2 = client.get('/api/diseases/cereal_leaf_rust')
    assert res2.status_code == 200
    assert res2.get_json()['disease']['crop'] == 'Wheat'

def test_market_prices_endpoint(client):
    """Test GET /api/market-prices across India."""
    res = client.get('/api/market-prices?state=Punjab&commodity=Wheat')
    assert res.status_code == 200
    res_json = res.get_json()
    assert res_json['success'] is True
    assert len(res_json['data']) >= 1
    assert res_json['data'][0]['market'] == 'Ludhiana Main Mandi'

def test_market_prices_cached_db_data(client):
    """Test market price retrieval when DB contains cached records."""
    with client.application.app_context():
        cached = MarketPrice(
            commodity='Tomato',
            variety='Hybrid',
            state='Karnataka',
            district='Udupi',
            market='Udupi APMC',
            min_price=2200.0,
            max_price=2800.0,
            modal_price=2500.0,
            unit='₹/quintal',
            price_date='2026-09-07',
            source='Data.gov.in (Agmarknet Live API)',
            is_demo_data=False
        )
        db.session.add(cached)
        db.session.commit()

    res = client.get('/api/market-prices?state=Karnataka&commodity=Tomato')
    assert res.status_code == 200
    res_json = res.get_json()
    assert res_json['success'] is True
    assert res_json['status'] == 'cached'
    assert res_json['is_cached'] is True
    assert len(res_json['data']) >= 1
