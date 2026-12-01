import React, { useEffect, useState } from 'react';
import {
  CloudRain,
  Sun,
  Cloud,
  Wind,
  Droplets,
  CloudSun,
  Loader,
  Search
} from 'lucide-react';
import './Weather.css';

const Weather = () => {
  const [searchLocation, setSearchLocation] = useState('Bengaluru');
  const [location, setLocation] = useState('Bengaluru, Karnataka, India');

  const [weather, setWeather] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // ---------------------------------------------------------
  // WEATHER CODE
  // ---------------------------------------------------------
  const getWeatherCondition = (code) => {
    if (code === 0) return 'Clear Sky';

    if (code === 1) return 'Mainly Clear';

    if (code === 2) return 'Partly Cloudy';

    if (code === 3) return 'Overcast';

    if ([45, 48].includes(code)) {
      return 'Foggy';
    }

    if ([51, 53, 55].includes(code)) {
      return 'Drizzle';
    }

    if ([56, 57].includes(code)) {
      return 'Freezing Drizzle';
    }

    if ([61, 63, 65].includes(code)) {
      return 'Rain';
    }

    if ([66, 67].includes(code)) {
      return 'Freezing Rain';
    }

    if ([71, 73, 75, 77].includes(code)) {
      return 'Snow';
    }

    if ([80, 81, 82].includes(code)) {
      return 'Rain Showers';
    }

    if ([85, 86].includes(code)) {
      return 'Snow Showers';
    }

    if ([95, 96, 99].includes(code)) {
      return 'Thunderstorm';
    }

    return 'Unknown';
  };

  // ---------------------------------------------------------
  // WEATHER ICON
  // ---------------------------------------------------------
  const getWeatherIcon = (code, size = 32) => {
    if (code === 0 || code === 1) {
      return <Sun size={size} color="#f59e0b" />;
    }

    if (code === 2) {
      return <CloudSun size={size} color="#f59e0b" />;
    }

    if ([3, 45, 48].includes(code)) {
      return <Cloud size={size} color="#64748b" />;
    }

    if (
      [
        51,
        53,
        55,
        56,
        57,
        61,
        63,
        65,
        66,
        67,
        80,
        81,
        82,
        95,
        96,
        99
      ].includes(code)
    ) {
      return <CloudRain size={size} color="#3b82f6" />;
    }

    return <Cloud size={size} color="#64748b" />;
  };

  // ---------------------------------------------------------
  // DAY NAME
  // ---------------------------------------------------------
  const getDayName = (dateString, index) => {
    if (index === 0) return 'Today';

    if (index === 1) return 'Tomorrow';

    const date = new Date(`${dateString}T00:00:00`);

    return date.toLocaleDateString('en-US', {
      weekday: 'long'
    });
  };

  // ---------------------------------------------------------
  // SEARCH LOCATION
  // ---------------------------------------------------------
  const searchCity = async (cityName) => {
    if (!cityName.trim()) {
      setError('Please enter a city or location.');
      return;
    }

    try {
      setLoading(true);
      setError('');

      // -----------------------------------------------------
      // STEP 1: FIND CITY COORDINATES
      // -----------------------------------------------------
      const geocodingUrl =
        `https://geocoding-api.open-meteo.com/v1/search?` +
        `name=${encodeURIComponent(cityName.trim())}` +
        `&count=1` +
        `&language=en` +
        `&format=json`;

      const locationResponse = await fetch(geocodingUrl);

      if (!locationResponse.ok) {
        throw new Error('Unable to search location.');
      }

      const locationData = await locationResponse.json();

      if (
        !locationData.results ||
        locationData.results.length === 0
      ) {
        throw new Error(
          `Location "${cityName}" was not found.`
        );
      }

      const place = locationData.results[0];

      const latitude = place.latitude;
      const longitude = place.longitude;

      const city = place.name || cityName;
      const state = place.admin1 || '';
      const country = place.country || '';

      let locationText = city;

      if (state) {
        locationText += `, ${state}`;
      }

      if (country) {
        locationText += `, ${country}`;
      }

      // -----------------------------------------------------
      // STEP 2: GET WEATHER
      // -----------------------------------------------------
      const weatherUrl =
        `https://api.open-meteo.com/v1/forecast?` +
        `latitude=${latitude}` +
        `&longitude=${longitude}` +
        `&current=` +
        `temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code` +
        `&daily=` +
        `weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max` +
        `&forecast_days=5` +
        `&temperature_unit=celsius` +
        `&wind_speed_unit=kmh` +
        `&precipitation_unit=mm` +
        `&timezone=auto`;

      const weatherResponse = await fetch(weatherUrl);

      if (!weatherResponse.ok) {
        throw new Error(
          'Unable to retrieve weather information.'
        );
      }

      const weatherData = await weatherResponse.json();

      if (!weatherData.current) {
        throw new Error(
          'Weather information is unavailable for this location.'
        );
      }

      setWeather(weatherData);
      setLocation(locationText);

    } catch (err) {
      console.error('Weather error:', err);

      setWeather(null);

      setError(
        err.message ||
        'Unable to load weather information.'
      );
    } finally {
      setLoading(false);
    }
  };

  // ---------------------------------------------------------
  // LOAD DEFAULT CITY
  // ---------------------------------------------------------
  useEffect(() => {
    searchCity('Bengaluru');
  }, []);

  // ---------------------------------------------------------
  // SEARCH BUTTON
  // ---------------------------------------------------------
  const handleSearch = () => {
    searchCity(searchLocation);
  };

  // ---------------------------------------------------------
  // ENTER KEY
  // ---------------------------------------------------------
  const handleKeyDown = (event) => {
    if (event.key === 'Enter') {
      handleSearch();
    }
  };

  // ---------------------------------------------------------
  // LOADING SCREEN
  // ---------------------------------------------------------
  if (loading && !weather) {
    return (
      <div className="animate-fade-in">

        <header className="page-header">

          <h1 className="page-title font-serif">
            Weather & Irrigation Advisor
          </h1>

          <p className="page-subtitle">
            Plan your farming activities based on localized forecasts.
          </p>

        </header>

        <div
          className="glass-card"
          style={{
            padding: '50px',
            textAlign: 'center'
          }}
        >

          <Loader
            size={45}
            className="weather-loader"
          />

          <h3 style={{ marginTop: '20px' }}>
            Getting live weather...
          </h3>

          <p className="text-secondary">
            Please wait while we retrieve the latest weather information.
          </p>

        </div>

      </div>
    );
  }

  // ---------------------------------------------------------
  // CURRENT WEATHER
  // ---------------------------------------------------------
  const current = weather?.current;

  // ---------------------------------------------------------
  // IRRIGATION ADVISORY
  // ---------------------------------------------------------
  let irrigationMessage =
    'Weather information is currently unavailable.';

  if (weather) {

    const rainProbability =
      weather.daily.precipitation_probability_max[0] || 0;

    const rainfall =
      weather.daily.precipitation_sum[0] || 0;

    const humidity =
      current.relative_humidity_2m || 0;

    if (rainProbability >= 70 || rainfall >= 5) {

      irrigationMessage =
        `Rain is likely today (${rainProbability}% chance). ` +
        'Avoid heavy irrigation and monitor soil moisture.';

    } else if (rainProbability >= 40) {

      irrigationMessage =
        `There is a moderate chance of rain today (${rainProbability}%). ` +
        'Consider light irrigation only if the soil is dry.';

    } else if (humidity >= 80) {

      irrigationMessage =
        'Humidity is high and rainfall is limited. ' +
        'Check soil moisture before irrigation.';

    } else {

      irrigationMessage =
        'No significant rainfall is expected today. ' +
        'Irrigation may be required depending on soil moisture and crop needs.';
    }
  }

  return (
    <div className="animate-fade-in">

      {/* =====================================================
          HEADER
      ===================================================== */}

      <header className="page-header">

        <h1 className="page-title font-serif">
          Weather & Irrigation Advisor
        </h1>

        <p className="page-subtitle">
          Plan your farming activities based on localized forecasts.
        </p>

        {/* LOCATION SEARCH */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            gap: '10px',
            marginTop: '25px',
            flexWrap: 'wrap'
          }}
        >

          <input
            type="text"
            value={searchLocation}
            onChange={(e) =>
              setSearchLocation(e.target.value)
            }
            onKeyDown={handleKeyDown}
            placeholder="Enter city or location"
            style={{
              width: '300px',
              padding: '12px 16px',
              border: '1px solid #d1d5db',
              borderRadius: '10px',
              fontSize: '16px',
              outline: 'none',
              boxSizing: 'border-box'
            }}
          />

          <button
            onClick={handleSearch}
            disabled={loading}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              padding: '12px 20px',
              border: 'none',
              borderRadius: '10px',
              background: '#166534',
              color: 'white',
              fontSize: '16px',
              cursor: loading
                ? 'not-allowed'
                : 'pointer',
              opacity: loading ? 0.7 : 1
            }}
          >

            {loading ? (
              <Loader size={18} />
            ) : (
              <Search size={18} />
            )}

            {loading
              ? 'Loading...'
              : 'Get Weather'}

          </button>

        </div>

      </header>

      {/* =====================================================
          ERROR
      ===================================================== */}

      {error && (
        <div
          className="glass-card"
          style={{
            padding: '15px 20px',
            marginBottom: '20px',
            textAlign: 'center',
            color: '#b91c1c'
          }}
        >
          {error}
        </div>
      )}

      {/* =====================================================
          WEATHER
      ===================================================== */}

      {weather && (

        <>
          <div className="weather-grid">

            {/* =================================================
                CURRENT WEATHER
            ================================================= */}

            <div className="current-weather glass-card">

              <div className="current-main">

                {getWeatherIcon(
                  current.weather_code,
                  64
                )}

                <h2 className="text-4xl font-bold">
                  {Math.round(
                    current.temperature_2m
                  )}°C
                </h2>

                <p className="text-xl text-secondary">
                  {getWeatherCondition(
                    current.weather_code
                  )}
                </p>

                <p className="location-text mt-2">
                  📍 {location}
                </p>

              </div>

              <div className="weather-details">

                {/* HUMIDITY */}

                <div className="detail-item">

                  <Droplets
                    size={24}
                    color="#3b82f6"
                  />

                  <div>

                    <p className="detail-label">
                      Humidity
                    </p>

                    <p className="detail-value">
                      {Math.round(
                        current.relative_humidity_2m
                      )}%
                    </p>

                  </div>

                </div>

                {/* WIND */}

                <div className="detail-item">

                  <Wind
                    size={24}
                    color="#94a3b8"
                  />

                  <div>

                    <p className="detail-label">
                      Wind
                    </p>

                    <p className="detail-value">
                      {Math.round(
                        current.wind_speed_10m
                      )} km/h
                    </p>

                  </div>

                </div>

                {/* PRECIPITATION */}

                <div className="detail-item">

                  <CloudRain
                    size={24}
                    color="#3b82f6"
                  />

                  <div>

                    <p className="detail-label">
                      Precipitation
                    </p>

                    <p className="detail-value">
                      {Number(
                        current.precipitation || 0
                      ).toFixed(1)} mm
                    </p>

                  </div>

                </div>

              </div>

            </div>

            {/* =================================================
                5-DAY FORECAST
            ================================================= */}

            <div className="forecast-panel glass-card">

              <h3 className="font-bold text-xl mb-4">
                5-Day Forecast
              </h3>

              <div className="forecast-list">

                {weather.daily.time.map(
                  (date, index) => {

                    const code =
                      weather.daily.weather_code[index];

                    const maxTemp =
                      weather.daily.temperature_2m_max[index];

                    const minTemp =
                      weather.daily.temperature_2m_min[index];

                    const rainProbability =
                      weather.daily
                        .precipitation_probability_max[index];

                    return (

                      <div
                        key={date}
                        className="forecast-row"
                      >

                        <span className="forecast-day">
                          {getDayName(
                            date,
                            index
                          )}
                        </span>

                        <span className="forecast-icon">
                          {getWeatherIcon(
                            code,
                            32
                          )}
                        </span>

                        <span className="forecast-temp">

                          {Math.round(maxTemp)}°C

                          <small
                            style={{
                              display: 'block',
                              fontSize: '12px',
                              color: '#64748b'
                            }}
                          >
                            Low {Math.round(minTemp)}°C
                          </small>

                        </span>

                        <span className="forecast-cond">

                          {getWeatherCondition(code)}

                          {rainProbability > 0 && (

                            <small
                              style={{
                                display: 'block',
                                color: '#3b82f6'
                              }}
                            >
                              Rain {rainProbability}%
                            </small>

                          )}

                        </span>

                      </div>

                    );
                  }
                )}

              </div>

            </div>

          </div>

          {/* =================================================
              IRRIGATION ADVISORY
          ================================================= */}

          <div className="advisory-panel glass-card mt-6">

            <h3 className="font-bold text-xl mb-2 text-primary-800">
              Irrigation Advisory
            </h3>

            <p>
              {irrigationMessage}
            </p>

          </div>

        </>

      )}

    </div>
  );
};

export default Weather;