// Frontend logging utility
// 
// IMPORTANT: This logger is configured to prevent excessive backend logging:
// - Debug and Info logs are NOT sent to backend by default
// - Only Warn and Error logs are sent to backend
// - Backend logging is disabled in development mode
// - Use sendImportantLogToBackend() to manually send specific logs to backend
// - Use setBackendLogging() to control backend logging behavior
//
import { getLoggerConfig } from './loggerConfig';

class FrontendLogger {
  constructor() {
    this.logLevel = process.env.NODE_ENV === 'production' ? 'warn' : 'debug';
    this.logLevels = {
      debug: 0,
      info: 1,
      warn: 2,
      error: 3
    };
    
    // Load configuration
    const config = getLoggerConfig();
    this.sendToBackendLevel = config.BACKEND_LOG_LEVEL;
    this.enableBackendLogging = config.ENABLE_BACKEND_LOGGING;
    
    // Log the configuration on startup
    console.log('Logger initialized with config:', config);
  }

  shouldLog(level) {
    return this.logLevels[level] >= this.logLevels[this.logLevel];
  }

  shouldSendToBackend(level) {
    return this.enableBackendLogging && this.logLevels[level] >= this.logLevels[this.sendToBackendLevel];
  }

  formatMessage(level, message, data = null) {
    const timestamp = new Date().toISOString();
    const logEntry = {
      timestamp,
      level,
      message,
      data,
      userAgent: navigator.userAgent,
      url: window.location.href,
      sessionId: this.getSessionId()
    };
    return logEntry;
  }

  getSessionId() {
    if (!this.sessionId) {
      this.sessionId = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
    return this.sessionId;
  }

  async sendToBackend(logEntry) {
    // Only send important logs to backend to prevent excessive logging
    if (!this.shouldSendToBackend(logEntry.level)) {
      return;
    }
    
    try {
      await fetch('/api/logs', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(logEntry)
      });
    } catch (error) {
      // Silently fail if backend logging fails
      console.warn('Failed to send log to backend:', error);
    }
  }

  debug(message, data = null) {
    if (this.shouldLog('debug')) {
      const logEntry = this.formatMessage('debug', message, data);
      console.debug(`[DEBUG] ${message}`, data);
      // Don't send debug logs to backend
    }
  }

  info(message, data = null) {
    if (this.shouldLog('info')) {
      const logEntry = this.formatMessage('info', message, data);
      console.info(`[INFO] ${message}`, data);
      // Don't send info logs to backend by default
    }
  }

  warn(message, data = null) {
    if (this.shouldLog('warn')) {
      const logEntry = this.formatMessage('warn', message, data);
      console.warn(`[WARN] ${message}`, data);
      this.sendToBackend(logEntry);
    }
  }

  error(message, error = null) {
    if (this.shouldLog('error')) {
      const logEntry = this.formatMessage('error', message, {
        error: error ? {
          message: error.message,
          stack: error.stack,
          name: error.name
        } : null
      });
      console.error(`[ERROR] ${message}`, error);
      this.sendToBackend(logEntry);
    }
  }

  // Specific logging methods for different components
  logUserAction(action, details = {}) {
    this.info(`User Action: ${action}`, details);
  }

  logChatMessage(conversationId, message, role, metadata = {}) {
    this.info(`Chat Message - Conversation: ${conversationId} - Role: ${role}`, {
      message: message.substring(0, 100) + (message.length > 100 ? '...' : ''),
      role,
      conversationId,
      ...metadata
    });
  }

  logApiCall(endpoint, method, status, duration, details = {}) {
    this.info(`API Call: ${method} ${endpoint}`, {
      status,
      duration: `${duration}ms`,
      ...details
    });
  }

  logError(context, error, additionalData = {}) {
    this.error(`Error in ${context}`, error);
    if (Object.keys(additionalData).length > 0) {
      this.info(`Additional error data for ${context}`, additionalData);
    }
  }

  logPerformance(operation, duration, details = {}) {
    this.info(`Performance: ${operation}`, {
      duration: `${duration}ms`,
      ...details
    });
  }

  // Method to enable/disable backend logging
  setBackendLogging(enabled, level = 'warn') {
    this.enableBackendLogging = enabled;
    this.sendToBackendLevel = level;
  }

  // Method to completely disable backend logging
  disableBackendLogging() {
    this.enableBackendLogging = false;
  }

  // Method to enable backend logging with specific level
  enableBackendLogging(level = 'warn') {
    this.enableBackendLogging = true;
    this.sendToBackendLevel = level;
  }

  // Method to manually send important logs to backend
  sendImportantLogToBackend(level, message, data = null) {
    if (this.shouldLog(level)) {
      const logEntry = this.formatMessage(level, message, data);
      this.sendToBackend(logEntry);
    }
  }

  // Method to get current logging configuration
  getLoggingConfig() {
    return {
      logLevel: this.logLevel,
      enableBackendLogging: this.enableBackendLogging,
      sendToBackendLevel: this.sendToBackendLevel,
      environment: process.env.NODE_ENV
    };
  }

  // Method to reload configuration
  reloadConfig() {
    const config = getLoggerConfig();
    this.sendToBackendLevel = config.BACKEND_LOG_LEVEL;
    this.enableBackendLogging = config.ENABLE_BACKEND_LOGGING;
    console.log('Logger config reloaded:', config);
  }
}

// Create singleton instance
const logger = new FrontendLogger();

// Export for use in components
export default logger;

// Also export individual methods for convenience
export const {
  debug,
  info,
  warn,
  error,
  logUserAction,
  logChatMessage,
  logApiCall,
  logError,
  logPerformance,
  sendImportantLogToBackend,
  setBackendLogging,
  disableBackendLogging,
  enableBackendLogging,
  getLoggingConfig,
  reloadConfig
} = logger;


