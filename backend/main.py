from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time
import uvicorn

from app.config import settings
from app.config.logging_config import setup_logging, get_logger, log_api_request
from app.api.chat import router as chat_router
from app.api.logs import router as logs_router

# Setup logging
logger = setup_logging()

# Create FastAPI app
app = FastAPI(
    title="ChatBot API",
    description="Agentic AI ChatBot with RAG and MCP capabilities",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    #allow_origins=settings.allowed_origins,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router)
app.include_router(logs_router)

# Middleware to log all requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Get client IP
    client_ip = request.client.host if request.client else "unknown"
    
    # Get user agent
    user_agent = request.headers.get("user-agent", "unknown")
    
    # Process request
    response = await call_next(request)
    
    # Calculate response time
    response_time = time.time() - start_time
    
    # Log the request
    api_logger = get_logger("api")
    log_api_request(
        api_logger,
        request.method,
        str(request.url.path),
        response.status_code,
        response_time,
        user_agent,
        client_ip
    )
    
    return response

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "ChatBot API is running",
        "version": "1.0.0",
        "status": "healthy"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z"
    }

@app.get("/api/info")
async def api_info():
    """API information endpoint"""
    return {
        "name": "ChatBot API",
        "version": "1.0.0",
        "description": "Agentic AI ChatBot with intelligent routing between RAG and MCP backends",
        "features": [
            "LangGraph-based agentic AI",
            "Intelligent routing between RAG and MCP",
            "Azure AI Search integration",
            "MySQL database via MCP protocol",
            "Real-time WebSocket chat",
            "ChatGPT-like interface"
        ],
        "endpoints": {
            "chat": "/api/chat",
            "websocket": "/api/chat/ws/{conversation_id}",
            "agents": "/api/chat/agents",
            "conversations": "/api/chat/conversations"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )


