import React, { useState } from 'react';
import CropRecommendationCard from '../components/CropRecommendationCard';
import { Mountain, Sprout, Info, AlertCircle } from 'lucide-react';
import { apiFetch } from '../api';
import './CropSelection.css';

const CropSelection = () => {
  const [formData, setFormData] = useState({
    soil: 'Loamy',
    season: 'Kharif',
    state: 'Maharashtra',
    acreage: '1.0'
  });

  const [recommendations, setRecommendations] = useState([]);
  const [isDemoData, setIsDemoData] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const soils = [
    'Loamy',
    'Clay',
    'Black',
    'Sandy',
    'Alluvial',
    'Silt',
    'Peaty',
    'Chalky'
  ];

  const seasons = [
    { id: 'Kharif', label: 'Kharif (Monsoon)' },
    { id: 'Rabi', label: 'Rabi (Winter)' },
    { id: 'Zaid', label: 'Zaid (Summer)' }
  ];

  const handleSelection = (field, value) => {
    setFormData((prev) => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setIsLoading(true);
    setErrorMsg('');
    setRecommendations([]);

    try {
      const response = await apiFetch('/api/crop-recommendation', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          ...formData,
          acreage: Number(formData.acreage)
        })
      });

      const data = await response.json();

      if (response.ok) {
        setRecommendations(data.recommendations || []);
        setIsDemoData(data.is_demo_data || false);
      } else {
        setErrorMsg(
          data.error || 'Failed to calculate recommendations.'
        );
      }
    } catch (err) {
      console.error('Error fetching crop recommendations:', err);

      setErrorMsg(
        'Failed to connect to AI server. Please check that the Flask backend is running.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="crop-selection animate-fade-in">

      {/* PAGE HEADER */}
      <header className="page-header">
        <h1 className="page-title">
          Price-Aware Crop Recommendation
        </h1>

        <p className="page-subtitle">
          AI recommendation engine combining agronomic soil suitability
          (60%), real-time market prices (25%), and weather (15%).
        </p>
      </header>

      {/* MAIN GRID */}
      <div className="crop-container">

        {/* LEFT COLUMN - FORM */}
        <div className="form-panel glass-card">

          <form onSubmit={handleSubmit}>

            {/* SOIL TYPE */}
            <div className="form-group">
              <label className="form-label">
                Soil Type *
              </label>

              <div className="option-buttons">
                {soils.map((soil) => (
                  <button
                    key={soil}
                    type="button"
                    className={`option-button ${
                      formData.soil === soil ? 'selected' : ''
                    }`}
                    onClick={() =>
                      handleSelection('soil', soil)
                    }
                  >
                    {soil}
                  </button>
                ))}
              </div>
            </div>

            {/* GROWING SEASON */}
            <div className="form-group">
              <label className="form-label">
                Growing Season *
              </label>

              <div className="option-buttons">
                {seasons.map((season) => (
                  <button
                    key={season.id}
                    type="button"
                    className={`option-button ${
                      formData.season === season.id ? 'selected' : ''
                    }`}
                    onClick={() =>
                      handleSelection('season', season.id)
                    }
                  >
                    {season.label}
                  </button>
                ))}
              </div>
            </div>

            {/* STATE */}
            <div className="form-group">
              <label
                htmlFor="state"
                className="form-label"
              >
                State / Region *
              </label>

              <select
                id="state"
                name="state"
                className="form-input"
                value={formData.state}
                onChange={(e) =>
                  handleSelection('state', e.target.value)
                }
                required
              >
                <option value="Maharashtra">
                  Maharashtra
                </option>

                <option value="Punjab">
                  Punjab
                </option>

                <option value="Gujarat">
                  Gujarat
                </option>

                <option value="Madhya Pradesh">
                  Madhya Pradesh
                </option>

                <option value="Uttar Pradesh">
                  Uttar Pradesh
                </option>

                <option value="Andhra Pradesh">
                  Andhra Pradesh
                </option>

                <option value="Karnataka">
                  Karnataka
                </option>
              </select>
            </div>

            {/* FARM SIZE */}
            <div className="form-group">
              <label
                htmlFor="acreage"
                className="form-label"
              >
                Farm Size (Acreage)
              </label>

              <input
                id="acreage"
                name="acreage"
                type="number"
                step="0.5"
                min="0.5"
                max="500"
                className="form-input"
                value={formData.acreage}
                onChange={(e) =>
                  handleSelection('acreage', e.target.value)
                }
                required
              />
            </div>

            {/* SUBMIT BUTTON */}
            <button
              type="submit"
              className="btn-primary recommendation-button"
              disabled={isLoading}
            >
              {isLoading ? (
                <span className="flex items-center justify-center gap-2">
                  <Sprout
                    className="spin-icon"
                    size={20}
                  />

                  Analyzing Soil & Market Prices...
                </span>
              ) : (
                'Get Price-Aware Recommendations'
              )}
            </button>

          </form>
        </div>

        {/* RIGHT COLUMN - RESULTS */}
        <div className="results-column">

          {/* ERROR */}
          {errorMsg && (
            <div className="error-alert-box">
              <AlertCircle size={20} />
              <span>{errorMsg}</span>
            </div>
          )}

          {/* DEMO DATA */}
          {isDemoData && recommendations.length > 0 && (
            <div className="demo-data-banner">
              <Info size={16} />

              <span>
                Market prices based on Agmarknet benchmark datasets.
              </span>
            </div>
          )}

          {/* RESULTS */}
          {recommendations.length > 0 ? (
            <div className="recommendations-list">
              {recommendations.map((item, idx) => (
                <CropRecommendationCard
                  key={idx}
                  item={item}
                  rank={idx + 1}
                />
              ))}
            </div>
          ) : (
            <div className="result-panel empty-state glass-card">

              <Mountain
                size={64}
                className="empty-icon"
                strokeWidth={1}
                color="#a1a1aa"
              />

              <h3>
                Awaiting Input
              </h3>

              <p>
                Select your soil type, season, and location
                to calculate optimal crop rankings.
              </p>

            </div>
          )}

        </div>

      </div>
    </div>
  );
};

export default CropSelection;