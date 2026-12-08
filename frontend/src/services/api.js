const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

export function resolveAssetUrl(path) {
  if (!path) return '';
  if (path.startsWith('http://') || path.startsWith('https://')) return path;
  return `${API_BASE}${path}`;
}

export function getToken() {
  return localStorage.getItem('kisanmitra_token') || '';
}

export function setToken(token) {
  if (token) {
    localStorage.setItem('kisanmitra_token', token);
  } else {
    localStorage.removeItem('kisanmitra_token');
  }
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };

  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 204) {
    return null;
  }

  let data = null;
  try {
    data = await res.json();
  } catch {
    data = null;
  }

  if (!res.ok) {
    const errMsg =
      (data && (data.detail || data.message)) ||
      (res.status >= 500 && !data
        ? 'Backend server is not reachable on port 8000. Please start the FastAPI backend (uvicorn app.main:app --port 8000).'
        : `Request failed with status ${res.status}`);
    const err = new Error(typeof errMsg === 'string' ? errMsg : JSON.stringify(errMsg));
    err.status = res.status;
    throw err;
  }

  return data;
}

export const api = {
  // Public
  getDistricts: () => request('/api/districts'),
  getSystemStatus: () => request('/api/system/status'),

  // Auth & Profile
  register: (payload) => request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) => request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  getProfile: () => request('/api/auth/me'),
  updateProfile: (payload) => request('/api/auth/me', { method: 'PUT', body: JSON.stringify(payload) }),

  // Dashboard
  getDashboard: () => request('/api/dashboard/summary'),

  // Crops
  getCrops: () => request('/api/crops'),
  createCrop: (payload) => request('/api/crops', { method: 'POST', body: JSON.stringify(payload) }),
  updateCrop: (id, payload) => request(`/api/crops/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteCrop: (id) => request(`/api/crops/${id}`, { method: 'DELETE' }),

  // Disease Detection (supports any crop image automatically)
  analyzeLeaf: (file, notes = '') => {
    const form = new FormData();
    form.append('crop_type', 'Auto');
    if (notes) form.append('notes', notes);
    form.append('image', file);
    return request('/api/disease/analyze', { method: 'POST', body: form });
  },
  getScanHistory: (crop = 'All', search = '') => {
    const params = new URLSearchParams();
    if (crop && crop !== 'All') params.set('crop', crop);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/disease/history${qs ? `?${qs}` : ''}`);
  },
  updateScanObservation: (scanId, observation) =>
    request(`/api/disease/history/${scanId}`, {
      method: 'PATCH',
      body: JSON.stringify({ farmer_observation: observation }),
    }),
  deleteScan: (scanId) => request(`/api/disease/history/${scanId}`, { method: 'DELETE' }),
  createExpertConsult: (payload) =>
    request('/api/disease/consult', { method: 'POST', body: JSON.stringify(payload) }),
  getExpertConsults: () => request('/api/disease/consult'),

  // Weather
  getWeather: (district) =>
    request(`/api/weather${district ? `?district=${encodeURIComponent(district)}` : ''}`),

  // Mandi
  getMandi: ({ crop = '', district = '', search = '' } = {}) => {
    const params = new URLSearchParams();
    if (crop && crop !== 'All') params.set('crop', crop);
    if (district && district !== 'All') params.set('district', district);
    if (search) params.set('search', search);
    const qs = params.toString();
    return request(`/api/mandi${qs ? `?${qs}` : ''}`);
  },

  // Soil Advisor
  adviseSoil: (payload) => request('/api/soil/advise', { method: 'POST', body: JSON.stringify(payload) }),
  getSoilHistory: () => request('/api/soil/history'),

  // AI Assistant
  askAssistant: (payload) => request('/api/assistant/chat', { method: 'POST', body: JSON.stringify(payload) }),
  getChatHistory: () => request('/api/assistant/history'),
  clearChatHistory: () => request('/api/assistant/history', { method: 'DELETE' }),
};
