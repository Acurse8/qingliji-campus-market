import { defineStore } from 'pinia';
import { api, TOKEN_KEY } from '../api/http.js';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: null,
    ready: false,
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token && state.user),
    isAdmin: (state) => state.user?.role === 'admin',
  },
  actions: {
    setSession({ token, user }) {
      this.token = token;
      this.user = user;
      localStorage.setItem(TOKEN_KEY, token);
    },
    async restore() {
      if (!this.token) {
        this.ready = true;
        return;
      }
      try {
        const data = await api.get('/auth/me');
        this.user = data.user;
      } catch {
        this.logout();
      } finally {
        this.ready = true;
      }
    },
    async login(payload) {
      const data = await api.post('/auth/login', payload);
      this.setSession(data);
      return data.user;
    },
    async register(payload) {
      const data = await api.post('/auth/register', payload);
      this.setSession(data);
      return data.user;
    },
    logout() {
      this.token = '';
      this.user = null;
      localStorage.removeItem(TOKEN_KEY);
    },
    async updateProfile(payload) {
      const data = await api.put('/auth/me', payload);
      this.user = data.user;
      return data.user;
    },
  },
});
