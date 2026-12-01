import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink, Navigate } from 'react-router-dom';
import { Sprout } from 'lucide-react';
import Dashboard from './pages/Dashboard';
import CropSelection from './pages/CropSelection';
import DiseaseId from './pages/DiseaseId';
import Solutions from './pages/Solutions';
import Weather from './pages/Weather';
import MarketPrices from './pages/MarketPrices';
import Fertilizer from './pages/Fertilizer';
import Login from './pages/Login';
import Register from './pages/Register';
import './App.css';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  const handleLogin = () => {
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
  };

  // A protected layout that includes the Navbar
  const ProtectedLayout = ({ children }) => {
    if (!isAuthenticated) {
      return <Navigate to="/login" replace />;
    }

    return (
      <div className="app-container">
        <nav className="navbar">
          <div className="nav-brand">
            <div className="brand-icon-bg">
              <Sprout className="brand-icon" size={24} />
            </div>
            <span className="font-bold text-xl">AgriSmart</span>
          </div>
          <div className="nav-links">
            <NavLink to="/" className={({isActive}) => isActive ? "nav-link active-link" : "nav-link"} end>
              Dashboard
            </NavLink>
            <NavLink to="/crop" className={({isActive}) => isActive ? "nav-link active-link" : "nav-link"}>
              Crop Recommendation
            </NavLink>
            <NavLink to="/disease" className={({isActive}) => isActive ? "nav-link active-link" : "nav-link"}>
              Disease Detection
            </NavLink>
            <NavLink to="/solutions" className={({isActive}) => isActive ? "nav-link active-link" : "nav-link"}>
              Disease Solutions
            </NavLink>
            <NavLink to="/market" className={({isActive}) => isActive ? "nav-link active-link" : "nav-link"}>
              Market Prices
            </NavLink>
            <NavLink to="/fertilizer" className={({isActive}) => isActive ? "nav-link active-link" : "nav-link"}>
              Fertilizer
            </NavLink>
            <NavLink to="/weather" className={({isActive}) => isActive ? "nav-link active-link" : "nav-link"}>
              Weather
            </NavLink>
            <button onClick={handleLogout} className="nav-link logout-btn">
              Logout
            </button>
          </div>
        </nav>

        <main className="main-content">
          {children}
        </main>
      </div>
    );
  };

  return (
    <Router>
      <Routes>
        {/* Public Routes */}
        <Route 
          path="/login" 
          element={isAuthenticated ? <Navigate to="/" replace /> : <Login onLogin={handleLogin} />} 
        />
        <Route 
          path="/register" 
          element={isAuthenticated ? <Navigate to="/" replace /> : <Register onLogin={handleLogin} />} 
        />

        {/* Protected Routes */}
        <Route path="/" element={<ProtectedLayout><Dashboard /></ProtectedLayout>} />
        <Route path="/crop" element={<ProtectedLayout><CropSelection /></ProtectedLayout>} />
        <Route path="/disease" element={<ProtectedLayout><DiseaseId /></ProtectedLayout>} />
        <Route path="/solutions" element={<ProtectedLayout><Solutions /></ProtectedLayout>} />
        <Route path="/market" element={<ProtectedLayout><MarketPrices /></ProtectedLayout>} />
        <Route path="/fertilizer" element={<ProtectedLayout><Fertilizer /></ProtectedLayout>} />
        <Route path="/weather" element={<ProtectedLayout><Weather /></ProtectedLayout>} />
        
        {/* Fallback */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
