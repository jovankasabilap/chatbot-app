import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 || error.response?.status === 422) {
      const pathname = window.location.pathname;
      const isLoginPath = pathname.includes('login') || error.config.url.includes('/auth/login');
      const isPublicPage = ['/', '/articles', '/layanan', '/keunggulan', '/fitur', '/kontak'].some(path => pathname === path || pathname.startsWith(path + '/'));
      
      if (!isLoginPath && !isPublicPage) {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default api;
