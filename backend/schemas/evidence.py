"""
Evidence schemas for the Persona Distiller application.
"""

from typing import Optional
from pydantic import BaseModel, Field, field_validator


class Evidence(BaseModel):
    """Schema for a single evidence item."""
    
    source: str = Field(..., description="Source identifier for traceability")
    content: str = Field(..., description="Evidence content")
    relevance_score: float = Field(..., description="Relevance score from 0.0 to 1.0")
    trait: Optional[str] = Field(None, description="Trait category for grouping evidence")
    
    @field_validator('relevance_score')
    @classmethod
    def validate_relevance_score(cls, v: float) -> float:
        """Validate relevance score is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise ValueError('relevance_score must be between 0.0 and 1.0')
        return v
    
    model_config = {
        "extra": "forbid"
    }


class EvidenceGroup(BaseModel):
    """Schema for evidence grouped by trait."""
    
    trait: str = Field(..., description="Trait category name")
    evidences: list[Evidence] = Field(..., description="List of evidence items for this trait")
    
    model_config = {
        "extra": "forbid"
    }


class EvidenceCollection(BaseModel):
    """Schema for a collection of evidence items."""
    
    evidences: list[Evidence] = Field(..., description="List of all evidence items")
    
    model_config = {
        "extra": "forbid"
    }
