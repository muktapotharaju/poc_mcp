# Frontend Logging System

## Overview

The frontend logging system has been configured to prevent excessive backend logging that was causing performance issues. By default, only warning and error logs are sent to the backend.

## Configuration

### Environment-based Configuration

The logger automatically configures itself based on the environment:

- **Development**: Backend logging is disabled by default
- **Production**: Backend logging is enabled with warn+ level

### Manual Configuration

You can control logging behavior using the configuration file `src/utils/loggerConfig.js`:

```javascript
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
```

## Usage

### Basic Logging

```javascript
import logger from '../utils/logger';

// These logs will NOT be sent to backend by default
logger.debug('Debug message');
logger.info('Info message');

// These logs WILL be sent to backend
logger.warn('Warning message');
logger.error('Error message');
```

### Manual Backend Logging

```javascript
// Send a specific log to backend regardless of level
logger.sendImportantLogToBackend('info', 'Important info message');

// Control backend logging
logger.setBackendLogging(true, 'info'); // Enable and set level to info
logger.disableBackendLogging(); // Completely disable
logger.enableBackendLogging('warn'); // Enable with warn level
```

### Configuration Control

```javascript
// Get current configuration
const config = logger.getLoggingConfig();
console.log(config);

// Reload configuration from file
logger.reloadConfig();
```

## What Was Fixed

### Problem
The logger was sending **every single log message** to the backend, including:
- Debug logs
- Info logs  
- User actions
- API calls
- Chat messages
- Performance metrics

This resulted in:
- 24,901+ log requests to `/api/logs` endpoint
- Excessive backend logging
- Performance degradation
- Log spam

### Solution
1. **Selective Backend Logging**: Only warning and error logs are sent to backend
2. **Development Mode**: Backend logging is completely disabled in development
3. **Configurable**: Easy to control via configuration file
4. **Manual Override**: Can manually send important logs when needed

## Best Practices

1. **Use appropriate log levels**:
   - `debug`: Development-only information
   - `info`: General information (not sent to backend)
   - `warn`: Important warnings (sent to backend)
   - `error`: Errors (always sent to backend)

2. **For important logs that need backend tracking**:
   ```javascript
   logger.sendImportantLogToBackend('info', 'User completed important action');
   ```

3. **Monitor log volume**:
   - Check browser console for local logs
   - Check backend logs for important events only
   - Use configuration to adjust as needed

## Troubleshooting

### If you need more verbose backend logging:
```javascript
logger.setBackendLogging(true, 'info');
```

### If you want to completely disable backend logging:
```javascript
logger.disableBackendLogging();
```

### If you want to see current configuration:
```javascript
console.log(logger.getLoggingConfig());
```

## Performance Impact

- **Before**: Every log → Backend API call → Backend logging
- **After**: Only important logs → Backend API call → Backend logging

This should significantly reduce the number of API calls and improve overall performance.
