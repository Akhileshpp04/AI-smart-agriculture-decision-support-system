import React from 'react';
import {
  Building2,
  Calendar,
  MapPin,
  Tag,
  Database,
  CheckCircle2
} from 'lucide-react';
import './MarketPriceCard.css';

const formatPrice = (value) => {
  if (value === null || value === undefined || value === '') return 'Not reported';
  const number = Number(value);
  if (!Number.isFinite(number)) return 'Not reported';
  return `₹${number.toLocaleString('en-IN')}`;
};

const formatDate = (value) => {
  if (!value) return 'Not reported';
  const date = new Date(`${value}T00:00:00`);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString('en-IN');
};

const MarketPriceCard = ({ data }) => {
  if (!data) return null;

  const {
    commodity,
    variety,
    state,
    district,
    market,
    min_price,
    max_price,
    modal_price,
    unit = '₹/quintal',
    price_date,
    source,
    is_live,
    is_cached,
    last_updated
  } = data;

  if (
    modal_price === null ||
    modal_price === undefined ||
    modal_price === '' ||
    !Number.isFinite(Number(modal_price))
  ) {
    return null;
  }

  return (
    <div className="market-price-card glass-card">
      {is_cached && (
        <div className="demo-badge-banner bg-amber-100 text-amber-900 border-b border-amber-200 px-3 py-1 text-xs flex items-center gap-1 font-medium">
          <Database size={13} />
          Cached data — last updated: {last_updated || 'Not reported'}
        </div>
      )}

      {is_live && (
        <div className="demo-badge-banner bg-emerald-100 text-emerald-900 border-b border-emerald-200 px-3 py-1 text-xs flex items-center gap-1 font-medium">
          <CheckCircle2 size={13} />
          Reported AGMARKNET data
        </div>
      )}

      <div className="card-top p-4">
        <div>
          <span className="commodity-name font-bold text-lg text-slate-800">
            {commodity || 'Unknown commodity'}
          </span>
          {variety && (
            <span className="variety-tag text-xs ml-2 px-2 py-0.5 bg-slate-100 rounded text-slate-600 font-medium">
              {variety}
            </span>
          )}
        </div>
        <div className="modal-price-container text-right">
          <span className="modal-price-val font-extrabold text-xl text-primary-700">
            {formatPrice(modal_price)}
          </span>
          <span className="unit-text text-xs text-slate-500 block">{unit}</span>
        </div>
      </div>

      <div className="price-range-bar px-4 pb-2">
        <div className="range-labels flex justify-between text-xs font-semibold text-slate-600 mb-1">
          <span>Min: {formatPrice(min_price)}</span>
          <span className="text-primary-700">Modal: {formatPrice(modal_price)}</span>
          <span>Max: {formatPrice(max_price)}</span>
        </div>
        <div className="range-track bg-slate-200 h-2 rounded-full overflow-hidden">
          <div className="range-fill bg-emerald-500 h-full rounded-full" style={{ width: '100%' }} />
        </div>
      </div>

      <div className="card-details-grid p-4 grid grid-cols-2 gap-2 text-xs text-slate-600 border-t border-slate-100">
        <div className="detail-chip flex items-center gap-1">
          <Building2 size={14} className="detail-icon text-slate-400" />
          <span className="truncate">{market || 'Unknown market'}</span>
        </div>
        <div className="detail-chip flex items-center gap-1">
          <MapPin size={14} className="detail-icon text-slate-400" />
          <span className="truncate">{district || 'Unknown district'}, {state || 'Unknown state'}</span>
        </div>
        <div className="detail-chip flex items-center gap-1">
          <Calendar size={14} className="detail-icon text-slate-400" />
          <span>Report date: {formatDate(price_date)}</span>
        </div>
        <div className="detail-chip flex items-center gap-1">
          <Tag size={14} className="detail-icon text-slate-400" />
          <span className="truncate">{source || 'Source not reported'}</span>
        </div>
      </div>
    </div>
  );
};

export default MarketPriceCard;
