"""
GraphRAG Toolkit - Modular Variance Resolution and GraphRAG Integration

A comprehensive toolkit for building intelligent protocol discovery systems
with variance-aware matching and GraphRAG integration capabilities.
"""

__version__ = "1.0.0"
__author__ = "Bryan Kaufman"
__email__ = "bryankaufman@mac.com"

from .core.variance_resolver import VarianceResolver
from .core.graphrag_connector import GraphRAGConnector  
from .core.entity_manager import EntityManager
from .core.query_engine import QueryEngine
from .io.exporters import GraphRAGExporter
from .io.importers import GraphRAGImporter
from .config.settings import ConfigManager

# Main toolkit class for easy access
class GraphRAGToolkit:
    """
    Main interface for the GraphRAG Toolkit.
    
    Provides high-level access to all toolkit functionality including
    variance resolution, GraphRAG integration, and file-based sharing.
    """
    
    def __init__(self, config_path=None, **config_overrides):
        """
        Initialize the toolkit with configuration.
        
        Args:
            config_path (str, optional): Path to configuration file
            **config_overrides: Configuration parameters to override
        """
        self.config = ConfigManager.from_file(config_path) if config_path else ConfigManager()
        
        # Apply any overrides
        for key, value in config_overrides.items():
            self.config.set(key, value)
        
        # Initialize core components
        self.variance_resolver = VarianceResolver(self.config)
        self.entity_manager = EntityManager(self.config)
        self.query_engine = QueryEngine(self.config, self.variance_resolver, self.entity_manager)
        self.graphrag_connector = GraphRAGConnector(self.config, self.entity_manager)
        
        # Initialize I/O components
        self.exporter = GraphRAGExporter(self.config)
        self.importer = GraphRAGImporter(self.config)
    
    @classmethod
    def from_config(cls, config_path, **overrides):
        """Create toolkit instance from configuration file."""
        return cls(config_path=config_path, **overrides)
    
    def query(self, query_text, max_results=10, strategy="auto"):
        """
        Query the system for matching protocols.
        
        Args:
            query_text (str): Search query
            max_results (int): Maximum number of results to return
            strategy (str): Query strategy ("auto", "exact", "fuzzy", "semantic")
            
        Returns:
            List of matching results with confidence scores
        """
        return self.query_engine.search(query_text, max_results=max_results, strategy=strategy)
    
    def export(self, output_path, include_metadata=True, compress=True):
        """
        Export GraphRAG data for sharing.
        
        Args:
            output_path (str): Path for export file/directory
            include_metadata (bool): Include metadata and validation reports
            compress (bool): Create compressed archive
            
        Returns:
            Export summary with file paths and statistics
        """
        return self.exporter.export_all(output_path, include_metadata=include_metadata, compress=compress)
    
    def import_data(self, source_path, merge_mode="smart"):
        """
        Import GraphRAG data from external source.
        
        Args:
            source_path (str): Path to import file/directory
            merge_mode (str): Merge strategy ("smart", "replace", "append")
            
        Returns:
            Import summary with statistics and conflicts resolved
        """
        return self.importer.import_all(source_path, merge_mode=merge_mode)
    
    def validate(self):
        """
        Validate current GraphRAG data integrity.
        
        Returns:
            Validation report with issues and recommendations
        """
        from .io.validators import DataValidator
        validator = DataValidator(self.config)
        return validator.validate_all(self.entity_manager.get_entities(), 
                                    self.entity_manager.get_relationships())
    
    def get_stats(self):
        """
        Get system statistics and performance metrics.
        
        Returns:
            Dictionary with entity counts, relationship counts, and performance data
        """
        return {
            "entities": len(self.entity_manager.get_entities()),
            "relationships": len(self.entity_manager.get_relationships()),
            "variance_clusters": len(self.variance_resolver.get_variance_mappings()),
            "version": __version__,
            "config": self.config.get_summary()
        }

# Convenience imports for common usage patterns
__all__ = [
    "GraphRAGToolkit",
    "VarianceResolver", 
    "GraphRAGConnector",
    "EntityManager",
    "QueryEngine",
    "GraphRAGExporter",
    "GraphRAGImporter",
    "ConfigManager",
    "__version__"
]