"""
Search service for data harvesting.
"""

import re
from typing import Optional
import requests
from backend.config import Config


class SearchService:
    """Service for performing searches using Tavily API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Search Service.
        
        Args:
            api_key: Tavily API key (defaults to Config.TAVILY_API_KEY)
        """
        self.api_key = api_key or Config.TAVILY_API_KEY
        if not self.api_key:
            raise ValueError("TAVILY_API_KEY must be provided")
        
        self.base_url = "https://api.tavily.com"
        self.max_results = 5
    
    def _strip_html(self, text: str) -> str:
        """Strip HTML tags and clean up whitespace."""
        if not text:
            return ""
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Decode common HTML entities
        text = text.replace('&nbsp;', ' ')
        text = text.replace('&amp;', '&')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        text = text.replace('&quot;', '"')
        text = text.replace('&#39;', "'")
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
    
    def _clean_snippet(self, content: str) -> str:
        """Clean text snippet by removing boilerplate and normalizing."""
        if not content:
            return ""
        
        # Strip HTML first
        cleaned = self._strip_html(content)
        
        # Remove common boilerplate patterns
        boilerplate_patterns = [
            r'^(Cookie|Privacy|Terms|Subscribe|Sign up|Sign in).*',
            r'Skip to.*',
            r'Menu.*',
            r'Navigation.*',
        ]
        
        lines = cleaned.split('\n')
        filtered_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Skip lines that match boilerplate patterns
            if any(re.match(pattern, line, re.IGNORECASE) for pattern in boilerplate_patterns):
                continue
            filtered_lines.append(line)
        
        cleaned = ' '.join(filtered_lines)
        
        # Limit snippet length
        if len(cleaned) > 500:
            cleaned = cleaned[:500].rsplit(' ', 1)[0] + '...'
        
        return cleaned
    
    def search(self, query: str) -> list[dict]:
        """
        Perform a search query using Tavily API.
        
        Args:
            query: Search query string
            
        Returns:
            List of search results with keys:
            - title: str
            - url: str
            - snippet: str (cleaned text content)
            - source: str (source identifier)
            
        Raises:
            ValueError: If API key is missing
            requests.RequestException: If API request fails
        """
        if not query or not query.strip():
            return []
        
        url = f"{self.base_url}/search"
        payload = {
            "api_key": self.api_key,
            "query": query.strip(),
            "max_results": self.max_results,
            "include_answer": False,
            "include_raw_content": False
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as e:
            raise requests.RequestException(f"Tavily API request failed: {e}") from e
        
        results = []
        for item in data.get("results", []):
            title = self._strip_html(item.get("title", ""))
            url = item.get("url", "")
            content = item.get("content", "")
            snippet = self._clean_snippet(content)
            
            if not snippet:
                continue
            
            results.append({
                "title": title,
                "url": url,
                "snippet": snippet,
                "source": url  # Use URL as source identifier
            })
        
        return results
