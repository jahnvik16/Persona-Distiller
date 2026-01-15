"""
Persona schemas for the Persona Distiller application.
"""

from typing import Optional
from pydantic import BaseModel, Field, field_validator


class Trait(BaseModel):
    """Schema for a persona trait."""
    
    score: float = Field(..., description="Trait score value")
    confidence: float = Field(..., description="Confidence in this trait from 0.0 to 1.0")
    
    @field_validator('confidence')
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        """Validate confidence is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise ValueError('confidence must be between 0.0 and 1.0')
        return v
    
    model_config = {
        "extra": "forbid"
    }


class Persona(BaseModel):
    """Schema for the final persona output - public API contract."""
    
    traits: dict[str, Trait] = Field(..., description="Traits keyed by name")
    global_confidence: float = Field(..., description="Overall confidence in the persona from 0.0 to 1.0")
    summary: str = Field(..., description="Concise persona summary")
    likes: Optional[list[str]] = Field(None, description="List of identified likes")
    dislikes: Optional[list[str]] = Field(None, description="List of identified dislikes")
    communication_style: Optional[str] = Field(None, description="Description of communication style")
    limitations: Optional[list[str]] = Field(None, description="List of known limitations")
    follow_up_requests: Optional[list[str]] = Field(None, description="Suggested follow-up questions or requests")
    
    @field_validator('global_confidence')
    @classmethod
    def validate_global_confidence(cls, v: float) -> float:
        """Validate global confidence is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise ValueError('global_confidence must be between 0.0 and 1.0')
        return v
    
    model_config = {
        "extra": "forbid"
    }
