from typing import Dict, Any, Optional, List
from langchain.schema import HumanMessage
import logging
from .base_agent import BaseAgent
from .rag_agent import RAGAgent
from .mcp_agent import MCPAgent

logger = logging.getLogger(__name__)

class RouterAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="Router Agent",
            description="Intelligent router that directs queries to appropriate specialized agents"
        )
        self.agents = {
            "rag": RAGAgent(),
            "mcp": MCPAgent()
        }
    
    async def process(self, message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Route the message to the appropriate agent"""
        try:
            # Determine which agent should handle this message
            selected_agent = await self._select_agent(message)
            
            if not selected_agent:
                # Fallback to general conversation
                return await self._handle_general_conversation(message)
            
            # Process with the selected agent
            result = await selected_agent.process(message, context)
            
            # Add routing information to the result
            result["routing_info"] = {
                "selected_agent": selected_agent.name,
                "agent_type": selected_agent.__class__.__name__,
                "routing_confidence": result.get("confidence", 0.0)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error in router agent: {str(e)}")
            return {
                "content": f"I encountered an error while processing your request: {str(e)}",
                "agent_type": "router",
                "confidence": 0.0,
                "metadata": {"error": str(e)}
            }
    
    async def _select_agent(self, message: str) -> Optional[BaseAgent]:
        """Select the most appropriate agent for the message"""
        try:
            # Use LLM to analyze the message and select the best agent
            system_prompt = """You are an intelligent router that analyzes user messages and determines which specialized agent should handle them.

Available agents:
1. RAG Agent: Handles document-based questions, information retrieval, explanations, how-to questions, and general knowledge queries
2. MCP Agent: Handles database queries, data analysis, SQL operations, table exploration, and data retrieval

Analyze the user's message and respond with ONLY the agent name: "RAG" or "MCP"

Consider these guidelines:
- RAG: Questions about documents, policies, procedures, explanations, how-to guides, general information
- MCP: Questions about data, databases, tables, records, SQL queries, data analysis, showing data

Respond with just the agent name: RAG or MCP"""

            messages = [HumanMessage(content=message)]
            response = await self.generate_response(messages, system_prompt)
            
            # Clean and parse the response
            agent_choice = response.strip().upper()
            
            if "RAG" in agent_choice:
                return self.agents["rag"]
            elif "MCP" in agent_choice:
                return self.agents["mcp"]
            else:
                # Fallback to keyword-based routing
                return self._fallback_routing(message)
                
        except Exception as e:
            logger.error(f"Error in agent selection: {str(e)}")
            return self._fallback_routing(message)
    
    def _fallback_routing(self, message: str) -> Optional[BaseAgent]:
        """Fallback routing based on keywords"""
        message_lower = message.lower()
        
        # Check RAG agent keywords
        if self.agents["rag"].should_handle(message):
            return self.agents["rag"]
        
        # Check MCP agent keywords
        if self.agents["mcp"].should_handle(message):
            return self.agents["mcp"]
        
        # If no clear match, default to RAG for general questions
        return self.agents["rag"]
    
    async def _handle_general_conversation(self, message: str) -> Dict[str, Any]:
        """Handle general conversation when no specific agent is selected"""
        system_prompt = """You are a helpful AI assistant. Provide a friendly and informative response to the user's message. 
        If you're not sure about something, be honest about it and suggest they try rephrasing their question."""
        
        messages = [HumanMessage(content=message)]
        response = await self.generate_response(messages, system_prompt)
        
        return {
            "content": response,
            "agent_type": "general",
            "confidence": 0.5,
            "metadata": {
                "routing_method": "general_conversation",
                "available_agents": list(self.agents.keys())
            }
        }
    
    def get_available_agents(self) -> List[Dict[str, Any]]:
        """Get information about available agents"""
        return [
            {
                "name": agent.name,
                "description": agent.description,
                "type": agent.__class__.__name__
            }
            for agent in self.agents.values()
        ]
    
    async def get_agent_capabilities(self) -> Dict[str, Any]:
        """Get detailed capabilities of all agents"""
        capabilities = {}
        for name, agent in self.agents.items():
            capabilities[name] = agent.get_capabilities()
        return capabilities





