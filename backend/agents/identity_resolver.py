"""
Identity Resolver Agent - Resolves and validates user identity information.
"""

from typing import Optional
from backend.schemas.input import PersonaInput


class IdentityResolver:
    """Agent responsible for resolving user identity from input data."""
    
    def __init__(self):
        """Initialize the Identity Resolver agent."""
        pass
    
    def _normalize_string(self, value: Optional[str]) -> Optional[str]:
        """Normalize string by stripping whitespace."""
        if value is None:
            return None
        normalized = value.strip()
        return normalized if normalized else None
    
    def _normalize_identity(self, input_data: PersonaInput) -> dict:
        """Normalize and clean identity fields."""
        return {
            "name": self._normalize_string(input_data.name),
            "role": self._normalize_string(input_data.role),
            "description": self._normalize_string(input_data.description),
            "profile_links": [str(link) for link in input_data.profile_links] if input_data.profile_links else None
        }
    
    def _calculate_ambiguity_score(self, normalized: dict) -> float:
        """
        Calculate ambiguity score based on missing information.
        
        Returns a float between 0.0 (no ambiguity) and 1.0 (high ambiguity).
        """
        missing_fields = 0
        total_fields = 4
        
        if not normalized["name"]:
            missing_fields += 1
        if not normalized["role"]:
            missing_fields += 1
        if not normalized["description"]:
            missing_fields += 1
        if not normalized["profile_links"]:
            missing_fields += 1
        
        # Base ambiguity from missing fields
        base_ambiguity = missing_fields / total_fields
        
        # Additional ambiguity if we have no identifying information
        has_identifier = bool(normalized["name"] or normalized["profile_links"])
        if not has_identifier:
            return 1.0
        
        # If we only have partial info (name but no other context), increase ambiguity
        if normalized["name"] and not any([normalized["role"], normalized["description"], normalized["profile_links"]]):
            base_ambiguity = max(base_ambiguity, 0.6)
        
        return min(base_ambiguity, 1.0)
    
    def _can_proceed(self, normalized: dict) -> tuple[bool, Optional[str]]:
        """
        Determine if enough information exists to proceed.
        
        Returns:
            Tuple of (can_proceed, reason_if_blocked)
        """
        has_name = bool(normalized["name"])
        has_profile_links = bool(normalized["profile_links"])
        
        if not has_name and not has_profile_links:
            return False, "Missing required identifier: must provide either name or profile_links"
        
        return True, None
    
    def resolve(self, input_data: PersonaInput) -> dict:
        """
        Resolve identity from input data.
        
        Args:
            input_data: PersonaInput containing identity information
            
        Returns:
            Dictionary with:
            - can_proceed: bool indicating if processing can continue
            - resolved_identity: dict with normalized identity fields
            - ambiguity_score: float between 0.0 and 1.0
            - reason: Optional[str] explaining why processing is blocked (if applicable)
        """
        normalized = self._normalize_identity(input_data)
        ambiguity_score = self._calculate_ambiguity_score(normalized)
        can_proceed, reason = self._can_proceed(normalized)
        
        return {
            "can_proceed": can_proceed,
            "resolved_identity": normalized,
            "ambiguity_score": ambiguity_score,
            "reason": reason
        }
