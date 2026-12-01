/**
 * Universal API Fetch Client for Smart Agriculture System
 * Handles backend connection with automatic fallback to http://127.0.0.1:5000 
 * if Vite proxy or relative path fails.
 */

const BASE_URLS = [
  '',                        // Relative path via Vite Proxy (/api/...)
  'http://127.0.0.1:5000',    // Direct IPv4 Flask Backend
  'http://localhost:5000'     // Direct Localhost Flask Backend
];

export async function apiFetch(endpoint, options = {}) {
  let lastError = null;

  for (const baseUrl of BASE_URLS) {
    const fullUrl = `${baseUrl}${endpoint.startsWith('/') ? endpoint : '/' + endpoint}`;
    try {
      const response = await fetch(fullUrl, options);
      return response;
    } catch (err) {
      console.warn(`[API Fetch Warning] Attempt to ${fullUrl} failed:`, err.message);
      lastError = err;
    }
  }

  throw lastError || new Error("Failed to connect to AI backend service.");
}

export async function checkBackendHealth() {
  try {
    const response = await apiFetch('/api/health');
    if (response && response.ok) {
      const data = await response.json();
      return { connected: true, data };
    }
    return { connected: false, error: 'Health endpoint returned non-200' };
  } catch (err) {
    return { connected: false, error: err.message };
  }
}
