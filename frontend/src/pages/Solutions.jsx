import React, { useEffect, useState } from 'react';
import {
  Search,
  ShieldCheck,
  Beaker,
  Leaf,
  Info,
  Droplets
} from 'lucide-react';

import './Solutions.css';

const Solutions = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [solutionsData, setSolutionsData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // ============================================================
  // FETCH DISEASE SOLUTIONS FROM BACKEND
  // ============================================================

  useEffect(() => {
    const fetchSolutions = async () => {
      try {
        setLoading(true);
        setError('');

        const response = await fetch(
          'http://127.0.0.1:5000/api/disease-solutions'
        );

        if (!response.ok) {
          throw new Error(
            `Failed to load disease solutions (${response.status})`
          );
        }

        const data = await response.json();

        if (!data.success) {
          throw new Error(
            data.message || 'Failed to load disease solutions.'
          );
        }

        setSolutionsData(data.solutions || []);
      } catch (err) {
        console.error('Disease solutions error:', err);

        setError(
          err.message ||
            'Unable to load disease solutions from the backend.'
        );
      } finally {
        setLoading(false);
      }
    };

    fetchSolutions();
  }, []);

  // ============================================================
  // SEARCH
  // ============================================================

  const hasSearched = searchTerm.trim().length > 0;

  const filteredSolutions = hasSearched
    ? solutionsData.filter((solution) => {
        const search = searchTerm.trim().toLowerCase();

        const disease = String(solution.disease || '').toLowerCase();
        const crop = String(solution.crop || '').toLowerCase();
        const description = String(
          solution.description || ''
        ).toLowerCase();

        return (
          disease.includes(search) ||
          crop.includes(search) ||
          description.includes(search)
        );
      })
    : [];

  // ============================================================
  // HELPER
  // ============================================================

  const toArray = (value) => {
    if (Array.isArray(value)) {
      return value;
    }

    if (value === null || value === undefined) {
      return [];
    }

    return [String(value)];
  };

  // ============================================================
  // LOADING
  // ============================================================

  if (loading) {
    return (
      <div className="solutions-page animate-fade-in">
        <header className="page-header">
          <h1 className="page-title font-serif">
            Disease Solutions & Treatment Catalog
          </h1>

          <p className="page-subtitle">
            Loading disease solutions...
          </p>
        </header>

        <div className="search-prompt">
          <Search
            size={42}
            className="empty-icon"
          />

          <h3>Loading solutions</h3>

          <p>
            Fetching disease treatment information from
            the backend.
          </p>
        </div>
      </div>
    );
  }

  // ============================================================
  // ERROR
  // ============================================================

  if (error) {
    return (
      <div className="solutions-page animate-fade-in">
        <header className="page-header">
          <h1 className="page-title font-serif">
            Disease Solutions & Treatment Catalog
          </h1>

          <p className="page-subtitle">
            Comprehensive agricultural disease descriptions,
            symptoms, organic remedies, and chemical control
            guidance.
          </p>
        </header>

        <div className="no-results">
          <Search
            size={48}
            className="empty-icon"
          />

          <h3>Unable to load disease solutions</h3>

          <p>{error}</p>

          <p>
            Make sure the Flask backend is running on
            port 5000.
          </p>
        </div>
      </div>
    );
  }

  // ============================================================
  // PAGE
  // ============================================================

  return (
    <div className="solutions-page animate-fade-in">

      {/* PAGE HEADER */}

      <header className="page-header">
        <h1 className="page-title font-serif">
          Disease Solutions & Treatment Catalog
        </h1>

        <p className="page-subtitle">
          Comprehensive agricultural disease descriptions,
          symptoms, organic remedies, and chemical control
          guidance.
        </p>
      </header>

      {/* SEARCH SECTION */}

      <div className="search-section">
        <div className="search-bar">

          <Search
            className="search-icon"
            size={20}
          />

          <input
            type="text"
            placeholder="Search by crop or disease name (e.g. Tomato, Rice Blast, Potato)..."
            value={searchTerm}
            onChange={(e) =>
              setSearchTerm(e.target.value)
            }
            className="search-input"
          />

        </div>
      </div>

      {/* RESULT COUNT */}

      {hasSearched && (
        <div className="results-count">
          Found{' '}
          <strong>
            {filteredSolutions.length}
          </strong>{' '}
          disease solution
          {filteredSolutions.length !== 1 ? 's' : ''}
        </div>
      )}

      {/* RESULTS */}

      <div className="solutions-list">

        {/* BEFORE SEARCH */}

        {!hasSearched && (
          <div className="search-prompt">

            <Search
              size={42}
              className="empty-icon"
            />

            <h3>
              Search for a disease or crop
            </h3>

            <p>
              Enter a crop name or disease name
              above to view treatment and
              prevention solutions.
            </p>

            <p>
              <strong>
                {solutionsData.length}
              </strong>{' '}
              disease solutions are currently
              available.
            </p>

          </div>
        )}

        {/* SEARCH RESULTS */}

        {hasSearched &&
          filteredSolutions.length > 0 && (

            filteredSolutions.map((solution, index) => {

              const symptoms = toArray(
                solution.symptoms
              );

              const organic = toArray(
                solution.organic
              );

              const chemical = toArray(
                solution.chemical
              );

              const preventive =
                solution.preventive ||
                solution.prevention ||
                '';

              return (
                <div
                  key={
                    solution.id ||
                    `${solution.crop}-${solution.disease}-${index}`
                  }
                  className="glass-card solution-card animate-fade-in"
                >

                  {/* SOLUTION HEADER */}

                  <div className="solution-header">

                    <div className="title-group">

                      <h2>
                        {solution.disease ||
                          'Unknown Disease'}
                      </h2>

                      {solution.crop && (
                        <span className="crop-tag">
                          {solution.crop}
                        </span>
                      )}

                    </div>

                    {preventive && (
                      <div className="preventive-badge">

                        <ShieldCheck size={16} />

                        Prevention:{' '}
                        {preventive}

                      </div>
                    )}

                  </div>

                  {/* DISEASE DESCRIPTION */}

                  {solution.description && (
                    <div className="solution-desc-box">

                      <p>

                        <Info
                          size={16}
                          className="inline-icon"
                        />

                        <strong>
                          Description:
                        </strong>{' '}

                        {solution.description}

                      </p>

                    </div>
                  )}

                  {/* SYMPTOMS */}

                  {symptoms.length > 0 && (
                    <div className="solution-symptoms-box">

                      <strong>
                        Symptoms:
                      </strong>

                      <ul>

                        {symptoms.map(
                          (symptom, symptomIndex) => (
                            <li
                              key={symptomIndex}
                            >
                              • {symptom}
                            </li>
                          )
                        )}

                      </ul>

                    </div>
                  )}

                  {/* TREATMENT GRID */}

                  <div className="treatment-grid">

                    {/* ORGANIC */}

                    {organic.length > 0 && (
                      <div className="treatment-column organic">

                        <div className="column-header">

                          <Leaf
                            size={22}
                            className="organic-icon"
                          />

                          <h3>
                            Organic & Cultural Remedies
                          </h3>

                        </div>

                        <ul>

                          {organic.map(
                            (item, itemIndex) => (
                              <li
                                key={itemIndex}
                              >
                                {item}
                              </li>
                            )
                          )}

                        </ul>

                      </div>
                    )}

                    {/* CHEMICAL */}

                    {chemical.length > 0 && (
                      <div className="treatment-column chemical">

                        <div className="column-header">

                          <Beaker
                            size={22}
                            className="chemical-icon"
                          />

                          <h3>
                            Chemical Treatments
                          </h3>

                        </div>

                        <ul>

                          {chemical.map(
                            (item, itemIndex) => (
                              <li
                                key={itemIndex}
                              >
                                {item}
                              </li>
                            )
                          )}

                        </ul>

                        <div className="warning-note">

                          <strong>
                            Note:
                          </strong>{' '}

                          Adhere to pesticide
                          labels and wear
                          protective gear.

                        </div>

                      </div>
                    )}

                  </div>

                  {/* EXTRA GUIDANCE */}

                  <div className="extra-guidance-row">

                    {solution.irrigation && (
                      <div className="eg-chip">

                        <Droplets
                          size={14}
                          color="#0284c7"
                        />

                        <span>

                          <strong>
                            Irrigation:
                          </strong>{' '}

                          {solution.irrigation}

                        </span>

                      </div>
                    )}

                    {solution.fertilizer && (
                      <div className="eg-chip">

                        <Leaf
                          size={14}
                          color="#d97706"
                        />

                        <span>

                          <strong>
                            Fertilizer:
                          </strong>{' '}

                          {solution.fertilizer}

                        </span>

                      </div>
                    )}

                    {solution.recommended_action && (
                      <div className="eg-chip">

                        <ShieldCheck
                          size={14}
                        />

                        <span>

                          <strong>
                            Recommended Action:
                          </strong>{' '}

                          {solution.recommended_action}

                        </span>

                      </div>
                    )}

                  </div>

                </div>
              );
            })
          )}

        {/* NO RESULTS */}

        {hasSearched &&
          filteredSolutions.length === 0 && (

            <div className="no-results">

              <Search
                size={48}
                className="empty-icon"
              />

              <h3>
                No solutions found
              </h3>

              <p>
                Try searching for a crop or
                disease name.
              </p>

            </div>
          )}

      </div>
    </div>
  );
};

export default Solutions;