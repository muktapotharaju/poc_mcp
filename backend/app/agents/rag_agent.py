from typing import Dict, Any, Optional
from langchain.schema import HumanMessage
import logging
from .base_agent import BaseAgent
from ..services.azure_search_service import AzureSearchService

logger = logging.getLogger(__name__)

class RAGAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="RAG Agent",
            description="Retrieval-Augmented Generation agent for document-based questions"
        )
        self.search_service = AzureSearchService()
    
    async def process(self, message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a message using RAG approach"""
        try:
            # Retrieve relevant documents
            relevant_context = await self.search_service.get_relevant_context(message)
            
            if not relevant_context:
                return {
                    "content": "I couldn't find any relevant documents to answer your question. Please try rephrasing or ask about a different topic.",
                    "agent_type": "rag",
                    "confidence": 0.0,
                    "metadata": {
                        "documents_found": 0,
                        "context_length": 0
                    }
                }
            
            # Generate response using retrieved context
            system_prompt = f"""You are a helpful assistant that answers questions based on the provided context. 
            Use only the information from the context to answer the question. If the context doesn't contain 
            enough information to answer the question, say so clearly.
            
            Context:
            {relevant_context}
            
            Answer the following question based on the context above:"""
            
            messages = [HumanMessage(content=message)]
            response = await self.generate_response(messages, system_prompt)
            
            # Calculate confidence based on context relevance
            confidence = min(0.9, len(relevant_context) / 1000)  # Simple heuristic
            
            return {
                "content": response,
                "agent_type": "rag",
                "confidence": confidence,
                "metadata": {
                    "documents_found": len(relevant_context.split("\n\n")),
                    "context_length": len(relevant_context),
                    "context_preview": relevant_context[:200] + "..." if len(relevant_context) > 200 else relevant_context
                }
            }
            
        except Exception as e:
            logger.error(f"Error in RAG agent: {str(e)}")
            return {
                "content": f"I encountered an error while processing your request: {str(e)}",
                "agent_type": "rag",
                "confidence": 0.0,
                "metadata": {"error": str(e)}
            }
    
    def should_handle(self, message: str) -> bool:
        """Determine if this agent should handle the message"""
        # Keywords that suggest document/knowledge base queries
        rag_keywords = [
            "document", "file", "report", "manual", "guide", "policy", "procedure",
            "information", "data", "research", "study", "analysis", "findings",
            "what does", "how to", "where can I find", "tell me about", "explain"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in rag_keywords)





