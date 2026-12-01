import React from 'react';
import { Sprout, CheckCircle2, TrendingUp, DollarSign, Info, MapPin } from 'lucide-react';
import './CropRecommendationCard.css';

const CropRecommendationCard = ({ item, rank }) => {
  if (!item) return null;

  const {
    crop_name,
    description,
    final_combined_score,
    suitability_score,
    market_score,
    weather_score,
    current_modal_price,
    min_price,
    max_price,
    unit = '₹/quintal',
    market_name,
    price_date,
    reasons = [],
    potential_revenue_range,
    disclaimer
  } = item;

  return (
    <div className="crop-rec-card glass-card animate-fade-in">
      {rank && (
        <div className={`rank-badge ${rank === 1 ? 'rank-top' : ''}`}>
          Rank #{rank}
        </div>
      )}

      <div className="rec-card-header">
        <div className="crop-info">
          <div className="crop-icon-bg">
            <Sprout size={32} className="crop-icon" />
          </div>
          <div>
            <h3 className="crop-title">{crop_name}</h3>
            <p className="crop-desc">{description}</p>
          </div>
        </div>

        <div className="score-badge-box">
          <span className="score-num">{final_combined_score}%</span>
          <span className="score-label">Combined Score</span>
        </div>
      </div>

      <div className="score-breakdown-grid">
        <div className="score-chip">
          <span className="chip-label">Agronomic Suitability (60%)</span>
          <span className="chip-val">{suitability_score}%</span>
          <div className="mini-progress"><div className="mini-fill" style={{ width: `${suitability_score}%` }}></div></div>
        </div>

        <div className="score-chip">
          <span className="chip-label">Market Price Rating (25%)</span>
          <span className="chip-val">{market_score}%</span>
          <div className="mini-progress"><div className="mini-fill price-fill" style={{ width: `${market_score}%` }}></div></div>
        </div>

        <div className="score-chip">
          <span className="chip-label">Season/Weather (15%)</span>
          <span className="chip-val">{weather_score}%</span>
          <div className="mini-progress"><div className="mini-fill weather-fill" style={{ width: `${weather_score}%` }}></div></div>
        </div>
      </div>

      <div className="market-price-details-box">
        <div className="price-main-info">
          <div className="price-item">
            <span className="p-label"><TrendingUp size={14} /> Modal Price</span>
            <span className="p-val modal-green">₹{current_modal_price?.toLocaleString('en-IN')} <small>{unit}</small></span>
          </div>

          <div className="price-item">
            <span className="p-label">Price Range</span>
            <span className="p-val-sub">₹{min_price?.toLocaleString('en-IN')} - ₹{max_price?.toLocaleString('en-IN')}</span>
          </div>

          <div className="price-item">
            <span className="p-label"><MapPin size={14} /> Market</span>
            <span className="p-val-sub">{market_name} ({price_date})</span>
          </div>

          <div className="price-item revenue-item">
            <span className="p-label"><DollarSign size={14} /> Potential Revenue / Acre</span>
            <span className="p-val-revenue">{potential_revenue_range}</span>
          </div>
        </div>
      </div>

      <div className="reasons-section">
        <h4 className="reasons-heading">Key Recommendation Reasons:</h4>
        <ul className="reasons-list">
          {reasons.map((reason, idx) => (
            <li key={idx}>
              <CheckCircle2 size={16} className="text-primary-600 flex-shrink-0" />
              <span>{reason}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="disclaimer-note">
        <Info size={14} className="flex-shrink-0" />
        <span>{disclaimer || "Potential market value is a price indicator only and does not guarantee farmer net profit."}</span>
      </div>
    </div>
  );
};

export default CropRecommendationCard;
