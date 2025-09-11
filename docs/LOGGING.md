# ChatBot Logging System

This document describes the comprehensive logging system implemented in the ChatBot application.

## Overview

The ChatBot application includes a robust logging system that captures:
- API requests and responses
- Chat messages and conversations
- User actions and interactions
- Performance metrics
- Error tracking
- WebSocket connections
- Frontend events

## Log Files

The logging system creates the following log files in the `logs/` directory:

### 1. `chatbot.log`
- **Purpose**: Main application log file
- **Level**: DEBUG and above
- **Content**: All application logs including info, warnings, and debug messages
- **Rotation**: 10MB max size, keeps 5 backup files

### 2. `errors.log`
- **Purpose**: Error-specific log file
- **Level**: ERROR only
- **Content**: All error messages with full stack traces
- **Rotation**: 5MB max size, keeps 3 backup files

### 3. `api.log`
- **Purpose**: API request/response logging
- **Level**: INFO and above
- **Content**: All HTTP requests, response times, status codes
- **Rotation**: 10MB max size, keeps 5 backup files

## Log Format

All log entries follow this format:
```
YYYY-MM-DD HH:MM:SS - logger_name - LEVEL - message
```

Example:
```
2024-01-01 12:34:56 - api.chat - INFO - Processing chat message - User: test_user
```

## Backend Logging

### Loggers

The backend uses several specialized loggers:

- **`api`**: API request/response logging
- **`api.chat`**: Chat-specific API operations
- **`agents`**: Agent processing and routing
- **`websocket`**: WebSocket connections and messages
- **`database`**: Database operations
- **`frontend`**: Frontend-generated logs

### Logged Events

#### API Requests
- HTTP method, path, status code
- Response time
- User agent and IP address
- Request/response data (sanitized)

#### Chat Messages
- User and assistant messages
- Conversation IDs
- Agent types used
- Confidence scores
- Message content (truncated for privacy)

#### Performance Metrics
- Agent processing time
- Message processing time
- API response times
- Database query times

#### Errors
- Full stack traces
- Error context
- Request details
- User information

## Frontend Logging

### Log Levels
- **DEBUG**: Detailed debugging information
- **INFO**: General information
- **WARN**: Warning messages
- **ERROR**: Error messages

### Logged Events

#### User Actions
- Button clicks
- Form submissions
- Navigation events
- Conversation management

#### Chat Interactions
- Message sending
- Message receiving
- Conversation creation/deletion
- Message clearing

#### API Calls
- Request/response details
- Performance metrics
- Error handling

#### Performance
- Component rendering times
- API call durations
- User interaction timing

### Frontend Log Transmission

Frontend logs are sent to the backend via the `/api/logs` endpoint and include:
- Timestamp
- Log level
- Message
- Additional data
- User agent
- Current URL
- Session ID

## Configuration

### Backend Configuration

The logging system is configured in `backend/app/config/logging_config.py`:

```python
# Log levels
root_logger.setLevel(logging.INFO)

# File handlers
file_handler = logging.handlers.RotatingFileHandler(
    logs_dir / "chatbot.log",
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
```

### Frontend Configuration

Frontend logging is configured in `frontend/src/utils/logger.js`:

```javascript
// Log level based on environment
this.logLevel = process.env.NODE_ENV === 'production' ? 'warn' : 'debug';
```

## Usage Examples

### Backend Logging

```python
from app.config.logging_config import get_logger, log_chat_message, log_error

# Get a logger
logger = get_logger("api.chat")

# Log a message
logger.info("Processing chat message")

# Log chat message with details
log_chat_message(logger, "conv_123", "Hello", "user", "rag_agent", 0.95)

# Log an error
log_error(logger, exception, "chat_processing")
```

### Frontend Logging

```javascript
import logger from '../utils/logger';

// Log user action
logger.logUserAction('send_message', { conversationId: '123' });

// Log chat message
logger.logChatMessage('conv_123', 'Hello', 'user');

// Log API call
logger.logApiCall('/api/chat/send', 'POST', 200, 150);

// Log error
logger.logError('handleSendMessage', error);
```

## Testing the Logging System

Run the test script to verify logging is working:

```bash
cd backend
python test_logging.py
```

This will:
1. Test all backend endpoints
2. Send test frontend logs
3. Check log file creation
4. Display log file sizes

## Monitoring and Analysis

### Log Analysis Tools

The log files can be analyzed using:
- **grep**: Search for specific patterns
- **tail**: Monitor logs in real-time
- **log analysis tools**: ELK stack, Splunk, etc.

### Common Log Queries

```bash
# Monitor API requests in real-time
tail -f logs/api.log

# Find all errors
grep "ERROR" logs/errors.log

# Find slow API calls (>1 second)
grep "Response Time: [0-9]\.[0-9][0-9][0-9]s" logs/api.log

# Find chat messages for a specific conversation
grep "conv_123" logs/chatbot.log
```

## Security and Privacy

### Data Sanitization
- User messages are truncated to 100 characters in logs
- Sensitive data is filtered out
- IP addresses are logged for security monitoring

### Log Retention
- Logs are automatically rotated to prevent disk space issues
- Old log files are automatically deleted
- Error logs are kept longer than general logs

## Troubleshooting

### Common Issues

1. **Logs not being created**
   - Check if `logs/` directory exists
   - Verify write permissions
   - Check disk space

2. **Frontend logs not reaching backend**
   - Check network connectivity
   - Verify `/api/logs` endpoint is working
   - Check browser console for errors

3. **Performance issues**
   - Monitor log file sizes
   - Check log rotation settings
   - Consider reducing log level in production

### Debug Mode

Enable debug logging by setting the log level to DEBUG:

```python
# In backend/app/config/logging_config.py
root_logger.setLevel(logging.DEBUG)
```

```javascript
// In frontend/src/utils/logger.js
this.logLevel = 'debug';
```

## Best Practices

1. **Use appropriate log levels**
   - DEBUG: Detailed debugging information
   - INFO: General application flow
   - WARN: Potential issues
   - ERROR: Actual errors

2. **Include context**
   - Always include relevant IDs (conversation, user, etc.)
   - Add performance metrics where relevant
   - Include error details

3. **Monitor log sizes**
   - Check log file sizes regularly
   - Adjust rotation settings as needed
   - Archive old logs if needed

4. **Security considerations**
   - Never log sensitive data
   - Sanitize user input in logs
   - Monitor for suspicious activity




