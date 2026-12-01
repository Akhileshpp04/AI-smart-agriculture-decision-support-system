import pytest
import os
import sys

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

def test_crop_recommendation_endpoint(client):
    payload = {
        "soil": "Black",
        "season": "Kharif",
        "state": "Maharashtra",
        "acreage": 2.0
    }
    response = client.post('/api/crop-recommendation', json=payload)
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'recommendations' in json_data
    assert len(json_data['recommendations']) > 0
    top_crop = json_data['recommendations'][0]
    assert 'final_combined_score' in top_crop
    assert 'suitability_score' in top_crop
    assert 'current_modal_price' in top_crop
    assert 'potential_revenue_range' in top_crop
