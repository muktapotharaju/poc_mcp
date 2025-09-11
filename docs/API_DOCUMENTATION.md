# ChatBot API Documentation

## Overview

The ChatBot API is a FastAPI-based backend that provides intelligent chat capabilities with agentic AI routing between RAG (Azure AI Search) and MCP (MySQL) backends.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, you should implement proper authentication mechanisms.

## Endpoints

### Health Check

#### GET /health

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### API Information

#### GET /api/info

Get information about the API and its capabilities.

**Response:**
```json
{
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
```

### Chat Endpoints

#### POST /api/chat/send

Send a message and get a response from the AI assistant.

**Request Body:**
```json
{
  "message": "What is the capital of France?",
  "conversation_id": "optional-conversation-id",
  "user_id": "optional-user-id",
  "context": {}
}
```

**Response:**
```json
{
  "message": "The capital of France is Paris.",
  "conversation_id": "conversation-id",
  "timestamp": "2024-01-01T12:00:00Z",
  "agent_used": "rag",
  "confidence": 0.95,
  "metadata": {
    "routing_info": {
      "selected_agent": "RAG Agent",
      "agent_type": "RAGAgent",
      "routing_confidence": 0.95
    }
  }
}
```

#### GET /api/chat/conversations

List all conversations.

**Response:**
```json
{
  "conversations": [
    {
      "id": "conversation-id",
      "message_count": 5,
      "last_message": "The capital of France is Paris.",
      "last_timestamp": "2024-01-01T12:00:00Z"
    }
  ]
}
```

#### GET /api/chat/conversations/{conversation_id}

Get a specific conversation with all messages.

**Response:**
```json
{
  "conversation_id": "conversation-id",
  "messages": [
    {
      "id": "message-id",
      "role": "user",
      "content": "What is the capital of France?",
      "timestamp": "2024-01-01T12:00:00Z"
    },
    {
      "id": "message-id-2",
      "role": "assistant",
      "content": "The capital of France is Paris.",
      "timestamp": "2024-01-01T12:00:01Z",
      "metadata": {
        "agent_type": "rag",
        "confidence": 0.95
      }
    }
  ],
  "message_count": 2
}
```

#### DELETE /api/chat/conversations/{conversation_id}

Delete a conversation.

**Response:**
```json
{
  "message": "Conversation deleted successfully"
}
```

#### GET /api/chat/agents

Get information about available AI agents.

**Response:**
```json
{
  "agents": [
    {
      "name": "RAG Agent",
      "description": "Retrieval-Augmented Generation agent for document-based questions",
      "type": "RAGAgent"
    },
    {
      "name": "MCP Agent",
      "description": "Model Context Protocol agent for database operations",
      "type": "MCPAgent"
    }
  ],
  "capabilities": {
    "rag": {
      "name": "RAG Agent",
      "description": "Retrieval-Augmented Generation agent for document-based questions",
      "type": "RAGAgent"
    },
    "mcp": {
      "name": "MCP Agent",
      "description": "Model Context Protocol agent for database operations",
      "type": "MCPAgent"
    }
  }
}
```

### WebSocket Endpoint

#### WebSocket /api/chat/ws/{conversation_id}

Real-time chat via WebSocket connection.

**Connection:**
```
ws://localhost:8000/api/chat/ws/{conversation_id}
```

**Send Message:**
```json
{
  "message": "What is the capital of France?",
  "user_id": "optional-user-id",
  "context": {}
}
```

**Receive Response:**
```json
{
  "type": "message",
  "data": {
    "message": "The capital of France is Paris.",
    "conversation_id": "conversation-id",
    "timestamp": "2024-01-01T12:00:00Z",
    "agent_used": "rag",
    "confidence": 0.95,
    "metadata": {
      "routing_info": {
        "selected_agent": "RAG Agent",
        "agent_type": "RAGAgent",
        "routing_confidence": 0.95
      }
    }
  }
}
```

**Error Response:**
```json
{
  "type": "error",
  "message": "Error description"
}
```

## Agent Types

### RAG Agent

The RAG (Retrieval-Augmented Generation) agent handles:
- Document-based questions
- Information retrieval
- Explanations and how-to guides
- General knowledge queries

**Keywords that trigger RAG agent:**
- document, file, report, manual, guide
- policy, procedure, information, data
- research, study, analysis, findings
- what does, how to, where can I find
- tell me about, explain

### MCP Agent

The MCP (Model Context Protocol) agent handles:
- Database queries and operations
- Data analysis and retrieval
- SQL operations
- Table exploration
- Data visualization requests

**Keywords that trigger MCP agent:**
- database, table, query, sql
- select, insert, update, delete
- data, records, rows, columns
- schema, show me, get, find
- count, sum, average, total
- list, display, show

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK`: Successful request
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

Error responses include a detail message:

```json
{
  "detail": "Error description"
}
```

## Rate Limiting

Currently, no rate limiting is implemented. In production, consider implementing rate limiting to prevent abuse.

## CORS

The API supports CORS for cross-origin requests. Configured origins:
- `http://localhost:3000`
- `http://127.0.0.1:3000`

## Environment Variables

Required environment variables (see `backend/env.example`):

```env
# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-search-service.search.windows.net
AZURE_SEARCH_KEY=your_search_key_here
AZURE_SEARCH_INDEX=your_index_name

# MySQL Database
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database_name

# OpenAI
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4

# FastAPI
SECRET_KEY=your_secret_key_here
DEBUG=True
HOST=0.0.0.0
PORT=8000

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

## Examples

### JavaScript/React Example

```javascript
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

// Send a message
const sendMessage = async (message, conversationId) => {
  try {
    const response = await axios.post(`${API_BASE_URL}/api/chat/send`, {
      message,
      conversation_id: conversationId
    });
    return response.data;
  } catch (error) {
    console.error('Error:', error.response?.data || error.message);
    throw error;
  }
};

// WebSocket connection
const connectWebSocket = (conversationId) => {
  const ws = new WebSocket(`ws://localhost:8000/api/chat/ws/${conversationId}`);
  
  ws.onopen = () => {
    console.log('WebSocket connected');
  };
  
  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'message') {
      console.log('Received:', data.data.message);
    } else if (data.type === 'error') {
      console.error('Error:', data.message);
    }
  };
  
  ws.onclose = () => {
    console.log('WebSocket disconnected');
  };
  
  return ws;
};
```

### Python Example

```python
import requests
import json

API_BASE_URL = 'http://localhost:8000'

# Send a message
def send_message(message, conversation_id=None):
    url = f"{API_BASE_URL}/api/chat/send"
    data = {
        "message": message,
        "conversation_id": conversation_id
    }
    
    response = requests.post(url, json=data)
    response.raise_for_status()
    return response.json()

# Get conversations
def get_conversations():
    url = f"{API_BASE_URL}/api/chat/conversations"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

# Example usage
try:
    result = send_message("What is the capital of France?")
    print(f"Response: {result['message']}")
    print(f"Agent used: {result['agent_used']}")
    print(f"Confidence: {result['confidence']}")
except requests.exceptions.RequestException as e:
    print(f"Error: {e}")
```





