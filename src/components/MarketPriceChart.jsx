import React from 'react';
import {
  TrendingUp,
  TrendingDown,
  Minus,
  Calendar,
  Clock
} from 'lucide-react';
import './MarketPriceChart.css';

const formatPrice = (value, unit = '₹/quintal') => {
  if (value === null || value === undefined || value === '') {
    return 'Not available';
  }
  const number = Number(value);
  if (!Number.isFinite(number)) return 'Not available';
  return `₹${number.toLocaleString('en-IN')} ${unit}`;
};

const formatDate = (value) => {
  if (!value) return 'Date not reported';
  const date = new Date(`${value}T00:00:00`);
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleDateString('en-IN');
};

const MarketPriceChart = ({
  historyData,
  timeframe,
  onTimeframeChange,
  commodity
}) => {
  const rawHistory = Array.isArray(historyData?.history)
    ? historyData.history
    : [];

  const history = rawHistory.filter((item) => (
    item &&
    item.modal_price !== null &&
    item.modal_price !== undefined &&
    item.modal_price !== '' &&
    Number.isFinite(Number(item.modal_price)) &&
    item.date
  ));

  if (history.length === 0) {
    return (
      <div className="market-chart-card glass-card empty-chart">
        <Clock size={40} className="text-secondary opacity-40 mb-2" />
        <h3 className="chart-title">{commodity} Price Trend</h3>
        <p>No historical trend data is available for {commodity}.</p>
        <p className="text-xs text-slate-500 mt-2">
          The chart appears after actual market-price records are saved.
          No sample or estimated price is displayed.
        </p>
      </div>
    );
  }

  const unit = historyData?.unit || '₹/quintal';
  const latestPoint = history[history.length - 1];
  const previousPoint = history.length > 1 ? history[history.length - 2] : null;
  const currentPrice = Number(latestPoint.modal_price);
  const previousPrice = previousPoint ? Number(previousPoint.modal_price) : null;

  const percentageChange = previousPrice !== null && previousPrice !== 0
    ? Number((((currentPrice - previousPrice) / previousPrice) * 100).toFixed(2))
    : null;

  const trend = percentageChange === null
    ? 'unchanged'
    : percentageChange > 0
      ? 'up'
      : percentageChange < 0
        ? 'down'
        : 'unchanged';

  const svgWidth = 700;
  const svgHeight = 220;
  const padding = 35;
  const prices = history.map((item) => Number(item.modal_price));
  const actualMin = Math.min(...prices);
  const actualMax = Math.max(...prices);
  const spread = actualMax - actualMin;
  const paddingValue = spread === 0 ? Math.max(actualMax * 0.05, 1) : spread * 0.05;
  const minPrice = actualMin - paddingValue;
  const maxPrice = actualMax + paddingValue;
  const priceRange = maxPrice - minPrice || 1;

  const points = history.map((item, index) => {
    const x = padding +
      (index / (history.length - 1 || 1)) * (svgWidth - padding * 2);
    const y = svgHeight - padding -
      ((Number(item.modal_price) - minPrice) / priceRange) *
      (svgHeight - padding * 2);
    return { x, y, date: item.date, price: Number(item.modal_price) };
  });

  const pathD = points.reduce((path, point, index) =>
    index === 0 ? `M ${point.x} ${point.y}` : `${path} L ${point.x} ${point.y}`, '');

  const lastPoint = points[points.length - 1];
  const firstPoint = points[0];
  const areaD = `${pathD} L ${lastPoint.x} ${svgHeight - padding} L ${firstPoint.x} ${svgHeight - padding} Z`;
  const gradientId = `market-price-gradient-${String(commodity || 'crop').replace(/[^a-zA-Z0-9_-]/g, '')}`;

  return (
    <div className="market-chart-card glass-card">
      <div className="chart-header">
        <div>
          <h3 className="chart-title">{commodity} Price Trend</h3>
          <p className="chart-subtitle">
            Historical Mandi Modal Price ({String(timeframe || '30d').toUpperCase()})
          </p>
        </div>
        <div className="timeframe-buttons">
          {['7d', '30d', '3m', '6m'].map((tf) => (
            <button
              type="button"
              key={tf}
              className={`tf-btn ${timeframe === tf ? 'active' : ''}`}
              onClick={() => onTimeframeChange?.(tf)}
            >
              {tf.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      <div className="chart-metrics-bar">
        <div className="metric-box">
          <span className="metric-label">Latest Recorded Price</span>
          <span className="metric-val">{formatPrice(currentPrice, unit)}</span>
        </div>
        <div className="metric-box">
          <span className="metric-label">Previous Recorded Price</span>
          <span className="metric-val">
            {previousPrice === null ? 'Not available' : formatPrice(previousPrice, unit)}
          </span>
        </div>
        <div className="metric-box">
          <span className="metric-label">Change Between Records</span>
          <span className={`change-badge ${trend}`}>
            {trend === 'up' ? <TrendingUp size={18} /> :
             trend === 'down' ? <TrendingDown size={18} /> :
             <Minus size={18} />}
            {percentageChange === null
              ? 'Not available'
              : `${percentageChange > 0 ? '+' : ''}${percentageChange}%`}
          </span>
        </div>
      </div>

      <div className="svg-container">
        <svg
          viewBox={`0 0 ${svgWidth} ${svgHeight}`}
          className="trend-svg"
          role="img"
          aria-label={`${commodity} historical modal price chart`}
        >
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#22c55e" stopOpacity="0.35" />
              <stop offset="100%" stopColor="#22c55e" stopOpacity="0" />
            </linearGradient>
          </defs>
          {history.length > 1 && <path d={areaD} fill={`url(#${gradientId})`} />}
          {history.length > 1 && (
            <path d={pathD} fill="none" stroke="#16a34a" strokeWidth="3"
              strokeLinecap="round" strokeLinejoin="round" />
          )}
          {points.map((point, index) => (
            <g key={`${point.date}-${index}`} className="point-group">
              <circle cx={point.x} cy={point.y} r="4" fill="#15803d"
                stroke="#ffffff" strokeWidth="2" />
              <title>{`${formatDate(point.date)}: ${formatPrice(point.price, unit)}`}</title>
            </g>
          ))}
        </svg>
      </div>

      <div className="chart-footer">
        <span><Calendar size={14} /> Start: {formatDate(history[0]?.date)}</span>
        <span>End: {formatDate(latestPoint.date)}</span>
      </div>
    </div>
  );
};

export default MarketPriceChart;
