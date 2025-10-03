import { defineStore } from 'pinia';
import { login as apiLogin, register as apiRegister, getProfile } from '@/api/userApi';
import { ElMessage } from 'element-plus';
import router from '@/router';

// 定义用户状态存储
export const useUserStore = defineStore('user', {
  state: () => ({
    // 用户基本信息
    userInfo: null,
    // JWT认证令牌
    token: localStorage.getItem('token') || null,
    // 加载状态
    isLoading: false
  }),

  getters: {
    // 判断用户是否已登录
    isLoggedIn: (state) => !!state.token,
    
    // 获取用户名（用于显示）
    username: (state) => {
      return state.userInfo?.username || 'Guest';
    }
  },

  actions: {
    // 保存令牌到本地存储
    saveToken(token) {
      this.token = token;
      localStorage.setItem('token', token);
    },

    // 清除令牌和用户信息
    clearAuthData() {
      this.token = null;
      this.userInfo = null;
      localStorage.removeItem('token');
    },

    // 用户登录
    async login(credentials) {
      try {
        this.isLoading = true;
        const response = await apiLogin(credentials);
        
        // 保存令牌
        this.saveToken(response.data.token);
        
        // 获取用户信息
        await this.fetchUserProfile();
        
        ElMessage.success('Login successful');
        return true;
      } catch (error) {
        ElMessage.error('Login failed: ' + (error.message || 'Invalid credentials'));
        this.clearAuthData();
        return false;
      } finally {
        this.isLoading = false;
      }
    },

    // 用户注册
    async register(userData) {
      try {
        this.isLoading = true;
        const response = await apiRegister(userData);
        
        // 注册成功后自动登录
        this.saveToken(response.data.token);
        await this.fetchUserProfile();
        
        ElMessage.success('Registration successful');
        return true;
      } catch (error) {
        ElMessage.error('Registration failed: ' + (error.message || 'Please try again'));
        this.clearAuthData();
        return false;
      } finally {
        this.isLoading = false;
      }
    },

    // 获取用户个人资料
    async fetchUserProfile() {
      if (!this.token) return;
      
      try {
        this.isLoading = true;
        const response = await getProfile();
        this.userInfo = response.data;
        return true;
      } catch (error) {
        console.error('Failed to fetch user profile:', error);
        this.clearAuthData(); // 令牌无效时清除认证信息
        return false;
      } finally {
        this.isLoading = false;
      }
    },

    // 用户登出
    logout() {
      this.clearAuthData();
      ElMessage.success('Logged out successfully');
      router.push('/login');
    }
  }
});
