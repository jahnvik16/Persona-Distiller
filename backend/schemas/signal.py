"""
Signal schemas for the Persona Distiller application.
"""

from pydantic import BaseModel, Field, field_validator


class Signal(BaseModel):
    """Schema for a behavioral signal extracted from text."""
    
    description: str = Field(..., description="Description of the behavioral signal")
    polarity: str = Field(..., description="Polarity: 'positive', 'negative', or 'neutral'")
    strength: float = Field(..., description="Signal strength from 0.0 to 1.0")
    source_text: str = Field(..., description="Excerpt from source text that supports this signal")
    
    @field_validator('polarity')
    @classmethod
    def validate_polarity(cls, v: str) -> str:
        """Validate polarity is one of the allowed values."""
        if v not in ['positive', 'negative', 'neutral']:
            raise ValueError("polarity must be 'positive', 'negative', or 'neutral'")
        return v
    
    @field_validator('strength')
    @classmethod
    def validate_strength(cls, v: float) -> float:
        """Validate strength is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise ValueError('strength must be between 0.0 and 1.0')
        return v
    
    model_config = {
        "extra": "forbid"
    }


class SignalExtractionResult(BaseModel):
    """Schema for signal extraction output."""
    
    signals: list[Signal] = Field(..., description="List of extracted behavioral signals")
    
    model_config = {
        "extra": "forbid"
    }
