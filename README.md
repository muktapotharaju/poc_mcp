# ChatBot - Agentic AI Assistant

A modern AI chatbot with a ChatGPT-like interface, powered by LangGraph for agentic capabilities and intelligent routing between RAG (Azure AI Search) and MCP (MySQL) backends.

## Features

- 🤖 **Agentic AI**: LangGraph-based intelligent agent system
- 🎯 **Smart Routing**: Router agent to direct queries to appropriate backends
- 🔍 **RAG Integration**: Azure AI Search for document retrieval
- 🗄️ **MCP Protocol**: MySQL database integration via Model Context Protocol
- 🎨 **Modern UI**: React-based ChatGPT-like interface
- ⚡ **FastAPI Backend**: High-performance Python backend

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │  FastAPI Backend│    │  LangGraph Agent│
│                 │◄──►│                 │◄──►│                 │
│  ChatGPT-like UI│    │  WebSocket API  │    │  Router Agent   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │  Azure AI Search│    │  MySQL Database │
                       │     (RAG)       │    │   (MCP)         │
                       └─────────────────┘    └─────────────────┘
```

## Project Structure

```
ChatBot/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── services/
│   │   ├── models/
│   │   └── api/
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── config/
├── docs/
└── README.md
```

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 16+
- MySQL Database
- Azure AI Search Service

### Backend Setup

1. Create virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your Azure and MySQL credentials
```

4. Run the backend:
```bash
uvicorn main:app --reload
```

### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start development server:
```bash
npm start
```

## Environment Variables

Create a `.env` file in the backend directory:

```env
# Azure AI Search
AZURE_SEARCH_ENDPOINT=your_search_endpoint
AZURE_SEARCH_KEY=your_search_key
AZURE_SEARCH_INDEX=your_index_name

# MySQL Database
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database

# OpenAI (for LangGraph)
OPENAI_API_KEY=your_openai_key

# FastAPI
SECRET_KEY=your_secret_key
```

## Usage

1. Open your browser to `http://localhost:3000`
2. Start chatting with the AI assistant
3. The router agent will automatically direct your queries to the appropriate backend:
   - Document-related queries → Azure AI Search (RAG)
   - Data queries → MySQL Database (MCP)

## Development

### Adding New Agents

1. Create a new agent in `backend/app/agents/`
2. Register it in the router agent
3. Update the routing logic as needed

### Customizing the UI

The React frontend is built with modern components and can be easily customized in `frontend/src/`.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details.

