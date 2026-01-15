"""
Persona Synthesizer Agent - Synthesizes personas from extracted signals.
"""

from pathlib import Path
from typing import Optional
from backend.services.groq_client import GroqClient
from backend.schemas.persona import Persona


class PersonaSynthesizer:
    """Agent responsible for synthesizing personas from signals."""
    
    def __init__(self, groq_client: Optional[GroqClient] = None):
        """
        Initialize the Persona Synthesizer agent.
        
        Args:
            groq_client: GroqClient instance (creates new one if not provided)
        """
        self.groq_client = groq_client or GroqClient()
        self._load_prompt()
    
    def _load_prompt(self) -> None:
        """Load the persona synthesis prompt from file."""
        prompt_path = Path(__file__).parent.parent / "prompts" / "persona_synthesis.txt"
        with open(prompt_path, "r", encoding="utf-8") as f:
            self.system_prompt = f.read().strip()
    
    def _format_signals(self, signals: list[dict]) -> str:
        """
        Format signals for the LLM prompt.
        
        Args:
            signals: List of signal dictionaries with description, polarity, strength, source_text
            
        Returns:
            Formatted string for prompt
        """
        if not signals:
            return "No signals provided."
        
        formatted_parts = []
        for i, signal in enumerate(signals, 1):
            description = signal.get("description", "")
            polarity = signal.get("polarity", "neutral")
            strength = signal.get("strength", 0.0)
            source_text = signal.get("source_text", "")
            
            formatted_parts.append(
                f"--- Signal {i} ---\n"
                f"Description: {description}\n"
                f"Polarity: {polarity}\n"
                f"Strength: {strength}\n"
                f"Source Text: {source_text}\n"
            )
        
        return "\n".join(formatted_parts)
    
    def synthesize(self, signals: dict) -> dict:
        """
        Synthesize persona from extracted signals.
        
        Args:
            signals: Dictionary with 'signals' key containing list of signal dictionaries
                    Each signal should have: description, polarity, strength, source_text
                    
        Returns:
            Dictionary conforming to Persona schema with:
            - traits: dict of trait names to Trait objects (score, confidence)
            - global_confidence: float
            - summary: str
            - likes: Optional[list[str]]
            - dislikes: Optional[list[str]]
            - communication_style: Optional[str]
            - limitations: Optional[list[str]]
            - follow_up_requests: Optional[list[str]]
            
        Raises:
            ValueError: If LLM output doesn't match Persona schema
            requests.RequestException: If Groq API call fails
        """
        signal_list = signals.get("signals", [])
        
        if not signal_list:
            # Return minimal persona when no signals
            return {
                "traits": {},
                "global_confidence": 0.0,
                "summary": "No behavioral signals available to synthesize persona.",
                "likes": None,
                "dislikes": None,
                "communication_style": None,
                "limitations": ["No signals extracted from available data"],
                "follow_up_requests": ["Provide more information about the person"]
            }
        
        # Format signals for prompt
        signals_text = self._format_signals(signal_list)
        user_prompt = f"Convert the following behavioral signals into a structured persona profile:\n\n{signals_text}"
        
        # Call Groq API
        try:
            response = self.groq_client.generate_json(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt
            )
        except ValueError as e:
            raise ValueError(f"Failed to synthesize persona: {e}") from e
        
        # Validate against Persona schema
        try:
            validated_persona = Persona(**response)
        except Exception as e:
            raise ValueError(f"Persona synthesis output does not match schema: {e}\nResponse: {response}") from e
        
        # Convert to dictionary with proper serialization
        return validated_persona.model_dump()
