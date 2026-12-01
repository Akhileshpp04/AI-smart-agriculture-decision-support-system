import pytest
import os
import io
import sys
from PIL import Image

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from backend.app import create_app
from backend.database.db import db

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client

def test_disease_detection_endpoint(client):
    # Create green leaf test image
    img = Image.new('RGB', (300, 300), color=(34, 139, 34))
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)

    data = {
        'image': (img_byte_arr, 'test_leaf.jpg')
    }
    response = client.post('/api/disease-detection', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'success'
    assert 'disease' in json_data
    assert 'confidence' in json_data
    assert json_data['confidence'] > 0.70
    assert 'description' in json_data
    assert 'organic_solutions' in json_data
    assert 'chemical_controls' in json_data
    assert 'top_predictions' in json_data
    assert len(json_data['top_predictions']) >= 1
    assert 'segmentation' in json_data
    assert 'mask_image_b64' in json_data['segmentation']

def test_diseases_catalog_endpoints(client):
    """Verify 39-class disease catalog list and detail lookup."""
    res1 = client.get('/api/diseases/')
    assert res1.status_code == 200
    diseases = res1.get_json()['diseases']
    assert len(diseases) >= 38

    res2 = client.get('/api/diseases/apple_scab')
    assert res2.status_code == 200
    assert res2.get_json()['disease']['crop'] == 'Apple'

    res3 = client.get('/api/diseases/tomato_early_blight')
    assert res3.status_code == 200
    assert res3.get_json()['disease']['crop'] == 'Tomato'
