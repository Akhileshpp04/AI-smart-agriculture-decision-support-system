import React, { useState } from 'react';
import { Beaker, Calculator } from 'lucide-react';
import './Fertilizer.css';

const Fertilizer = () => {
  const [formData, setFormData] = useState({
    crop: '',
    area: '',
    unit: 'acres'
  });

  const [result, setResult] = useState(null);

  const calculateFertilizer = (e) => {
    e.preventDefault();

    if (!formData.crop || !formData.area) return;

    const areaMultiplier =
      formData.unit === 'acres'
        ? formData.area
        : formData.area * 2.471;

    setResult({
      urea: Math.round(50 * areaMultiplier),
      dap: Math.round(25 * areaMultiplier),
      mop: Math.round(15 * areaMultiplier),
    });
  };

  return (
    <div className="animate-fade-in">

      <header className="page-header">
        <h1 className="page-title font-serif">
          Fertilizer Calculator
        </h1>

        <p className="page-subtitle">
          Calculate the exact NPK fertilizer requirements for your land.
        </p>
      </header>

      <div className="fertilizer-container grid">

        {/* LEFT SIDE - FORM */}
        <div className="glass-card">

          <form
            onSubmit={calculateFertilizer}
            className="fertilizer-form"
          >

            {/* Target Crop */}
            <div className="form-group">

              <label className="section-label">
                Target Crop
              </label>

              <select
                className="select-input"
                value={formData.crop}
                onChange={(e) =>
                  setFormData({
                    ...formData,
                    crop: e.target.value
                  })
                }
                required
              >
                <option value="">
                  Select Crop
                </option>

                <option value="wheat">
                  Wheat
                </option>

                <option value="rice">
                  Rice / Paddy
                </option>

                <option value="cotton">
                  Cotton
                </option>

                <option value="maize">
                  Maize
                </option>
              </select>

            </div>


            {/* Land Area + Unit */}
            <div className="form-group area-group">

              <div className="flex-1">

                <label className="section-label">
                  Land Area
                </label>

                <input
                  type="number"
                  step="0.1"
                  className="form-input"
                  placeholder="e.g. 5"
                  value={formData.area}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      area: e.target.value
                    })
                  }
                  required
                />

              </div>


              <div className="unit-select-wrapper">

                <label className="section-label">
                  Unit
                </label>

                <select
                  className="select-input"
                  value={formData.unit}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      unit: e.target.value
                    })
                  }
                >
                  <option value="acres">
                    Acres
                  </option>

                  <option value="hectares">
                    Hectares
                  </option>
                </select>

              </div>

            </div>


            {/* Calculate Button */}
            <button
              type="submit"
              className="get-recommendation-btn flex items-center justify-center gap-2"
            >
              <Calculator size={20} />

              Calculate Requirements
            </button>

          </form>

        </div>


        {/* RIGHT SIDE - RESULTS */}
        <div
          className="glass-card result-panel"
          style={{ minHeight: 'auto' }}
        >

          {result ? (

            <div className="animate-fade-in text-center w-full">

              <h2 className="mb-6 font-bold text-xl">
                Required Fertilizer Amounts
              </h2>


              <div className="fertilizer-results">

                {/* UREA */}
                <div className="f-box urea">

                  <h3>
                    Urea (N)
                  </h3>

                  <p className="f-amount">
                    {result.urea} kg
                  </p>

                  <p className="f-bags">
                    ~{Math.ceil(result.urea / 50)} bags
                  </p>

                </div>


                {/* DAP */}
                <div className="f-box dap">

                  <h3>
                    DAP (P)
                  </h3>

                  <p className="f-amount">
                    {result.dap} kg
                  </p>

                  <p className="f-bags">
                    ~{Math.ceil(result.dap / 50)} bags
                  </p>

                </div>


                {/* MOP */}
                <div className="f-box mop">

                  <h3>
                    MOP (K)
                  </h3>

                  <p className="f-amount">
                    {result.mop} kg
                  </p>

                  <p className="f-bags">
                    ~{Math.ceil(result.mop / 50)} bags
                  </p>

                </div>

              </div>


              <p className="mt-6 text-sm text-secondary">
                Assumes standard 50kg bag size.
                Please verify with local agronomists.
              </p>

            </div>

          ) : (

            <div className="empty-state">

              <Beaker
                size={64}
                className="empty-icon"
              />

              <h3>
                Awaiting Input
              </h3>

              <p>
                Enter crop and land area to see fertilizer calculations.
              </p>

            </div>

          )}

        </div>

      </div>

    </div>
  );
};

export default Fertilizer;