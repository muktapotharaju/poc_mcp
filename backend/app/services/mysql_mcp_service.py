import pymysql
import json
import logging
from typing import List, Dict, Any, Optional
from ..config.settings import settings

logger = logging.getLogger(__name__)

class MySQLMCPService:
    def __init__(self):
        self.host = settings.mysql_host
        self.port = settings.mysql_port
        self.user = settings.mysql_user
        self.password = settings.mysql_password
        self.database = settings.mysql_database
        self.connection = None
        
        if not all([self.host, self.user, self.password, self.database]):
            logger.warning("MySQL credentials not fully configured")
        else:
            self._connect()
    
    def _connect(self):
        """Establish connection to MySQL database"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            logger.info("Successfully connected to MySQL database")
        except Exception as e:
            logger.error(f"Error connecting to MySQL: {str(e)}")
            self.connection = None
    
    def _ensure_connection(self):
        """Ensure database connection is active"""
        if not self.connection:
            self._connect()
        elif not self.connection.open:
            self._connect()
    
    async def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Execute a SQL query and return results"""
        self._ensure_connection()
        
        if not self.connection:
            logger.error("No database connection available")
            return []
        
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                if query.strip().upper().startswith('SELECT'):
                    results = cursor.fetchall()
                    return [dict(row) for row in results]
                else:
                    self.connection.commit()
                    return [{"affected_rows": cursor.rowcount}]
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}")
            self.connection.rollback()
            return []
    
    async def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Get schema information for a table"""
        query = """
        SELECT 
            COLUMN_NAME,
            DATA_TYPE,
            IS_NULLABLE,
            COLUMN_DEFAULT,
            COLUMN_KEY,
            EXTRA
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
        ORDER BY ORDINAL_POSITION
        """
        
        results = await self.execute_query(query, (self.database, table_name))
        return {
            "table_name": table_name,
            "columns": results
        }
    
    async def list_tables(self) -> List[str]:
        """List all tables in the database"""
        query = "SHOW TABLES"
        results = await self.execute_query(query)
        return [list(row.values())[0] for row in results]
    
    async def get_table_data(self, table_name: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get sample data from a table"""
        query = f"SELECT * FROM {table_name} LIMIT %s"
        return await self.execute_query(query, (limit,))
    
    async def execute_mcp_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Execute MCP-style request"""
        request_type = request.get("type")
        
        if request_type == "list_tables":
            tables = await self.list_tables()
            return {
                "type": "list_tables_response",
                "tables": tables
            }
        
        elif request_type == "get_schema":
            table_name = request.get("table_name")
            if not table_name:
                return {"error": "table_name is required"}
            
            schema = await self.get_table_schema(table_name)
            return {
                "type": "schema_response",
                "schema": schema
            }
        
        elif request_type == "query":
            sql_query = request.get("query")
            params = request.get("params")
            
            if not sql_query:
                return {"error": "query is required"}
            
            results = await self.execute_query(sql_query, params)
            return {
                "type": "query_response",
                "results": results
            }
        
        elif request_type == "sample_data":
            table_name = request.get("table_name")
            limit = request.get("limit", 10)
            
            if not table_name:
                return {"error": "table_name is required"}
            
            data = await self.get_table_data(table_name, limit)
            return {
                "type": "sample_data_response",
                "data": data
            }
        
        else:
            return {"error": f"Unknown request type: {request_type}"}
    
    async def close(self):
        """Close database connection"""
        if self.connection and self.connection.open:
            self.connection.close()
            logger.info("MySQL connection closed")


