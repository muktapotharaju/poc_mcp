import logging
from typing import List, Dict, Any, Optional
import httpx
from ..config.settings import settings

logger = logging.getLogger(__name__)

class AzureSearchService:
    def __init__(self):
        self.endpoint = settings.azure_search_endpoint
        self.key = settings.azure_search_key
        self.index_name = settings.azure_search_index
        
        if not all([self.endpoint, self.key, self.index_name]):
            logger.warning("Azure Search credentials not fully configured")
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for Azure Search API requests"""
        return {
            'Content-Type': 'application/json',
            'api-key': self.key
        }
    
    def _get_search_url(self, query: str) -> str:
        """Build search URL for Azure Search API"""
        return f"{self.endpoint}/indexes/{self.index_name}/docs/search?api-version=2023-11-01"
    
    async def get_relevant_context(self, query: str, top: int = 5) -> str:
        """Retrieve relevant documents from Azure Search"""
        if not all([self.endpoint, self.key, self.index_name]):
            logger.warning("Azure Search not configured, returning empty context")
            return ""
        
        try:
            # Build search request
            search_payload = {
                "search": query,
                "top": top,
                "queryType": "simple",
                "searchMode": "all"
            }
            
            # Make request to Azure Search
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self._get_search_url(query),
                    headers=self._get_headers(),
                    json=search_payload,
                    timeout=10
                )
            
            if response.status_code == 200:
                results = response.json()
                documents = results.get('value', [])
                
                if not documents:
                    logger.info("No relevant documents found for query")
                    return ""
                
                # Extract content from documents
                context_parts = []
                for doc in documents:
                    # Try to extract content from common fields
                    content = (
                        doc.get('content') or 
                        doc.get('text') or 
                        doc.get('description') or 
                        doc.get('summary') or
                        str(doc)
                    )
                    if content:
                        context_parts.append(content)
                
                return "\n\n".join(context_parts)
            else:
                logger.error(f"Azure Search API error: {response.status_code} - {response.text}")
                return ""
                
        except Exception as e:
            logger.error(f"Error querying Azure Search: {str(e)}")
            return ""
    
    async def search_documents(self, query: str, top: int = 10) -> List[Dict[str, Any]]:
        """Search documents and return full results"""
        if not all([self.endpoint, self.key, self.index_name]):
            logger.warning("Azure Search not configured")
            return []
        
        try:
            search_payload = {
                "search": query,
                "top": top,
                "queryType": "simple",
                "searchMode": "all"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self._get_search_url(query),
                    headers=self._get_headers(),
                    json=search_payload,
                    timeout=10
                )
            
            if response.status_code == 200:
                results = response.json()
                return results.get('value', [])
            else:
                logger.error(f"Azure Search API error: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    async def get_document_by_id(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific document by ID"""
        if not all([self.endpoint, self.key, self.index_name]):
            logger.warning("Azure Search not configured")
            return None
        
        try:
            url = f"{self.endpoint}/indexes/{self.index_name}/docs/{document_id}?api-version=2023-11-01"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    headers=self._get_headers(),
                    timeout=10
                )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Error getting document {document_id}: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting document by ID: {str(e)}")
            return None
    
    def is_configured(self) -> bool:
        """Check if Azure Search is properly configured"""
        return all([self.endpoint, self.key, self.index_name])
