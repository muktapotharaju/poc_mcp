// Logger configuration file
// This file allows you to easily control logging behavior

export const LOGGER_CONFIG = {
  // Set to false to completely disable backend logging
  ENABLE_BACKEND_LOGGING: process.env.NODE_ENV === 'production',
  
  // Minimum log level to send to backend (debug, info, warn, error)
  BACKEND_LOG_LEVEL: 'warn',
  
  // Set to true to enable verbose logging in development
  VERBOSE_LOGGING: process.env.NODE_ENV === 'development',
  
  // Set to true to log all API calls to backend
  LOG_API_CALLS_TO_BACKEND: false,
  
  // Set to true to log user actions to backend
  LOG_USER_ACTIONS_TO_BACKEND: false,
  
  // Set to true to log chat messages to backend
  LOG_CHAT_MESSAGES_TO_BACKEND: false,
  
  // Set to true to log performance metrics to backend
  LOG_PERFORMANCE_TO_BACKEND: false
};

// Helper function to get environment-specific config
export const getLoggerConfig = () => {
  if (process.env.NODE_ENV === 'development') {
    return {
      ...LOGGER_CONFIG,
      ENABLE_BACKEND_LOGGING: false, // Always disable in development
      VERBOSE_LOGGING: true
    };
  }
  
  if (process.env.NODE_ENV === 'production') {
    return {
      ...LOGGER_CONFIG,
      ENABLE_BACKEND_LOGGING: true,
      VERBOSE_LOGGING: false
    };
  }
  
  return LOGGER_CONFIG;
};
