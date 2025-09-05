from typing import Dict, Any, Optional
from langchain.schema import HumanMessage
import logging
import json
from .base_agent import BaseAgent
from ..services.mysql_mcp_service import MySQLMCPService

logger = logging.getLogger(__name__)

class MCPAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            name="MCP Agent",
            description="Model Context Protocol agent for database operations"
        )
        self.mcp_service = None  # Initialize lazily
    
    def _get_mcp_service(self):
        """Get MCP service instance, creating it if needed"""
        if self.mcp_service is None:
            self.mcp_service = MySQLMCPService()
        return self.mcp_service
    
    async def process(self, message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process a message using MCP approach for database operations"""
        try:
            # Get MCP service (lazy initialization)
            mcp_service = self._get_mcp_service()
            
            # First, get database schema information
            tables = await mcp_service.list_tables()
            
            if not tables:
                return {
                    "content": "I couldn't connect to the database or no tables are available.",
                    "agent_type": "mcp",
                    "confidence": 0.0,
                    "metadata": {"error": "No database connection or tables available"}
                }
            
            # Analyze the user's intent and generate appropriate MCP request
            system_prompt = f"""You are a database assistant that helps users query a MySQL database. 
            Available tables: {', '.join(tables)}
            
            Based on the user's question, determine what database operation they need and generate an appropriate MCP request.
            Return only a JSON object with the following structure:
            {{
                "type": "query|list_tables|get_schema|sample_data",
                "query": "SQL query if type is query",
                "table_name": "table name if needed",
                "params": ["parameters if needed"],
                "explanation": "brief explanation of what you're doing"
            }}
            
            If the user is asking for data, use "query" type. If they want to see table structure, use "get_schema".
            If they want to explore available data, use "sample_data"."""
            
            messages = [HumanMessage(content=message)]
            response = await self.generate_response(messages, system_prompt)
            
            # Parse the JSON response
            try:
                mcp_request = json.loads(response)
            except json.JSONDecodeError:
                # Fallback: try to extract SQL query from the response
                mcp_request = {
                    "type": "query",
                    "query": response,
                    "explanation": "Generated SQL query based on user request"
                }
            
            # Execute the MCP request
            mcp_response = await mcp_service.execute_mcp_request(mcp_request)
            
            if "error" in mcp_response:
                return {
                    "content": f"I encountered an error while processing your database request: {mcp_response['error']}",
                    "agent_type": "mcp",
                    "confidence": 0.0,
                    "metadata": {"error": mcp_response["error"]}
                }
            
            # Format the response for the user
            formatted_response = self._format_mcp_response(mcp_response, mcp_request.get("explanation", ""))
            
            return {
                "content": formatted_response,
                "agent_type": "mcp",
                "confidence": 0.8,
                "metadata": {
                    "mcp_request": mcp_request,
                    "mcp_response": mcp_response,
                    "tables_available": tables
                }
            }
            
        except Exception as e:
            logger.error(f"Error in MCP agent: {str(e)}")
            return {
                "content": f"I encountered an error while processing your database request: {str(e)}",
                "agent_type": "mcp",
                "confidence": 0.0,
                "metadata": {"error": str(e)}
            }
    
    def _format_mcp_response(self, mcp_response: Dict[str, Any], explanation: str) -> str:
        """Format MCP response for user consumption"""
        response_type = mcp_response.get("type")
        
        if response_type == "list_tables_response":
            tables = mcp_response.get("tables", [])
            return f"Available tables in the database:\n" + "\n".join([f"- {table}" for table in tables])
        
        elif response_type == "schema_response":
            schema = mcp_response.get("schema", {})
            table_name = schema.get("table_name", "Unknown")
            columns = schema.get("columns", [])
            
            result = f"Schema for table '{table_name}':\n"
            for col in columns:
                result += f"- {col['COLUMN_NAME']}: {col['DATA_TYPE']}"
                if col['IS_NULLABLE'] == 'NO':
                    result += " (NOT NULL)"
                result += "\n"
            return result
        
        elif response_type == "query_response":
            results = mcp_response.get("results", [])
            if not results:
                return "The query returned no results."
            
            result = f"Query results ({len(results)} rows):\n\n"
            if results:
                # Show column headers
                headers = list(results[0].keys())
                result += " | ".join(headers) + "\n"
                result += "-" * (len(" | ".join(headers))) + "\n"
                
                # Show data rows
                for row in results[:10]:  # Limit to first 10 rows
                    result += " | ".join([str(row.get(h, "")) for h in headers]) + "\n"
                
                if len(results) > 10:
                    result += f"\n... and {len(results) - 10} more rows"
            
            return result
        
        elif response_type == "sample_data_response":
            data = mcp_response.get("data", [])
            if not data:
                return "No sample data available for this table."
            
            result = f"Sample data ({len(data)} rows):\n\n"
            if data:
                headers = list(data[0].keys())
                result += " | ".join(headers) + "\n"
                result += "-" * (len(" | ".join(headers))) + "\n"
                
                for row in data:
                    result += " | ".join([str(row.get(h, "")) for h in headers]) + "\n"
            
            return result
        
        else:
            return f"Database operation completed. {explanation}"
    
    def should_handle(self, message: str) -> bool:
        """Determine if this agent should handle the message"""
        # Keywords that suggest database queries
        db_keywords = [
            "database", "table", "query", "sql", "select", "insert", "update", "delete",
            "data", "records", "rows", "columns", "schema", "show me", "get", "find",
            "count", "sum", "average", "total", "list", "display", "show"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in db_keywords)
