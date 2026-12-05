/**
 * API Service - Handles all backend communication
 * Base URL is proxied through Vite to avoid CORS issues
 */
import axios from 'axios';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000, // 30 second timeout
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Analyze a URL for phishing/malicious content
 * @param {string} url - The URL to analyze
 * @returns {Promise<Object>} Analysis result
 */
export const analyzeUrl = async (url) => {
  const response = await api.post('/analyze', { url });
  return response.data;
};

/**
 * Get scan history
 * @param {number} skip - Number of records to skip
 * @param {number} limit - Number of records to return
 * @returns {Promise<Array>} Array of scan records
 */
export const getHistory = async (skip = 0, limit = 50) => {
  const response = await api.get('/history', { params: { skip, limit } });
  return response.data;
};

/**
 * Clear all scan history
 * @returns {Promise<void>}
 */
export const clearHistory = async () => {
  await api.delete('/history');
};

/**
 * Get dashboard statistics
 * @returns {Promise<Object>} Statistics object
 */
export const getStatistics = async () => {
  const response = await api.get('/statistics');
  return response.data;
};

/**
 * Get model performance information
 * @returns {Promise<Object>} Model metrics
 */
export const getModelInfo = async () => {
  const response = await api.get('/model-info');
  return response.data;
};

/**
 * Check backend health
 * @returns {Promise<Object>} Health status
 */
export const checkHealth = async () => {
  const response = await api.get('/', { baseURL: '' });
  return response.data;
};

export default api;