import React from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, ShieldCheck, Droplets, Leaf, Beaker, Layers, Info, TrendingUp } from 'lucide-react';
import './DiseaseResultCard.css';

const DiseaseResultCard = ({ result, originalPreviewUrl, onUploadNewImage }) => {
  const navigate = useNavigate();

  if (!result || !result.success) return null;

  const {
    plant,
    crop,
    disease,
    confidence,
    confidence_pct,
    severity = 'Medium',
    description,
    symptoms = [],
    organic_solutions = [],
    chemical_controls = [],
    prevention,
    recommended_action,
    irrigation_guidance,
    fertilizer_guidance,
    segmentation = {},
    top_predictions = []
  } = result;

  const cropName = plant || crop || 'Crop';
  const displayConfidence = confidence_pct !== undefined ? confidence_pct : (confidence > 1 ? confidence : Math.round(confidence * 100));
  const { mask_image_b64, segmented_leaf_b64 } = segmentation;

  const handleNavigateToMarket = () => {
    navigate(`/market?commodity=${encodeURIComponent(cropName)}`);
  };

  return (
    <div className="disease-result-card glass-card animate-fade-in">
      <div className="disease-card-header">
        <div>
          <span className="crop-badge">{cropName} Diagnostic</span>
          <h2 className="disease-name-title">{disease}</h2>
        </div>

        <div className="confidence-pill">
          <span className="conf-score">{displayConfidence}%</span>
          <span className="conf-label">{result.model_version || 'AI Model Confidence'}</span>
        </div>
      </div>

      <div className="status-banner-row flex flex-wrap items-center justify-between gap-3">
        <div className={`severity-tag severity-${severity.toLowerCase()}`}>
          <AlertTriangle size={18} /> Severity: {severity}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {onUploadNewImage && (
            <button 
              className="btn-secondary flex items-center gap-2 text-sm"
              onClick={onUploadNewImage}
            >
              Diagnose Another Leaf
            </button>
          )}

          <button 
            className="btn-primary market-link-btn flex items-center gap-2"
            onClick={handleNavigateToMarket}
          >
            <TrendingUp size={18} /> View Current {cropName} Market Prices
          </button>
        </div>
      </div>

      {top_predictions.length > 1 && (
        <div className="alt-preds-row my-2">
          <span className="text-xs text-slate-500 font-semibold">Alternative Matches:</span>
          {top_predictions.slice(1, 3).map((alt, i) => (
            <span key={i} className="alt-chip text-xs">
              {alt.disease} ({alt.confidence_pct || (alt.confidence > 1 ? alt.confidence : Math.round(alt.confidence * 100))}%)
            </span>
          ))}
        </div>
      )}

      {/* U-Net Segmentation Visual Pipeline */}
      <div className="unet-segmentation-box mt-4">
        <h4 className="box-title flex items-center gap-2">
          <Layers size={18} className="text-primary-600" /> U-Net Semantic Segmentation Pipeline
        </h4>
        <div className="visual-pipeline-grid">
          {originalPreviewUrl && (
            <div className="pipeline-img-card">
              <span className="img-label">1. Original Input Leaf</span>
              <img src={originalPreviewUrl} alt="Original Input" className="pipeline-img" />
            </div>
          )}

          {mask_image_b64 && (
            <div className="pipeline-img-card">
              <span className="img-label">2. U-Net Binary Mask</span>
              <img src={mask_image_b64} alt="U-Net Mask" className="pipeline-img" />
            </div>
          )}

          {segmented_leaf_b64 && (
            <div className="pipeline-img-card">
              <span className="img-label">3. Segmented Region</span>
              <img src={segmented_leaf_b64} alt="Segmented Leaf" className="pipeline-img" />
            </div>
          )}
        </div>
      </div>

      {/* Detailed Disease Overview */}
      {description && (
        <div className="disease-description-box mt-4">
          <h4 className="box-title flex items-center gap-2">
            <Info size={18} className="text-primary-700" /> Disease Overview
          </h4>
          <p className="desc-text">{description}</p>
        </div>
      )}

      {/* Symptoms */}
      {symptoms.length > 0 && (
        <div className="symptoms-section mt-4">
          <h4 className="box-title">Identified Symptoms:</h4>
          <ul className="symptoms-list-grid">
            {symptoms.map((symptom, idx) => (
              <li key={idx}><CheckCircle2 size={16} className="text-primary-600 flex-shrink-0" /> {symptom}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Multi-Tier Solutions */}
      <div className="solutions-grid mt-4">
        {/* Organic Solutions */}
        {organic_solutions.length > 0 && (
          <div className="solution-col organic-col">
            <h4 className="sol-heading text-emerald-800">
              <Leaf size={18} /> Organic & Biological Remedies
            </h4>
            <ul>
              {organic_solutions.map((org, i) => (
                <li key={i}>{org}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Chemical Controls */}
        {chemical_controls.length > 0 && (
          <div className="solution-col chemical-col">
            <h4 className="sol-heading text-sky-800">
              <Beaker size={18} /> Chemical Treatments
            </h4>
            <ul>
              {chemical_controls.map((chem, i) => (
                <li key={i}>{chem}</li>
              ))}
            </ul>
            <p className="pesticide-warning">* Safety Warning: Strictly follow product labels and use protective gloves/masks during chemical application.</p>
          </div>
        )}
      </div>

      {/* Additional Management Guidance */}
      <div className="guidance-cards-row mt-4">
        {prevention && (
          <div className="guidance-card">
            <h5><ShieldCheck size={16} color="#059669" /> Long-Term Prevention</h5>
            <p>{prevention}</p>
          </div>
        )}

        {irrigation_guidance && (
          <div className="guidance-card">
            <h5><Droplets size={16} color="#0284c7" /> Irrigation Guidance</h5>
            <p>{irrigation_guidance}</p>
          </div>
        )}

        {fertilizer_guidance && (
          <div className="guidance-card">
            <h5><Leaf size={16} color="#d97706" /> Fertilizer Guidance</h5>
            <p>{fertilizer_guidance}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default DiseaseResultCard;
