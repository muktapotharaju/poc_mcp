import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path

def setup_logging():
    """Setup comprehensive logging for the ChatBot application"""
    
    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Create a custom formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Setup root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Clear any existing handlers
    root_logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # File handler for all logs
    file_handler = logging.handlers.RotatingFileHandler(
        logs_dir / "chatbot.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # Separate file handler for errors
    error_handler = logging.handlers.RotatingFileHandler(
        logs_dir / "errors.log",
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    root_logger.addHandler(error_handler)
    
    # Separate file handler for API requests
    api_handler = logging.handlers.RotatingFileHandler(
        logs_dir / "api.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    api_handler.setLevel(logging.INFO)
    api_handler.setFormatter(formatter)
    
    # Create API logger
    api_logger = logging.getLogger("api")
    api_logger.setLevel(logging.INFO)
    api_logger.addHandler(api_handler)
    
    # Create agent logger
    agent_logger = logging.getLogger("agents")
    agent_logger.setLevel(logging.INFO)
    
    # Create websocket logger
    ws_logger = logging.getLogger("websocket")
    ws_logger.setLevel(logging.INFO)
    
    # Create database logger
    db_logger = logging.getLogger("database")
    db_logger.setLevel(logging.INFO)
    
    # Create frontend logger
    frontend_logger = logging.getLogger("frontend")
    frontend_logger.setLevel(logging.INFO)
    
    # Log startup message
    root_logger.info("=" * 60)
    root_logger.info("ChatBot Application Starting")
    root_logger.info(f"Timestamp: {datetime.now()}")
    root_logger.info(f"Logs directory: {logs_dir.absolute()}")
    root_logger.info("=" * 60)
    
    return root_logger

def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name"""
    return logging.getLogger(name)

def log_api_request(logger: logging.Logger, method: str, path: str, status_code: int, 
                   response_time: float, user_agent: str = None, ip: str = None):
    """Log API request details"""
    logger.info(
        f"API Request: {method} {path} - Status: {status_code} - "
        f"Response Time: {response_time:.3f}s"
        f"{f' - User-Agent: {user_agent}' if user_agent else ''}"
        f"{f' - IP: {ip}' if ip else ''}"
    )

def log_chat_message(logger: logging.Logger, conversation_id: str, message: str, 
                    role: str, agent_type: str = None, confidence: float = None):
    """Log chat message details"""
    logger.info(
        f"Chat Message - Conversation: {conversation_id} - Role: {role} - "
        f"Agent: {agent_type or 'N/A'} - Confidence: {confidence or 'N/A'} - "
        f"Message: {message[:100]}{'...' if len(message) > 100 else ''}"
    )

def log_error(logger: logging.Logger, error: Exception, context: str = None):
    """Log error with context"""
    logger.error(
        f"Error in {context or 'unknown context'}: {str(error)}",
        exc_info=True
    )

def log_performance(logger: logging.Logger, operation: str, duration: float, 
                   details: dict = None):
    """Log performance metrics"""
    details_str = f" - Details: {details}" if details else ""
    logger.info(f"Performance - {operation}: {duration:.3f}s{details_str}")



