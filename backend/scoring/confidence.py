"""
Confidence scoring module for persona distillation.
"""


class ConfidenceScorer:
    """Calculates confidence scores for persona attributes using deterministic logic."""
    
    def __init__(self):
        """Initialize the Confidence Scorer."""
        pass
    
    def _clamp(self, value: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
        """Clamp value between min and max."""
        return max(min_val, min(max_val, value))
    
    def _source_coverage_score(self, trait_signals: list[dict], all_chunks: list[dict]) -> float:
        """
        Calculate source coverage score for a trait.
        
        Formula: unique_sources_for_trait / max(unique_sources_total, 1)
        More unique sources supporting a trait = higher confidence.
        
        Args:
            trait_signals: List of signals related to this trait
            all_chunks: All harvested text chunks with source information
            
        Returns:
            Source coverage score (0.0 to 1.0)
        """
        if not trait_signals or not all_chunks:
            return 0.0
        
        # Extract unique sources from signals (from source_text or infer from chunks)
        # For simplicity, we'll use the number of distinct signals as a proxy
        # In a full implementation, we'd track source URLs from chunks
        unique_signal_count = len(set(sig.get("source_text", "") for sig in trait_signals))
        total_unique_sources = len(set(chunk.get("source", "") for chunk in all_chunks))
        
        if total_unique_sources == 0:
            return 0.0
        
        # Coverage increases with more unique sources, but with diminishing returns
        coverage_ratio = unique_signal_count / max(total_unique_sources, 1)
        
        # Apply square root for diminishing returns (more sources help, but less linearly)
        return self._clamp(coverage_ratio ** 0.5)
    
    def _signal_agreement_score(self, trait_signals: list[dict]) -> float:
        """
        Calculate signal agreement score for a trait.
        
        Formula: Based on consistency of signal polarities and strengths.
        More consistent signals = higher confidence.
        
        Args:
            trait_signals: List of signals related to this trait
            
        Returns:
            Signal agreement score (0.0 to 1.0)
        """
        if not trait_signals or len(trait_signals) < 2:
            # Single signal or no signals = moderate agreement
            return 0.5 if trait_signals else 0.0
        
        # Extract polarities and strengths
        polarities = [sig.get("polarity", "neutral") for sig in trait_signals]
        strengths = [sig.get("strength", 0.0) for sig in trait_signals]
        
        # Calculate polarity consistency
        positive_count = sum(1 for p in polarities if p == "positive")
        negative_count = sum(1 for p in polarities if p == "negative")
        neutral_count = sum(1 for p in polarities if p == "neutral")
        
        total = len(polarities)
        max_agreement = max(positive_count, negative_count, neutral_count) / total
        
        # Calculate strength consistency (lower variance = higher agreement)
        if strengths:
            avg_strength = sum(strengths) / len(strengths)
            variance = sum((s - avg_strength) ** 2 for s in strengths) / len(strengths)
            # Normalize variance (0 to 1, where 0 = perfect agreement)
            strength_consistency = 1.0 - min(variance, 1.0)
        else:
            strength_consistency = 0.5
        
        # Combine polarity and strength agreement
        agreement = (max_agreement * 0.7 + strength_consistency * 0.3)
        
        return self._clamp(agreement)
    
    def _recency_score(self, trait_signals: list[dict]) -> float:
        """
        Calculate recency score for a trait.
        
        Formula: Based on signal strength as a proxy for recency/clarity.
        Stronger signals = more recent/clear evidence.
        
        Args:
            trait_signals: List of signals related to this trait
            
        Returns:
            Recency score (0.0 to 1.0)
        """
        if not trait_signals:
            return 0.0
        
        strengths = [sig.get("strength", 0.0) for sig in trait_signals]
        avg_strength = sum(strengths) / len(strengths)
        
        # Use average signal strength as recency proxy
        return self._clamp(avg_strength)
    
    def _compute_trait_confidence(
        self,
        trait_name: str,
        trait_score: float,
        signals: list[dict],
        all_chunks: list[dict],
        ambiguity_score: float
    ) -> float:
        """
        Compute confidence score for a single trait.
        
        Formula: weighted combination of:
        - source_coverage (30%)
        - signal_agreement (40%)
        - recency (20%)
        - ambiguity_penalty (10% reduction)
        
        Args:
            trait_name: Name of the trait
            trait_score: Score value for the trait
            signals: All extracted signals
            all_chunks: All harvested text chunks
            ambiguity_score: Ambiguity score from identity resolution (0.0 to 1.0)
            
        Returns:
            Trait confidence score (0.0 to 1.0)
        """
        # Filter signals that might relate to this trait
        # Simple heuristic: signals with similar keywords or all signals if we can't match
        # For now, use all signals as trait-related (in production, would use better matching)
        trait_signals = signals  # Simplified: use all signals
        
        source_coverage = self._source_coverage_score(trait_signals, all_chunks)
        signal_agreement = self._signal_agreement_score(trait_signals)
        recency = self._recency_score(trait_signals)
        
        # Combine factors with weights
        base_confidence = (
            source_coverage * 0.3 +
            signal_agreement * 0.4 +
            recency * 0.2
        )
        
        # Apply ambiguity penalty (higher ambiguity = lower confidence)
        ambiguity_penalty = 1.0 - (ambiguity_score * 0.1)
        
        confidence = base_confidence * ambiguity_penalty
        
        return self._clamp(confidence)
    
    def score_traits(
        self,
        traits: dict[str, dict],
        signals: list[dict],
        all_chunks: list[dict],
        ambiguity_score: float
    ) -> dict[str, float]:
        """
        Compute confidence scores for all traits.
        
        Args:
            traits: Dictionary of trait names to trait dicts with 'score' key
            signals: List of extracted signals
            all_chunks: List of harvested text chunks with source information
            ambiguity_score: Ambiguity score from identity resolution (0.0 to 1.0)
            
        Returns:
            Dictionary of trait names to confidence scores (0.0 to 1.0)
        """
        trait_confidences = {}
        
        for trait_name, trait_data in traits.items():
            trait_score = trait_data.get("score", 0.0)
            confidence = self._compute_trait_confidence(
                trait_name=trait_name,
                trait_score=trait_score,
                signals=signals,
                all_chunks=all_chunks,
                ambiguity_score=ambiguity_score
            )
            trait_confidences[trait_name] = confidence
        
        return trait_confidences
    
    def score_global(
        self,
        trait_confidences: dict[str, float],
        all_chunks: list[dict],
        ambiguity_score: float
    ) -> float:
        """
        Compute global confidence score for the entire persona.
        
        Formula: weighted combination of:
        - average_trait_confidence (60%)
        - overall_source_coverage (30%)
        - ambiguity_penalty (10% reduction)
        
        Args:
            trait_confidences: Dictionary of trait names to confidence scores
            all_chunks: List of harvested text chunks
            ambiguity_score: Ambiguity score from identity resolution (0.0 to 1.0)
            
        Returns:
            Global confidence score (0.0 to 1.0)
        """
        if not trait_confidences:
            return 0.0
        
        # Average trait confidence
        avg_trait_confidence = sum(trait_confidences.values()) / len(trait_confidences)
        
        # Overall source coverage (more sources = higher confidence)
        unique_sources = len(set(chunk.get("source", "") for chunk in all_chunks))
        # Normalize: 1 source = 0.3, 3+ sources = 1.0 (with diminishing returns)
        source_coverage = min(1.0, 0.3 + (unique_sources - 1) * 0.35) if unique_sources > 0 else 0.0
        
        # Combine factors
        base_confidence = (
            avg_trait_confidence * 0.6 +
            source_coverage * 0.3
        )
        
        # Apply ambiguity penalty
        ambiguity_penalty = 1.0 - (ambiguity_score * 0.1)
        
        global_confidence = base_confidence * ambiguity_penalty
        
        return self._clamp(global_confidence)
