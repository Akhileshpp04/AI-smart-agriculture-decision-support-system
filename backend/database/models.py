from datetime import datetime
from backend.database.db import db

class MarketPrice(db.Model):
    __tablename__ = 'market_prices'

    id = db.Column(db.Integer, primary_key=True)
    commodity = db.Column(db.String(100), nullable=False, index=True)
    variety = db.Column(db.String(100), default='Other')
    state = db.Column(db.String(100), nullable=False, index=True)
    district = db.Column(db.String(100), nullable=False, index=True)
    market = db.Column(db.String(100), nullable=False, index=True)
    min_price = db.Column(db.Float, nullable=False)
    max_price = db.Column(db.Float, nullable=False)
    modal_price = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(30), default='₹/quintal')
    price_date = db.Column(db.String(20), nullable=False, index=True)
    source = db.Column(db.String(100), default='Agmarknet / Data.gov.in')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_demo_data = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'commodity': self.commodity,
            'variety': self.variety,
            'state': self.state,
            'district': self.district,
            'market': self.market,
            'min_price': self.min_price,
            'max_price': self.max_price,
            'modal_price': self.modal_price,
            'unit': self.unit,
            'price_date': self.price_date,
            'source': self.source,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_demo_data': self.is_demo_data
        }

class CropRecommendationHistory(db.Model):
    __tablename__ = 'crop_recommendation_history'

    id = db.Column(db.Integer, primary_key=True)
    soil_type = db.Column(db.String(50), nullable=False)
    season = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    recommended_crop = db.Column(db.String(100), nullable=False)
    suitability_score = db.Column(db.Float, nullable=False)
    combined_score = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'soil_type': self.soil_type,
            'season': self.season,
            'state': self.state,
            'recommended_crop': self.recommended_crop,
            'suitability_score': self.suitability_score,
            'combined_score': self.combined_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class DiseaseDetectionHistory(db.Model):
    __tablename__ = 'disease_detection_history'

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    crop = db.Column(db.String(100), nullable=True)
    predicted_disease = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='success')
    model_version = db.Column(db.String(50), default='ResNet18-UNet-v1.0')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'crop': self.crop,
            'predicted_disease': self.predicted_disease,
            'confidence': self.confidence,
            'status': self.status,
            'model_version': self.model_version,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# Alias for backwards compatibility / prompt specifications
DiseasePrediction = DiseaseDetectionHistory

