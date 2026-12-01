import React from 'react';
import { Search, RefreshCw, MapPin, Building2, Tag, Calendar } from 'lucide-react';
import './MarketFilters.css';

const INDIAN_STATES = [
  'All States', 'Maharashtra', 'Punjab', 'Gujarat', 'Madhya Pradesh', 
  'Uttar Pradesh', 'Andhra Pradesh', 'Karnataka', 'Tamil Nadu', 'Rajasthan', 'Haryana'
];

const COMMODITIES = [
  'All Commodities',
  'Tomato',
  'Wheat',
  'Rice',
  'Cotton',
  'Soybean',
  'Onion',
  'Potato',
  'Maize',
  'Groundnut',
  'Chilli',
  'Garlic',
  'Mustard',
  'Sugarcane'
];

const MarketFilters = ({
  selectedState,
  setSelectedState,
  selectedDistrict,
  setSelectedDistrict,
  selectedMarket,
  setSelectedMarket,
  selectedCommodity,
  setSelectedCommodity,
  selectedDate,
  setSelectedDate,
  onSearch,
  onRefresh,
  isLoading
}) => {
  return (
    <div className="market-filters-card glass-card">
      <div className="filters-header">
        <h3 className="filters-title">Filter Market Prices</h3>
        <button className="refresh-btn btn-secondary" onClick={onRefresh} disabled={isLoading}>
          <RefreshCw size={16} className={isLoading ? 'spin-icon' : ''} /> Refresh
        </button>
      </div>

      <div className="filters-grid">
        <div className="filter-item">
          <label><MapPin size={14} /> State</label>
          <select 
            value={selectedState} 
            onChange={(e) => setSelectedState(e.target.value)}
            className="filter-select"
          >
            {INDIAN_STATES.map((st) => (
              <option key={st} value={st === 'All States' ? 'all' : st}>{st}</option>
            ))}
          </select>
        </div>

        <div className="filter-item">
          <label><Building2 size={14} /> District</label>
          <input 
            type="text" 
            placeholder="e.g. Nashik, Ludhiana..."
            value={selectedDistrict}
            onChange={(e) => setSelectedDistrict(e.target.value)}
            className="filter-input"
          />
        </div>

        <div className="filter-item">
          <label><Building2 size={14} /> Market / Mandi</label>
          <input 
            type="text" 
            placeholder="e.g. Pimpalgaon, Lasalgaon..."
            value={selectedMarket}
            onChange={(e) => setSelectedMarket(e.target.value)}
            className="filter-input"
          />
        </div>

        <div className="filter-item">
          <label><Tag size={14} /> Crop / Commodity</label>
          <select 
            value={selectedCommodity} 
            onChange={(e) => setSelectedCommodity(e.target.value)}
            className="filter-select"
          >
            {COMMODITIES.map((c) => (
              <option key={c} value={c === 'All Commodities' ? 'all' : c}>{c}</option>
            ))}
          </select>
        </div>

        <div className="filter-item">
          <label><Calendar size={14} /> Date</label>
          <input 
            type="date" 
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            className="filter-input"
          />
        </div>
      </div>

      <div className="filters-action mt-4">
        <button className="btn-primary search-submit-btn" onClick={onSearch} disabled={isLoading}>
          <Search size={18} /> {isLoading ? 'Searching...' : 'Search Market Prices'}
        </button>
      </div>
    </div>
  );
};

export default MarketFilters;
