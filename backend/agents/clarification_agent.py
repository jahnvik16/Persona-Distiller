"""
Clarification Agent - Handles clarification requests and user interactions.
"""

from pathlib import Path
from typing import Optional
from backend.services.groq_client import GroqClient


class ClarificationAgent:
    """Agent responsible for handling clarification requests."""
    
    def __init__(self, groq_client: Optional[GroqClient] = None):
        """
        Initialize the Clarification Agent.
        
        Args:
            groq_client: GroqClient instance (creates new one if not provided)
        """
        self.groq_client = groq_client or GroqClient()
        self._load_prompt()
    
    def _load_prompt(self) -> None:
        """Load the clarification prompt from file."""
        prompt_path = Path(__file__).parent.parent / "prompts" / "clarification.txt"
        with open(prompt_path, "r", encoding="utf-8") as f:
            self.system_prompt = f.read().strip()
    
    def clarify(self, context: dict) -> dict:
        """
        Generate clarification questions based on context.
        
        Args:
            context: Current context requiring clarification (ambiguity reason, partial identity)
            
        Returns:
            Dictionary with questions and suggestions
            
        Raises:
            ValueError: If LLM output is invalid
        """
        user_prompt = f"Context: {context}"
        
        try:
            return self.groq_client.generate_json(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt
            )
        except Exception as e:
            # Fallback in case of error
            return {
                "questions": ["Could you provide more specific details?"],
                "suggestions": ["Try adding a role or organization name"],
                "error": str(e)
            }
