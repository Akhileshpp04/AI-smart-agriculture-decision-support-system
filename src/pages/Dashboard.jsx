import React from 'react';
import { Link } from 'react-router-dom';
import { Sprout, Bug, Lightbulb, ArrowRight } from 'lucide-react';
import './Dashboard.css';

const Dashboard = () => {
  return (
    <div className="dashboard animate-fade-in">
      <header className="page-header">
        <h1 className="page-title text-gradient font-bold">Smart Agriculture Assistant</h1>
        <p className="page-subtitle">
          Empowering farmers with AI-driven insights for crop selection, disease detection, and targeted treatments.
        </p>
      </header>

      <div className="dashboard-grid">
        <div className="glass-card module-card">
          <div className="card-icon-wrapper crop-icon">
            <Sprout size={32} />
          </div>
          <h2>Crop Selection</h2>
          <p>Analyze your soil metrics and environmental data to find the most profitable and suitable crop for your land.</p>
          <Link to="/crop" className="btn-primary mt-auto">
            Try Now <ArrowRight size={18} />
          </Link>
        </div>

        <div className="glass-card module-card">
          <div className="card-icon-wrapper disease-icon">
            <Bug size={32} />
          </div>
          <h2>Disease Identification</h2>
          <p>Upload a photo of a sick plant leaf. Our AI will instantly identify the disease and assess its severity.</p>
          <Link to="/disease" className="btn-primary mt-auto">
            Scan Plant <ArrowRight size={18} />
          </Link>
        </div>

        <div className="glass-card module-card">
          <div className="card-icon-wrapper solution-icon">
            <Lightbulb size={32} />
          </div>
          <h2>Solution Recommendation</h2>
          <p>Get personalized, actionable treatments including organic remedies and chemical fertilizers for identified issues.</p>
          <Link to="/solutions" className="btn-primary mt-auto">
            View Solutions <ArrowRight size={18} />
          </Link>
        </div>
      </div>
      
      <div className="glass-card stats-section">
        <div className="stat-item">
          <h3>98%</h3>
          <p>Accuracy</p>
        </div>
        <div className="stat-item">
          <h3>50+</h3>
          <p>Crops Supported</p>
        </div>
        <div className="stat-item">
          <h3>100+</h3>
          <p>Diseases Detectable</p>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
