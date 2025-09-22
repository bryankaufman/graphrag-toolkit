"""
Query Engine for GraphRAG Toolkit

Provides high-level query interface combining variance resolution
with entity and relationship data.
"""

from typing import Dict, List, Any, Optional

class QueryEngine:
    """
    High-level query engine combining variance resolution and entity data.
    
    Orchestrates multiple search strategies to provide comprehensive
    query results with confidence scoring.
    """
    
    def __init__(self, config_manager, variance_resolver, entity_manager):
        """Initialize query engine with dependencies."""
        self.config = config_manager
        self.variance_resolver = variance_resolver
        self.entity_manager = entity_manager
    
    def search(self, query: str, max_results: int = 10, strategy: str = "auto") -> List[Dict[str, Any]]:
        """
        Execute search query using specified strategy.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            strategy: Search strategy ("auto", "exact", "fuzzy", "semantic")
            
        Returns:
            List of search results with confidence scores
        """
        if strategy == "auto" or strategy not in ["exact", "fuzzy", "semantic"]:
            # Use variance resolver with all strategies
            return self.variance_resolver.resolve_query(query, max_results)
        else:
            # Use specific strategy
            strategies_map = {
                "exact": ["exact_variance"],
                "fuzzy": ["fuzzy_match"],
                "semantic": ["semantic_components"]
            }
            
            # Temporarily override strategies
            original_strategies = self.variance_resolver.strategies
            self.variance_resolver.strategies = strategies_map.get(strategy, original_strategies)
            
            try:
                results = self.variance_resolver.resolve_query(query, max_results)
                return results
            finally:
                # Restore original strategies
                self.variance_resolver.strategies = original_strategies