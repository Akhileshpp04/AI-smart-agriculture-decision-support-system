import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Sprout, Mail, Lock, User, UserPlus } from 'lucide-react';
import './Auth.css';

const Register = ({ onLogin }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = (e) => {
    e.preventDefault();
    setIsLoading(true);
    
    // Save to localStorage to simulate a real backend registration
    localStorage.setItem('agriSmartUser', JSON.stringify({ email, password }));

    // Simulate API call delay
    setTimeout(() => {
      setIsLoading(false);
      onLogin();
      navigate('/');
    }, 1000);
  };

  return (
    <div className="auth-container animate-fade-in">
      <div className="auth-card glass-card">
        <div className="auth-header">
          <div className="auth-brand-icon">
            <Sprout size={32} color="white" />
          </div>
          <h1 className="font-serif text-3xl font-bold mt-4 text-primary-900">Create Account</h1>
          <p className="text-secondary mt-2">Join AgriSmart to optimize your farm's potential</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label className="section-label flex items-center gap-2">
              <User size={16} /> Full Name
            </label>
            <input 
              type="text" 
              className="form-input" 
              placeholder="John Doe" 
              required
            />
          </div>

          <div className="form-group">
            <label className="section-label flex items-center gap-2">
              <Mail size={16} /> Email Address
            </label>
            <input 
              type="email" 
              className="form-input" 
              placeholder="farmer@agrismart.com" 
              required
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="section-label flex items-center gap-2">
              <Lock size={16} /> Password
            </label>
            <input 
              type="password" 
              className="form-input" 
              placeholder="Create a strong password" 
              required
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          <button type="submit" className="get-recommendation-btn flex items-center justify-center gap-2 mt-6" disabled={isLoading}>
            {isLoading ? 'Creating Account...' : <><UserPlus size={20} /> Sign Up</>}
          </button>
        </form>

        <div className="auth-footer">
          <p className="text-secondary">
            Already have an account? <Link to="/login" className="text-primary-600 font-bold hover-underline">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Register;
