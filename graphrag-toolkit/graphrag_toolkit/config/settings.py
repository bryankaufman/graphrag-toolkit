"""
Configuration Management System for GraphRAG Toolkit

Provides centralized configuration loading, validation, and management
with support for multiple configuration sources and templates.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, Union
import jsonschema
from copy import deepcopy

class ConfigManager:
    """
    Centralized configuration management for GraphRAG Toolkit.
    
    Supports loading from files, environment variables, and programmatic
    configuration with schema validation and template support.
    """
    
    def __init__(self, config_data: Optional[Dict[str, Any]] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_data (dict, optional): Initial configuration data
        """
        self._config = self._get_default_config()
        
        if config_data:
            self._merge_config(config_data)
        
        self._validate_config()
    
    @classmethod
    def from_file(cls, config_path: Union[str, Path]) -> 'ConfigManager':
        """
        Load configuration from JSON file.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Configured ConfigManager instance
        """
        config_path = Path(config_path)
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in configuration file: {e}")
        
        return cls(config_data)
    
    @classmethod
    def from_template(cls, template_name: str) -> 'ConfigManager':
        """
        Load configuration from built-in template.
        
        Args:
            template_name: Name of template ('default', 'medical', 'custom')
            
        Returns:
            Configured ConfigManager instance
        """
        template_path = cls._get_template_path(template_name)
        return cls.from_file(template_path)
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.
        
        Args:
            key_path: Dot-separated path to configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = self._config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key_path: str, value: Any) -> None:
        """
        Set configuration value using dot notation.
        
        Args:
            key_path: Dot-separated path to configuration key
            value: Value to set
        """
        keys = key_path.split('.')
        config = self._config
        
        # Navigate to parent of target key
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        
        # Set the final value
        config[keys[-1]] = value
        
        # Validate after change
        self._validate_config()
    
    def update(self, config_data: Dict[str, Any]) -> None:
        """
        Update configuration with new data.
        
        Args:
            config_data: Configuration data to merge
        """
        self._merge_config(config_data)
        self._validate_config()
    
    def save(self, output_path: Union[str, Path]) -> None:
        """
        Save current configuration to file.
        
        Args:
            output_path: Path to save configuration file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get configuration summary for display/logging.
        
        Returns:
            Summary of key configuration parameters
        """
        return {
            "project_name": self.get("project.name", "Unknown"),
            "version": self.get("project.version", "Unknown"),  
            "data_sources": list(self.get("data_sources", {}).keys()),
            "variance_strategies": self.get("variance_resolution.strategies", []),
            "sharing_enabled": bool(self.get("sharing.export_directory")),
            "auto_sync": self.get("sharing.auto_sync", False)
        }
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration structure."""
        return {
            "project": {
                "name": "GraphRAG Toolkit Project",
                "version": "1.0.0",
                "description": "GraphRAG integration with variance resolution"
            },
            "data_sources": {
                "entities_file": "data/entities.json",
                "relationships_file": "data/relationships.json", 
                "variance_mappings": "data/variance_mappings.json",
                "protocols_file": "data/protocols.json"
            },
            "variance_resolution": {
                "fuzzy_threshold": 60,
                "confidence_levels": {
                    "high": 85,
                    "medium": 60,
                    "low": 40
                },
                "strategies": ["exact_variance", "fuzzy_match", "entity_match", "semantic_components"]
            },
            "graphrag_settings": {
                "entity_deduplication": True,
                "relationship_validation": True,
                "export_format": "json",
                "sync_mode": "file_based"
            },
            "sharing": {
                "export_directory": "shared/exports",
                "import_directory": "shared/imports", 
                "auto_sync": False,
                "version_control": True
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file": None
            }
        }
    
    def _merge_config(self, new_config: Dict[str, Any]) -> None:
        """Recursively merge new configuration into existing config."""
        def deep_merge(base: dict, update: dict) -> dict:
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    deep_merge(base[key], value)
                else:
                    base[key] = value
            return base
        
        deep_merge(self._config, new_config)
    
    def _validate_config(self) -> None:
        """Validate configuration against schema."""
        schema_path = self._get_schema_path()
        
        if schema_path.exists():
            try:
                with open(schema_path, 'r', encoding='utf-8') as f:
                    schema = json.load(f)
                
                jsonschema.validate(self._config, schema)
            except jsonschema.ValidationError as e:
                raise ValueError(f"Configuration validation failed: {e.message}")
            except Exception:
                # If schema validation fails, continue with warning
                pass
    
    @staticmethod
    def _get_template_path(template_name: str) -> Path:
        """Get path to configuration template."""
        package_dir = Path(__file__).parent
        template_path = package_dir / "templates" / f"{template_name}.json"
        
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_name}")
        
        return template_path
    
    @staticmethod 
    def _get_schema_path() -> Path:
        """Get path to configuration schema."""
        package_dir = Path(__file__).parent
        return package_dir / "schemas" / "config_schema.json"

# Convenience functions for common configuration patterns
def load_config(config_path: Optional[Union[str, Path]] = None, 
                template: Optional[str] = None,
                **overrides) -> ConfigManager:
    """
    Load configuration with various options.
    
    Args:
        config_path: Path to configuration file
        template: Template name to use as base
        **overrides: Configuration overrides
        
    Returns:
        Configured ConfigManager instance
    """
    if config_path:
        config = ConfigManager.from_file(config_path)
    elif template:
        config = ConfigManager.from_template(template)
    else:
        config = ConfigManager()
    
    if overrides:
        config.update(overrides)
    
    return config