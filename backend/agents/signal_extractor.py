"""
Signal Extractor Agent - Extracts meaningful signals from harvested data.
"""

from pathlib import Path
from typing import Optional
from backend.services.groq_client import GroqClient
from backend.schemas.signal import SignalExtractionResult


class SignalExtractor:
    """Agent responsible for extracting signals from raw data."""
    
    def __init__(self, groq_client: Optional[GroqClient] = None):
        """
        Initialize the Signal Extractor agent.
        
        Args:
            groq_client: GroqClient instance (creates new one if not provided)
        """
        self.groq_client = groq_client or GroqClient()
        self._load_prompt()
    
    def _load_prompt(self) -> None:
        """Load the signal extraction prompt from file."""
        prompt_path = Path(__file__).parent.parent / "prompts" / "signal_extraction.txt"
        with open(prompt_path, "r", encoding="utf-8") as f:
            self.system_prompt = f.read().strip()
    
    def _format_chunks(self, chunks: list[dict]) -> str:
        """
        Format text chunks for the LLM prompt.
        
        Args:
            chunks: List of chunks with content, source, title
            
        Returns:
            Formatted string for prompt
        """
        formatted_parts = []
        for i, chunk in enumerate(chunks, 1):
            title = chunk.get("title", "Unknown")
            source = chunk.get("source", "Unknown")
            content = chunk.get("content", "")
            
            formatted_parts.append(
                f"--- Chunk {i} ---\n"
                f"Source: {source}\n"
                f"Title: {title}\n"
                f"Content: {content}\n"
            )
        
        return "\n".join(formatted_parts)
    
    def extract(self, data: dict) -> dict:
        """
        Extract signals from harvested data.
        
        Args:
            data: Dictionary with 'chunks' key containing list of text chunks
                  Each chunk should have: content, source, title
                  
        Returns:
            Dictionary with:
            - signals: list of signal dictionaries with description, polarity, strength, source_text
            - total_signals: int count of extracted signals
            
        Raises:
            ValueError: If LLM output doesn't match schema
            requests.RequestException: If Groq API call fails
        """
        chunks = data.get("chunks", [])
        
        if not chunks:
            return {
                "signals": [],
                "total_signals": 0
            }
        
        # Format chunks for prompt
        chunks_text = self._format_chunks(chunks)
        user_prompt = f"Extract behavioral signals from the following text chunks:\n\n{chunks_text}"
        
        # Call Groq API
        try:
            response = self.groq_client.generate_json(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt
            )
        except ValueError as e:
            raise ValueError(f"Failed to extract signals: {e}") from e
        
        # Validate against schema
        try:
            validated_result = SignalExtractionResult(**response)
        except Exception as e:
            raise ValueError(f"Signal extraction output does not match schema: {e}\nResponse: {response}") from e
        
        signals = [signal.model_dump() for signal in validated_result.signals]
        
        return {
            "signals": signals,
            "total_signals": len(signals)
        }
