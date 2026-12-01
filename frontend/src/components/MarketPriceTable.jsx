import React from 'react';
import './MarketPriceTable.css';

const MarketPriceTable = ({ records = [], isDemoData = false }) => {
  return (
    <div className="market-table-container">
      {isDemoData && (
        <div className="demo-notice-bar">
          ⚠️ Displaying Benchmark DEMO DATA. Set MARKET_PRICE_API_KEY in environment variables for live Agmarknet API data.
        </div>
      )}
      <div className="table-responsive">
        <table className="market-price-table">
          <thead>
            <tr>
              <th>Commodity</th>
              <th>Variety</th>
              <th>State</th>
              <th>District</th>
              <th>Market</th>
              <th>Min Price</th>
              <th>Max Price</th>
              <th>Modal Price</th>
              <th>Unit</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            {records.length > 0 ? (
              records.map((item, idx) => (
                <tr key={item.id || idx}>
                  <td className="font-bold text-primary-900">{item.commodity}</td>
                  <td>{item.variety || 'Standard'}</td>
                  <td>{item.state}</td>
                  <td>{item.district}</td>
                  <td>{item.market}</td>
                  <td>₹{item.min_price?.toLocaleString('en-IN')}</td>
                  <td>₹{item.max_price?.toLocaleString('en-IN')}</td>
                  <td className="font-bold modal-cell">₹{item.modal_price?.toLocaleString('en-IN')}</td>
                  <td>{item.unit || '₹/quintal'}</td>
                  <td>{item.price_date}</td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan="10" className="text-center py-6 text-secondary">
                  No market price records found matching current selection.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default MarketPriceTable;
