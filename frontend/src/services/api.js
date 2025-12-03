import axios from 'axios';

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;
const API_BASE = `${BACKEND_URL}`;

// Create axios instance
const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If token expired, try to refresh
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post(`${API_BASE}/auth/refresh`, {
          refresh_token: refreshToken,
        });

        const { access_token } = response.data;
        localStorage.setItem('access_token', access_token);

        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        // Refresh failed, logout user
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email, password) => apiClient.post('/auth/login', { email, password }),
  register: (userData) => apiClient.post('/auth/register', userData),
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
  },
  getCurrentUser: () => apiClient.get('/auth/me'),
  updateProfile: (userData) => apiClient.put('/auth/me', userData),
};

// Restaurants API
export const restaurantsAPI = {
  getAll: (params) => apiClient.get('/restaurants', { params }),
  getById: (id) => apiClient.get(`/restaurants/${id}`),
  create: (data) => apiClient.post('/restaurants', data),
  update: (id, data) => apiClient.put(`/restaurants/${id}`, data),
  delete: (id) => apiClient.delete(`/restaurants/${id}`),
  toggleOpen: (id) => apiClient.patch(`/restaurants/${id}/toggle-open`),
};

// Plats API
export const platsAPI = {
  getAll: (params) => apiClient.get('/plats', { params }),
  getById: (id) => apiClient.get(`/plats/${id}`),
  create: (data) => apiClient.post('/plats', data),
  update: (id, data) => apiClient.put(`/plats/${id}`, data),
  delete: (id) => apiClient.delete(`/plats/${id}`),
  toggleAvailable: (id) => apiClient.patch(`/plats/${id}/toggle-available`),
};

// Commandes API
export const commandesAPI = {
  getAll: (params) => apiClient.get('/commandes', { params }),
  getById: (id) => apiClient.get(`/commandes/${id}`),
  create: (data) => apiClient.post('/commandes', data),
  updateStatus: (id, status) => apiClient.patch(`/commandes/${id}/status`, null, { params: { new_status: status } }),
  cancel: (id) => apiClient.delete(`/commandes/${id}`),
};

// Livraisons API
export const livraisonsAPI = {
  getAll: (params) => apiClient.get('/livraisons', { params }),
  getAvailable: () => apiClient.get('/livraisons/available'),
  getById: (id) => apiClient.get(`/livraisons/${id}`),
  accept: (id, livreurId) => apiClient.post(`/livraisons/${id}/accept`, null, { params: { livreur_id: livreurId } }),
  updateStatus: (id, status) => apiClient.patch(`/livraisons/${id}/status`, null, { params: { new_status: status } }),
  updateLocation: (id, location) => apiClient.patch(`/livraisons/${id}/location`, location),
};

// Analytics API
export const analyticsAPI = {
  getRestaurantAnalytics: (restaurantId, days = 30) => apiClient.get(`/analytics/restaurant/${restaurantId}`, { params: { days } }),
  getLivreurAnalytics: (livreurId, days = 30) => apiClient.get(`/analytics/livreur/${livreurId}`, { params: { days } }),
};

// Categories API
export const categoriesAPI = {
  getAll: (restaurantId) => apiClient.get('/categories', { params: { restaurant_id: restaurantId } }),
  create: (data) => apiClient.post('/categories', data),
  delete: (id) => apiClient.delete(`/categories/${id}`),
};

export default apiClient;
