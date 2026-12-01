import React, { useState, useEffect, useCallback } from 'react';
import { useSearchParams } from 'react-router-dom';

import MarketFilters from '../components/MarketFilters';
import MarketPriceCard from '../components/MarketPriceCard';
import MarketPriceTable from '../components/MarketPriceTable';
import MarketPriceChart from '../components/MarketPriceChart';

import {
  LayoutGrid,
  List,
  AlertTriangle,
  CheckCircle,
  Database,
  RefreshCw
} from 'lucide-react';

import { apiFetch } from '../api';
import './MarketPrices.css';

const getLocalToday = () => {
  const today = new Date();
  const year = today.getFullYear();
  const month = String(today.getMonth() + 1).padStart(2, '0');
  const day = String(today.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
};

const MarketPrices = () => {
  const [searchParams] = useSearchParams();
  const urlCrop = searchParams.get('commodity');

  const [selectedState, setSelectedState] = useState('Karnataka');
  const [selectedDistrict, setSelectedDistrict] = useState('Koppal');
  const [selectedMarket, setSelectedMarket] = useState('Gangavathi');
  const [selectedCommodity, setSelectedCommodity] = useState(urlCrop || 'Tomato');
  const [selectedDate, setSelectedDate] = useState(getLocalToday());

  const [viewMode, setViewMode] = useState('cards');
  const [marketPrices, setMarketPrices] = useState([]);
  const [historyData, setHistoryData] = useState(null);
  const [timeframe, setTimeframe] = useState('30d');

  const [dataSource, setDataSource] = useState('');
  const [apiStatus, setApiStatus] = useState('checking');
  const [statusMsg, setStatusMsg] = useState('');
  const [lastUpdated, setLastUpdated] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const fetchPrices = useCallback(async () => {
    setIsLoading(true);
    setStatusMsg('');

    try {
      const params = new URLSearchParams();

      if (selectedState && selectedState !== 'all') params.set('state', selectedState);
      if (selectedDistrict.trim()) params.set('district', selectedDistrict.trim());
      if (selectedMarket.trim()) params.set('market', selectedMarket.trim());
      if (selectedCommodity && selectedCommodity !== 'all') {
        params.set('commodity', selectedCommodity);
      }
      if (selectedDate) params.set('date', selectedDate);

      const response = await apiFetch(`/api/market-prices?${params.toString()}`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'The market-price request failed.');
      }

      const records = Array.isArray(data.data) ? data.data : [];
      const validRecords = records.filter((item) => (
        item &&
        item.modal_price !== null &&
        item.modal_price !== undefined &&
        item.modal_price !== '' &&
        Number.isFinite(Number(item.modal_price)) &&
        item.price_date
      ));

      setMarketPrices(validRecords);
      setDataSource(data.source || 'AGMARKNET');
      setLastUpdated(data.last_updated || '');

      if (validRecords.length > 0 && data.status === 'live') {
        setApiStatus('live');
        setStatusMsg('Reported market-price data was returned for these filters.');
      } else if (validRecords.length > 0 && data.status === 'stale') {
        setApiStatus('stale');
        setStatusMsg(data.message || 'Showing the latest available reported date, not the selected date.');
      } else if (validRecords.length > 0 && (data.status === 'cached' || data.is_cached)) {
        setApiStatus('cached');
        setStatusMsg(data.message || 'Showing previously saved data.');
      } else {
        setApiStatus('unavailable');
        setStatusMsg(
          data.message ||
          'No valid price records were returned for the selected date and filters.'
        );
      }
    } catch (error) {
      console.error('Failed to fetch market prices:', error);
      setMarketPrices([]);
      setApiStatus('error');
      setStatusMsg(error.message || 'Unable to connect to the market-price service.');
    } finally {
      setIsLoading(false);
    }
  }, [
    selectedState,
    selectedDistrict,
    selectedMarket,
    selectedCommodity,
    selectedDate
  ]);

  const fetchHistory = useCallback(async () => {
    try {
      const params = new URLSearchParams();
      params.set('commodity', selectedCommodity && selectedCommodity !== 'all'
        ? selectedCommodity
        : 'Tomato');
      params.set('state', selectedState && selectedState !== 'all'
        ? selectedState
        : 'Karnataka');
      if (selectedDistrict.trim()) params.set('district', selectedDistrict.trim());
      params.set('timeframe', timeframe);

      const response = await apiFetch(
        `/api/market-prices/history?${params.toString()}`
      );

      if (!response.ok) {
        setHistoryData(null);
        return;
      }

      setHistoryData(await response.json());
    } catch (error) {
      console.error('Failed to fetch market history:', error);
      setHistoryData(null);
    }
  }, [selectedCommodity, selectedState, selectedDistrict, timeframe]);

  useEffect(() => {
    if (urlCrop && urlCrop !== selectedCommodity) {
      setSelectedCommodity(urlCrop);
    }
  }, [urlCrop, selectedCommodity]);

  useEffect(() => {
    fetchPrices();
  }, [fetchPrices]);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  const handleSearch = () => {
    fetchPrices();
    fetchHistory();
  };

  const handleTimeframeChange = (newTimeframe) => {
    setTimeframe(newTimeframe);
  };

  const hasPrices = marketPrices.length > 0;

  return (
    <div className="market-prices-page animate-fade-in">
      <header className="page-header">
        <h1 className="page-title font-serif">Mandi Market Prices</h1>
        <p className="page-subtitle">
          Check reported minimum, maximum and modal prices for agricultural
          commodities by state, district, market and date.
        </p>
        <p className="text-xs text-slate-500 mt-2">
          Market prices are reported periodically, not tick by tick. Each result
          shows its reported date when available.
        </p>
      </header>

      {(apiStatus === 'live' || apiStatus === 'cached' || apiStatus === 'stale' ||
        apiStatus === 'unavailable' || apiStatus === 'error') && (
        <div className={`status-banner glass-card mb-4 flex items-center gap-3 p-3 ${
          apiStatus === 'live' ? 'live-banner' :
          apiStatus === 'cached' ? 'cached-banner' : 'unavailable-banner'
        }`}>
          {apiStatus === 'live' ? (
            <CheckCircle size={20} className="text-emerald-600 flex-shrink-0" />
          ) : apiStatus === 'cached' ? (
            <Database size={20} className="text-amber-600 flex-shrink-0" />
          ) : (
            <AlertTriangle size={20} className="text-rose-600 flex-shrink-0" />
          )}
          <div>
            <strong>
              {apiStatus === 'live' ? 'Reported market data received' :
               apiStatus === 'cached' ? 'Previously saved data' :
               apiStatus === 'stale' ? 'Latest available reported data (date/location fallback)' :
               'No usable market-price data'}
            </strong>
            <span className="text-xs block">
              {statusMsg}
            </span>
          </div>
        </div>
      )}

      <MarketFilters
        selectedState={selectedState}
        setSelectedState={setSelectedState}
        selectedDistrict={selectedDistrict}
        setSelectedDistrict={setSelectedDistrict}
        selectedMarket={selectedMarket}
        setSelectedMarket={setSelectedMarket}
        selectedCommodity={selectedCommodity}
        setSelectedCommodity={setSelectedCommodity}
        selectedDate={selectedDate}
        setSelectedDate={setSelectedDate}
        onSearch={handleSearch}
        onRefresh={handleSearch}
        isLoading={isLoading}
      />

      <div className="meta-info-bar glass-card my-4">
        <div className="meta-item">
          <strong>Source:</strong> {dataSource || 'Not confirmed'}
        </div>
        <div className="meta-item">
          <strong>Retrieved:</strong> {lastUpdated || 'Not available'}
        </div>
        <div className="view-toggle">
          <button
            type="button"
            className={`toggle-btn ${viewMode === 'cards' ? 'active' : ''}`}
            onClick={() => setViewMode('cards')}
          >
            <LayoutGrid size={16} /> Cards
          </button>
          <button
            type="button"
            className={`toggle-btn ${viewMode === 'table' ? 'active' : ''}`}
            onClick={() => setViewMode('table')}
          >
            <List size={16} /> Table
          </button>
        </div>
        <button
          type="button"
          className="toggle-btn"
          onClick={handleSearch}
          disabled={isLoading}
        >
          <RefreshCw size={16} className={isLoading ? 'spin-icon' : ''} />
          Refresh
        </button>
      </div>

      <div className="market-content-grid">
        <div className="prices-display-column">
          {isLoading && !hasPrices ? (
            <div className="glass-card empty-card-msg p-6 text-center">
              Loading market-price records...
            </div>
          ) : !hasPrices ? (
            <div className="glass-card empty-card-msg p-6 text-center">
              <AlertTriangle size={42} className="mx-auto text-amber-500 mb-2" />
              <h3 className="font-bold text-slate-700">No market-price records found</h3>
              <p className="text-sm text-slate-500 mt-2">
                Try another crop or state. When the exact market has no report, the
                application may show a nearby/state-level report and clearly identify
                its actual market and reporting date.
              </p>
            </div>
          ) : viewMode === 'cards' ? (
            <div className="cards-grid">
              {marketPrices.map((item, index) => (
                <MarketPriceCard
                  key={item.id || `${item.market}-${item.commodity}-${index}`}
                  data={item}
                />
              ))}
            </div>
          ) : (
            <MarketPriceTable records={marketPrices} isDemoData={false} />
          )}
        </div>

        <div className="chart-display-column">
          <MarketPriceChart
            historyData={historyData}
            timeframe={timeframe}
            onTimeframeChange={handleTimeframeChange}
            commodity={selectedCommodity && selectedCommodity !== 'all'
              ? selectedCommodity
              : 'Tomato'}
          />
        </div>
      </div>
    </div>
  );
};

export default MarketPrices;
