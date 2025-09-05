from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any, List
import json
import uuid
import time
from datetime import datetime

from ..models.chat import ChatRequest, ChatResponse, Message, MessageRole
from ..agents.router_agent import RouterAgent
from ..config.logging_config import get_logger, log_chat_message, log_error, log_performance

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Get loggers
chat_logger = get_logger("api.chat")
ws_logger = get_logger("websocket")
agent_logger = get_logger("agents")

# Store active WebSocket connections
active_connections: List[WebSocket] = []
# Store conversations in memory (in production, use a database)
conversations: Dict[str, List[Message]] = {}

# Initialize the router agent
router_agent = RouterAgent()
chat_logger.info("Router agent initialized successfully")

@router.post("/send")
async def send_message(request: ChatRequest) -> ChatResponse:
    """Send a message and get a response"""
    start_time = time.time()
    
    try:
        chat_logger.info(f"Processing chat message - User: {request.user_id or 'anonymous'}")
        
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())
        chat_logger.info(f"Using conversation ID: {conversation_id}")
        
        # Log user message
        log_chat_message(
            chat_logger,
            conversation_id,
            request.message,
            "user",
            None,
            None
        )
        
        # Add user message to conversation
        user_message = Message(
            role=MessageRole.USER,
            content=request.message,
            timestamp=datetime.now()
        )
        
        if conversation_id not in conversations:
            conversations[conversation_id] = []
            chat_logger.info(f"Created new conversation: {conversation_id}")
        
        conversations[conversation_id].append(user_message)
        
        # Process message with router agent
        agent_start_time = time.time()
        agent_response = await router_agent.process(
            message=request.message,
            context=request.context
        )
        agent_duration = time.time() - agent_start_time
        
        # Log agent performance
        log_performance(
            agent_logger,
            f"agent_processing_{agent_response.get('agent_type', 'unknown')}",
            agent_duration,
            {
                "conversation_id": conversation_id,
                "message_length": len(request.message),
                "agent_type": agent_response.get("agent_type"),
                "confidence": agent_response.get("confidence")
            }
        )
        
        # Create assistant message
        assistant_message = Message(
            role=MessageRole.ASSISTANT,
            content=agent_response["content"],
            timestamp=datetime.now(),
            metadata={
                "agent_type": agent_response.get("agent_type"),
                "confidence": agent_response.get("confidence"),
                "routing_info": agent_response.get("routing_info", {})
            }
        )
        
        # Log assistant message
        log_chat_message(
            chat_logger,
            conversation_id,
            agent_response["content"],
            "assistant",
            agent_response.get("agent_type"),
            agent_response.get("confidence")
        )
        
        conversations[conversation_id].append(assistant_message)
        
        # Create response
        response = ChatResponse(
            message=agent_response["content"],
            conversation_id=conversation_id,
            timestamp=datetime.now(),
            agent_used=agent_response.get("agent_type"),
            confidence=agent_response.get("confidence"),
            metadata=agent_response.get("metadata", {})
        )
        
        total_duration = time.time() - start_time
        log_performance(
            chat_logger,
            "chat_message_processing",
            total_duration,
            {
                "conversation_id": conversation_id,
                "agent_type": agent_response.get("agent_type"),
                "confidence": agent_response.get("confidence")
            }
        )
        
        chat_logger.info(f"Successfully processed message for conversation {conversation_id}")
        return response
        
    except Exception as e:
        total_duration = time.time() - start_time
        log_error(chat_logger, e, f"chat_message_processing - conversation: {request.conversation_id or 'new'}")
        log_performance(chat_logger, "chat_message_error", total_duration, {"error": str(e)})
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str) -> Dict[str, Any]:
    """Get conversation history"""
    try:
        chat_logger.info(f"Retrieving conversation: {conversation_id}")
        
        if conversation_id not in conversations:
            chat_logger.warning(f"Conversation not found: {conversation_id}")
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        message_count = len(conversations[conversation_id])
        chat_logger.info(f"Retrieved conversation {conversation_id} with {message_count} messages")
        
        return {
            "conversation_id": conversation_id,
            "messages": [msg.dict() for msg in conversations[conversation_id]],
            "message_count": message_count
        }
    except HTTPException:
        raise
    except Exception as e:
        log_error(chat_logger, e, f"get_conversation - conversation_id: {conversation_id}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/conversations")
async def list_conversations() -> Dict[str, Any]:
    """List all conversations"""
    try:
        conversation_count = len(conversations)
        chat_logger.info(f"Listing {conversation_count} conversations")
        
        result = {
            "conversations": [
                {
                    "id": conv_id,
                    "message_count": len(messages),
                    "last_message": messages[-1].content if messages else None,
                    "last_timestamp": messages[-1].timestamp if messages else None
                }
                for conv_id, messages in conversations.items()
            ]
        }
        
        chat_logger.info(f"Successfully listed {conversation_count} conversations")
        return result
    except Exception as e:
        log_error(chat_logger, e, "list_conversations")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str) -> Dict[str, str]:
    """Delete a conversation"""
    try:
        chat_logger.info(f"Attempting to delete conversation: {conversation_id}")
        
        if conversation_id not in conversations:
            chat_logger.warning(f"Conversation not found for deletion: {conversation_id}")
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        message_count = len(conversations[conversation_id])
        del conversations[conversation_id]
        
        chat_logger.info(f"Successfully deleted conversation {conversation_id} with {message_count} messages")
        return {"message": "Conversation deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        log_error(chat_logger, e, f"delete_conversation - conversation_id: {conversation_id}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/agents")
async def get_agents() -> Dict[str, Any]:
    """Get information about available agents"""
    try:
        chat_logger.info("Retrieving agent information")
        
        agents = router_agent.get_available_agents()
        capabilities = await router_agent.get_agent_capabilities()
        
        chat_logger.info(f"Retrieved {len(agents)} available agents")
        
        return {
            "agents": agents,
            "capabilities": capabilities
        }
    except Exception as e:
        log_error(chat_logger, e, "get_agents")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.websocket("/ws/{conversation_id}")
async def websocket_endpoint(websocket: WebSocket, conversation_id: str):
    """WebSocket endpoint for real-time chat"""
    try:
        await websocket.accept()
        active_connections.append(websocket)
        ws_logger.info(f"WebSocket connection established for conversation {conversation_id}")
        ws_logger.info(f"Active WebSocket connections: {len(active_connections)}")
        
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            ws_logger.info(f"Received WebSocket message for conversation {conversation_id}")
            
            # Process message
            request = ChatRequest(
                message=message_data.get("message", ""),
                conversation_id=conversation_id,
                user_id=message_data.get("user_id"),
                context=message_data.get("context")
            )
            
            # Get response
            response = await send_message(request)
            
            # Send response back to client
            await websocket.send_text(json.dumps({
                "type": "message",
                "data": response.dict()
            }))
            
            ws_logger.info(f"Sent WebSocket response for conversation {conversation_id}")
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        ws_logger.info(f"WebSocket disconnected for conversation {conversation_id}")
        ws_logger.info(f"Remaining active WebSocket connections: {len(active_connections)}")
    except Exception as e:
        log_error(ws_logger, e, f"websocket_endpoint - conversation_id: {conversation_id}")
        if websocket in active_connections:
            active_connections.remove(websocket)
            ws_logger.info(f"Removed WebSocket connection due to error. Remaining: {len(active_connections)}")
        
        try:
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": str(e)
            }))
            ws_logger.info(f"Sent error message to WebSocket client for conversation {conversation_id}")
        except Exception as send_error:
            ws_logger.error(f"Failed to send error message to WebSocket client: {str(send_error)}")


