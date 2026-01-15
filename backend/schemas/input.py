"""
Input schemas for the Persona Distiller application.
"""

from typing import Optional
from pydantic import BaseModel, HttpUrl


class PersonaInput(BaseModel):
    """Schema for persona distillation input."""
    
    name: Optional[str] = None
    role: Optional[str] = None
    description: Optional[str] = None
    profile_links: Optional[list[HttpUrl]] = None
    
    model_config = {
        "extra": "forbid"
    }
