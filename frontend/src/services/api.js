import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token expiration
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/api/auth/login', credentials),
  register: (userData) => api.post('/api/auth/register', userData),
  getCurrentUser: () => api.get('/api/auth/me'),
  logout: () => api.post('/api/auth/logout'),
};

// Grammar API
export const grammarAPI = {
  correctText: (text) => api.post('/api/grammar/correct', { text }),
  getHistory: (limit = 10) => api.get(`/api/grammar/history?limit=${limit}`),
  getStats: () => api.get('/api/grammar/stats'),
};

// Quiz API
export const quizAPI = {
  generateQuiz: (quizData) => api.post('/api/quiz/generate', quizData),
  getAvailableQuizzes: (difficulty, category, limit = 20) =>
    api.get(`/api/quiz/available?difficulty=${difficulty}&category=${category}&limit=${limit}`),
  getQuiz: (quizId) => api.get(`/api/quiz/${quizId}`),
  startQuizAttempt: (quizId) => api.post(`/api/quiz/${quizId}/attempt`),
  submitQuiz: (quizId, answers, attemptId, timeTaken) =>
    api.post(`/api/quiz/${quizId}/submit`, { answers, attemptId, timeTaken }),
  getUserHistory: (limit = 10) => api.get(`/api/quiz/user/history?limit=${limit}`),
};

// User API
export const userAPI = {
  getProfile: () => api.get('/api/user/profile'),
  updateProfile: (userData) => api.put('/api/user/profile', userData),
  getStats: () => api.get('/api/user/stats'),
  getLeaderboard: (limit = 10) => api.get(`/api/user/leaderboard?limit=${limit}`),
  getAchievements: () => api.get('/api/user/achievements'),
};

export default api;