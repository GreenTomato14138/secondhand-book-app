import axios from 'axios';
import { useUserStore } from '@/store/userStore';

// 创建axios实例，配置基础URL
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000',
  headers: {
    'Content-Type': 'application/json'
  }
});

// 请求拦截器：添加认证令牌
api.interceptors.request.use(
  (config) => {
    const userStore = useUserStore();
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 响应拦截器：处理常见错误
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // 处理401未授权错误（令牌无效或过期）
    if (error.response && error.response.status === 401) {
      const userStore = useUserStore();
      userStore.clearAuthData();
      window.location.href = '/login';
      return Promise.reject(new Error('Your session has expired. Please log in again.'));
    }
    
    // 提取错误信息
    const errorMessage = 
      (error.response && error.response.data && error.response.data.message) ||
      error.message ||
      'An unexpected error occurred';
    
    return Promise.reject(new Error(errorMessage));
  }
);

/**
 * 获取书籍列表（支持筛选条件）
 * @param {Object} filters - 筛选条件（subject, priceRange, sortBy等）
 * @returns {Promise} - 包含书籍列表的响应
 */
export const getBooks = async (filters = {}) => {
  // 构建查询参数
  const params = new URLSearchParams();
  
  if (filters.subject) params.append('subject', filters.subject);
  if (filters.priceMin) params.append('price_min', filters.priceMin);
  if (filters.priceMax) params.append('price_max', filters.priceMax);
  if (filters.sortBy) params.append('sort', filters.sortBy);
  
  const response = await api.get(`/api/books?${params.toString()}`);
  return response.data;
};

/**
 * 获取单本书籍的详细信息
 * @param {string} bookId - 书籍ID
 * @returns {Promise} - 包含书籍详情的响应
 */
export const getBookById = async (bookId) => {
  if (!bookId) {
    return Promise.reject(new Error('Book ID is required'));
  }
  
  const response = await api.get(`/api/books/${bookId}`);
  return response.data;
};

/**
 * 发布新书籍
 * @param {Object} bookData - 书籍信息（标题、作者、价格等）
 * @returns {Promise} - 包含新发布书籍信息的响应
 */
export const createBook = async (bookData) => {
  const response = await api.post('/api/books', bookData);
  return response.data;
};

/**
 * 删除书籍（仅书籍发布者可操作）
 * @param {string} bookId - 书籍ID
 * @returns {Promise} - 包含删除结果的响应
 */
export const deleteBook = async (bookId) => {
  if (!bookId) {
    return Promise.reject(new Error('Book ID is required'));
  }
  
  const response = await api.delete(`/api/books/${bookId}`);
  return response.data;
};

/**
 * 更新书籍状态（如标记为已售出）
 * @param {string} bookId - 书籍ID
 * @param {Object} statusData - 状态数据（如{ status: 'sold' }）
 * @returns {Promise} - 包含更新结果的响应
 */
export const updateBookStatus = async (bookId, statusData) => {
  if (!bookId || !statusData || !statusData.status) {
    return Promise.reject(new Error('Book ID and status are required'));
  }
  
  const response = await api.patch(`/api/books/${bookId}/status`, statusData);
  return response.data;
};

export default {
  getBooks,
  getBookById,
  createBook,
  deleteBook,
  updateBookStatus
};
