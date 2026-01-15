"""
Data Harvester Agent - Collects and aggregates data from various sources.
"""

from typing import Optional
from backend.services.search import SearchService


class DataHarvester:
    """Agent responsible for harvesting data from multiple sources."""
    
    def __init__(self, search_service: Optional[SearchService] = None):
        """
        Initialize the Data Harvester agent.
        
        Args:
            search_service: SearchService instance (creates new one if not provided)
        """
        self.search_service = search_service or SearchService()
    
    def _build_queries(self, identity: dict) -> list[str]:
        """
        Build search queries from resolved identity.
        
        Args:
            identity: Resolved identity dictionary with name, role, description, profile_links
            
        Returns:
            List of search query strings
        """
        queries = []
        name = identity.get("name")
        role = identity.get("role")
        description = identity.get("description")
        
        if not name:
            return queries
        
        # Base query with name
        queries.append(name)
        
        # Query with name and role
        if role:
            queries.append(f"{name} {role}")
        
        # Query with name, role, and description keywords
        if role and description:
            # Extract first few words from description for query
            desc_words = description.split()[:5]
            if desc_words:
                desc_keywords = " ".join(desc_words)
                queries.append(f"{name} {role} {desc_keywords}")
        
        # Additional query with just name and description keywords
        if description and not role:
            desc_words = description.split()[:5]
            if desc_words:
                desc_keywords = " ".join(desc_words)
                queries.append(f"{name} {desc_keywords}")
        
        return queries
    
    def _normalize_chunk(self, snippet: str, source: str, title: str) -> dict:
        """
        Normalize a text chunk with source metadata.
        
        Args:
            snippet: Text content
            source: Source URL
            title: Page title
            
        Returns:
            Normalized chunk dictionary
        """
        # Normalize whitespace
        content = " ".join(snippet.split())
        content = content.strip()
        
        return {
            "content": content,
            "source": source,
            "title": title
        }
    
    def harvest(self, identity: dict) -> dict:
        """
        Harvest data related to the given identity.
        
        Args:
            identity: Resolved identity dictionary from IdentityResolver
            
        Returns:
            Dictionary with:
            - chunks: list of text chunks with content, source, title
            - queries_used: list of queries that were executed
            - total_chunks: int count of collected chunks
            
        Raises:
            requests.RequestException: If search service fails
        """
        queries = self._build_queries(identity)
        
        if not queries:
            return {
                "chunks": [],
                "queries_used": [],
                "total_chunks": 0
            }
        
        all_chunks = []
        queries_used = []
        seen_sources = set()
        
        for query in queries:
            try:
                results = self.search_service.search(query)
                queries_used.append(query)
                
                for result in results:
                    source = result.get("source", "")
                    snippet = result.get("snippet", "")
                    title = result.get("title", "")
                    
                    # Skip empty snippets
                    if not snippet:
                        continue
                    
                    # Deduplicate by source URL
                    if source in seen_sources:
                        continue
                    seen_sources.add(source)
                    
                    chunk = self._normalize_chunk(snippet, source, title)
                    all_chunks.append(chunk)
                    
            except Exception:
                # Continue with other queries if one fails
                continue
        
        return {
            "chunks": all_chunks,
            "queries_used": queries_used,
            "total_chunks": len(all_chunks)
        }
