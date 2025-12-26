// ...existing code...
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export interface User {
  id: number;
  nome: string;
  email: string;
  tipo: 'aluno' | 'instrutor' | 'professor' | 'mestrando' | 'mestre';
  created_at: string;
  foto_perfil?: string;
}

export interface LoginData {
  username: string;
  password: string;
}

export interface RegisterData {
  nome: string;
  email: string;
  senha: string;
  tipo: 'aluno' | 'instrutor' | 'professor' | 'mestrando' | 'mestre';
  graduacao?: string;
}

export const authService = {
  async login(data: LoginData) {
    const formData = new FormData();
    formData.append('username', data.username);
    formData.append('password', data.password);
    const response = await api.post('/auth/login', formData);
    return response.data;
  },

  async register(data: RegisterData) {
    const response = await api.post('/auth/register', data);
    return response.data;
  },

  async getMe() {
    const response = await api.get<User>('/auth/me');
    return response.data;
  },
};

export const eventService = {
  async getAll(params?: any) {
    const response = await api.get('/events/', { params });
    return response.data;
  },

  async create(data: any) {
    const response = await api.post('/events/', data);
    return response.data;
  },

  async update(id: number, data: any) {
    const response = await api.put(`/events/${id}`, data);
    return response.data;
  },

  async delete(id: number) {
    await api.delete(`/events/${id}`);
  },
};

export const reportService = {
  async getDashboard() {
    const response = await api.get('/reports/dashboard');
    return response.data;
  },

  async getMyStatistics() {
    const response = await api.get('/reports/my-statistics');
    return response.data;
  },

  async getMyDashboard() {
    const response = await api.get('/reports/my-dashboard');
    return response.data;
  },

  async getMyInstructorDashboard() {
    const response = await api.get('/reports/my-instructor-dashboard');
    return response.data;
  },
};

export const uploadService = {
  async uploadProfilePhoto(file: File) {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/upload/profile-photo', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  },

  async deleteProfilePhoto() {
    await api.delete('/upload/profile-photo');
  },
};

export default api;

export { api };
