import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Sprout, Mail, Lock, LogIn } from 'lucide-react';
import './Auth.css';

const Login = ({ onLogin }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleSubmit = (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError('');
    
    setTimeout(() => {
      setIsLoading(false);
      
      // Get saved user from localStorage
      const savedUserStr = localStorage.getItem('agriSmartUser');
      
      if (savedUserStr) {
        const savedUser = JSON.parse(savedUserStr);
        if (savedUser.email === email && savedUser.password === password) {
          onLogin();
          navigate('/');
        } else {
          setError('Invalid email or password. Please try again.');
        }
      } else {
        setError('No account found. Please register first.');
      }
    }, 800);
  };

  return (
    <div className="auth-container animate-fade-in">
      <div className="auth-card glass-card">
        <div className="auth-header">
          <div className="auth-brand-icon">
            <Sprout size={32} color="white" />
          </div>
          <h1 className="font-serif text-3xl font-bold mt-4 text-primary-900">Welcome Back</h1>
          <p className="text-secondary mt-2">Sign in to access your farm dashboard</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          {error && (
            <div style={{ backgroundColor: '#fee2e2', color: '#991b1b', padding: '0.75rem', borderRadius: '0.5rem', marginBottom: '1rem', fontSize: '0.875rem' }}>
              {error}
            </div>
          )}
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
              placeholder="••••••••" 
              required
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>

          <div className="flex justify-between items-center mb-6 text-sm">
            <label className="flex items-center gap-2 text-secondary cursor-pointer">
              <input type="checkbox" className="accent-primary" /> Remember me
            </label>
            <a href="#" className="text-primary-600 hover-underline">Forgot password?</a>
          </div>

          <button type="submit" className="get-recommendation-btn flex items-center justify-center gap-2" disabled={isLoading}>
            {isLoading ? 'Signing In...' : <><LogIn size={20} /> Sign In</>}
          </button>
        </form>

        <div className="auth-footer">
          <p className="text-secondary">
            Don't have an account? <Link to="/register" className="text-primary-600 font-bold hover-underline">Sign up</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Login;
