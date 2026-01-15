"""
Groq API client service.
"""

import json
from typing import Optional
import requests
from backend.config import Config


class GroqClient:
    """Client for interacting with Groq API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Groq client.
        
        Args:
            api_key: Groq API key (defaults to Config.GROQ_API_KEY)
        """
        self.api_key = api_key or Config.GROQ_API_KEY
        if not self.api_key:
            raise ValueError("GROQ_API_KEY must be provided")
        
        self.model = Config.GROQ_MODEL
        self.base_url = Config.GROQ_BASE_URL
        self.temperature = 0.1
    
    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> dict:
        """
        Generate JSON response from Groq API.
        
        Args:
            system_prompt: System prompt for the model
            user_prompt: User prompt for the model
            
        Returns:
            Parsed JSON response as dictionary
            
        Raises:
            ValueError: If API key is missing
            requests.RequestException: If API request fails
            json.JSONDecodeError: If response is not valid JSON
        """
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": self.temperature,
            "response_format": {"type": "json_object"}
        }
        
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        response_data = response.json()
        content = response_data["choices"][0]["message"]["content"]
        
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON response from Groq API: {e}\nContent: {content}") from e
