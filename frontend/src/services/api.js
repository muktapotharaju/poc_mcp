import axios from 'axios';
import logger from '../utils/logger';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add any auth tokens here if needed
    logger.debug(`API Request: ${config.method?.toUpperCase()} ${config.url}`, {
      data: config.data,
      params: config.params
    });
    return config;
  },
  (error) => {
    logger.error('API Request Error', error);
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    logger.debug(`API Response: ${response.config.method?.toUpperCase()} ${response.config.url}`, {
      status: response.status,
      statusText: response.statusText
    });
    return response.data;
  },
  (error) => {
    logger.error('API Error', error, {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      statusText: error.response?.statusText
    });
    
    if (error.response) {
      // Server responded with error status
      throw new Error(error.response.data.detail || error.response.data.message || 'Server error');
    } else if (error.request) {
      // Request was made but no response received
      throw new Error('No response from server. Please check your connection.');
    } else {
      // Something else happened
      throw new Error('An error occurred while making the request.');
    }
  }
);

export const sendMessage = async (message, conversationId) => {
  const startTime = performance.now();
  try {
    logger.info(`Sending message to conversation ${conversationId}`);
    const response = await api.post('/api/chat/send', {
      message,
      conversation_id: conversationId,
    });
    
    const duration = performance.now() - startTime;
    logger.logApiCall('/api/chat/send', 'POST', 200, duration, {
      conversationId,
      messageLength: message.length
    });
    
    return response;
  } catch (error) {
    const duration = performance.now() - startTime;
    logger.logApiCall('/api/chat/send', 'POST', error.response?.status || 0, duration, {
      conversationId,
      error: error.message
    });
    throw error;
  }
};

export const getConversation = async (conversationId) => {
  try {
    const response = await api.get(`/api/chat/conversations/${conversationId}`);
    return response;
  } catch (error) {
    console.error('Error getting conversation:', error);
    throw error;
  }
};

export const listConversations = async () => {
  try {
    const response = await api.get('/api/chat/conversations');
    return response;
  } catch (error) {
    console.error('Error listing conversations:', error);
    throw error;
  }
};

export const deleteConversation = async (conversationId) => {
  try {
    const response = await api.delete(`/api/chat/conversations/${conversationId}`);
    return response;
  } catch (error) {
    console.error('Error deleting conversation:', error);
    throw error;
  }
};

export const getAgents = async () => {
  try {
    const response = await api.get('/api/chat/agents');
    return response;
  } catch (error) {
    console.error('Error getting agents:', error);
    throw error;
  }
};

export const getApiInfo = async () => {
  try {
    const response = await api.get('/api/info');
    return response;
  } catch (error) {
    console.error('Error getting API info:', error);
    throw error;
  }
};

export const healthCheck = async () => {
  try {
    const response = await api.get('/health');
    return response;
  } catch (error) {
    console.error('Health check failed:', error);
    throw error;
  }
};

export default api;


