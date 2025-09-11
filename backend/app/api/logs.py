from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Any, Dict
from datetime import datetime

from ..config.logging_config import get_logger, log_error

router = APIRouter(prefix="/api/logs", tags=["logs"])

# Get logger for frontend logs
frontend_logger = get_logger("frontend")

class FrontendLogEntry(BaseModel):
    timestamp: str
    level: str
    message: str
    data: Optional[Any] = None
    userAgent: Optional[str] = None
    url: Optional[str] = None
    sessionId: Optional[str] = None

@router.post("/")
async def receive_frontend_log(log_entry: FrontendLogEntry):
    """Receive and log frontend messages"""
    try:
        # Format the log message
        log_message = f"Frontend [{log_entry.level.upper()}] - {log_entry.message}"
        
        # Add context information
        context_info = []
        if log_entry.sessionId:
            context_info.append(f"Session: {log_entry.sessionId}")
        if log_entry.url:
            context_info.append(f"URL: {log_entry.url}")
        if log_entry.userAgent:
            context_info.append(f"User-Agent: {log_entry.userAgent[:100]}...")
        
        if context_info:
            log_message += f" | {' | '.join(context_info)}"
        
        # Log based on level
        if log_entry.level == "error":
            frontend_logger.error(log_message, extra={"data": log_entry.data})
        elif log_entry.level == "warn":
            frontend_logger.warning(log_message, extra={"data": log_entry.data})
        elif log_entry.level == "info":
            frontend_logger.info(log_message, extra={"data": log_entry.data})
        else:  # debug
            frontend_logger.debug(log_message, extra={"data": log_entry.data})
        
        return {"status": "logged"}
        
    except Exception as e:
        log_error(frontend_logger, e, "receive_frontend_log")
        raise HTTPException(status_code=500, detail="Failed to log frontend message")



