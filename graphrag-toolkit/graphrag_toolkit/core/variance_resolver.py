"""
Variance Resolution Engine for GraphRAG Toolkit

Provides intelligent protocol name resolution using multiple strategies
including exact matching, fuzzy matching, and semantic analysis.
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from fuzzywuzzy import fuzz
from pathlib import Path

class VarianceResolver:
    """
    Multi-strategy variance resolution engine.
    
    Resolves protocol names using exact variance mappings, fuzzy matching,
    and semantic component analysis to find the best matches with confidence scoring.
    """
    
    def __init__(self, config_manager):
        """
        Initialize variance resolver with configuration.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.variance_mappings = {}
        self.fuzzy_threshold = config_manager.get("variance_resolution.fuzzy_threshold", 60)
        self.confidence_levels = config_manager.get("variance_resolution.confidence_levels", {
            "high": 85, "medium": 60, "low": 40
        })
        self.strategies = config_manager.get("variance_resolution.strategies", [
            "exact_variance", "fuzzy_match", "entity_match", "semantic_components"
        ])
        
        self._load_variance_mappings()
    
    def resolve_query(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Resolve a query using all available strategies.
        
        Args:
            query: Query string to resolve
            max_results: Maximum number of results to return
            
        Returns:
            List of matches with confidence scores and metadata
        """
        all_matches = []
        
        # Apply each strategy
        for strategy in self.strategies:
            if strategy == "exact_variance":
                matches = self._exact_variance_match(query)
            elif strategy == "fuzzy_match":
                matches = self._fuzzy_match(query)
            elif strategy == "entity_match":
                matches = self._entity_match(query)
            elif strategy == "semantic_components":
                matches = self._semantic_component_match(query)
            else:
                continue
            
            # Tag matches with strategy and add to results
            for match in matches:
                match["strategy"] = strategy
                all_matches.append(match)
        
        # Deduplicate and sort by confidence
        deduplicated = self._deduplicate_matches(all_matches)
        sorted_matches = sorted(deduplicated, key=lambda x: x["confidence"], reverse=True)
        
        return sorted_matches[:max_results]
    
    def _exact_variance_match(self, query: str) -> List[Dict[str, Any]]:
        """Find exact matches in variance mappings."""
        matches = []
        query_lower = query.lower().strip()
        
        for cluster_id, cluster_data in self.variance_mappings.items():
            canonical_name = cluster_data.get("canonical_name", "")
            variants = cluster_data.get("variants", [])
            
            # Check canonical name
            if query_lower == canonical_name.lower():
                matches.append({
                    "match": canonical_name,
                    "confidence": 100,
                    "match_type": "exact_canonical",
                    "cluster_id": cluster_id,
                    "variants": variants
                })
            
            # Check variants
            for variant in variants:
                if query_lower == variant.lower():
                    matches.append({
                        "match": canonical_name,
                        "confidence": 95,
                        "match_type": "exact_variant",
                        "cluster_id": cluster_id,
                        "matched_variant": variant,
                        "variants": variants
                    })
        
        return matches
    
    def _fuzzy_match(self, query: str) -> List[Dict[str, Any]]:
        """Find fuzzy matches using string similarity."""
        matches = []
        
        for cluster_id, cluster_data in self.variance_mappings.items():
            canonical_name = cluster_data.get("canonical_name", "")
            variants = cluster_data.get("variants", [])
            
            # Check canonical name fuzzy match
            canonical_score = fuzz.token_sort_ratio(query.lower(), canonical_name.lower())
            if canonical_score >= self.fuzzy_threshold:
                matches.append({
                    "match": canonical_name,
                    "confidence": canonical_score,
                    "match_type": "fuzzy_canonical", 
                    "cluster_id": cluster_id,
                    "variants": variants
                })
            
            # Check variant fuzzy matches
            for variant in variants:
                variant_score = fuzz.token_sort_ratio(query.lower(), variant.lower())
                if variant_score >= self.fuzzy_threshold:
                    matches.append({
                        "match": canonical_name,
                        "confidence": variant_score,
                        "match_type": "fuzzy_variant",
                        "cluster_id": cluster_id,
                        "matched_variant": variant,
                        "variants": variants
                    })
        
        return matches
    
    def _entity_match(self, query: str) -> List[Dict[str, Any]]:
        """Match against entity names (placeholder for entity integration)."""
        # This would integrate with EntityManager in full implementation
        matches = []
        
        # For now, return empty - will be implemented when EntityManager is integrated
        return matches
    
    def _semantic_component_match(self, query: str) -> List[Dict[str, Any]]:
        """Match based on semantic components like anatomy, procedure type."""
        matches = []
        query_words = set(word.lower() for word in query.split())
        
        for cluster_id, cluster_data in self.variance_mappings.items():
            canonical_name = cluster_data.get("canonical_name", "")
            variants = cluster_data.get("variants", [])
            
            # Combine all text for semantic analysis
            all_text = f"{canonical_name} {' '.join(variants)}".lower()
            text_words = set(word.lower() for word in all_text.split())
            
            # Calculate word overlap
            common_words = query_words.intersection(text_words)
            if common_words:
                overlap_ratio = len(common_words) / max(len(query_words), len(text_words))
                confidence = min(overlap_ratio * 100, 85)  # Cap at 85 for semantic
                
                if confidence >= self.confidence_levels["low"]:
                    matches.append({
                        "match": canonical_name,
                        "confidence": confidence,
                        "match_type": "semantic_components",
                        "cluster_id": cluster_id,
                        "common_words": list(common_words),
                        "variants": variants
                    })
        
        return matches
    
    def _deduplicate_matches(self, matches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate matches, keeping the highest confidence."""
        seen_matches = {}
        
        for match in matches:
            key = (match.get("cluster_id", ""), match.get("match", ""))
            
            if key not in seen_matches or match["confidence"] > seen_matches[key]["confidence"]:
                seen_matches[key] = match
        
        return list(seen_matches.values())
    
    def get_confidence_level(self, confidence: float) -> str:
        """Get confidence level category (high/medium/low)."""
        if confidence >= self.confidence_levels["high"]:
            return "high"
        elif confidence >= self.confidence_levels["medium"]:
            return "medium"
        else:
            return "low"
    
    def get_variance_mappings(self) -> Dict[str, Any]:
        """Get all variance mappings."""
        return self.variance_mappings
    
    def add_variance_mapping(self, cluster_id: str, canonical_name: str, variants: List[str]) -> None:
        """Add new variance mapping."""
        self.variance_mappings[cluster_id] = {
            "canonical_name": canonical_name,
            "variants": variants
        }
    
    def _load_variance_mappings(self) -> None:
        """Load variance mappings from configured data source."""
        variance_file = self.config.get("data_sources.variance_mappings")
        
        if not variance_file:
            return
        
        variance_path = Path(variance_file)
        
        # Check if path is relative, make it relative to current working directory
        if not variance_path.is_absolute():
            variance_path = Path.cwd() / variance_path
        
        if variance_path.exists():
            try:
                with open(variance_path, 'r', encoding='utf-8') as f:
                    self.variance_mappings = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load variance mappings from {variance_path}: {e}")
                self.variance_mappings = {}
        else:
            print(f"Warning: Variance mappings file not found: {variance_path}")
            self.variance_mappings = {}
    
    def save_variance_mappings(self, output_path: Optional[str] = None) -> None:
        """Save variance mappings to file."""
        if output_path is None:
            output_path = self.config.get("data_sources.variance_mappings", "variance_mappings.json")
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.variance_mappings, f, indent=2, ensure_ascii=False)