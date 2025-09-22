"""
GraphRAG Export System for File-Based Sharing

Provides comprehensive export functionality for GraphRAG data packages
including entities, relationships, metadata, and validation reports.
"""

import json
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import tempfile
import shutil

class GraphRAGExporter:
    """
    Comprehensive GraphRAG data export system.
    
    Creates portable data packages for team sharing with support for
    multiple formats, compression, and metadata inclusion.
    """
    
    def __init__(self, config_manager):
        """
        Initialize exporter with configuration.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.export_formats = config_manager.get("export_settings.formats", ["json"])
        self.include_metadata = config_manager.get("export_settings.include_metadata", True)
        self.compress_exports = config_manager.get("export_settings.compress_exports", True)
    
    def export_all(self, output_path: Union[str, Path], 
                   include_metadata: bool = True, 
                   compress: bool = True) -> Dict[str, Any]:
        """
        Export complete GraphRAG dataset.
        
        Args:
            output_path: Path for export file/directory
            include_metadata: Include metadata and validation reports
            compress: Create compressed archive
            
        Returns:
            Export summary with file paths and statistics
        """
        output_path = Path(output_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if compress:
            # Create temporary directory for export files
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                export_files = self._create_export_files(temp_path, include_metadata)
                
                # Create compressed archive
                archive_name = f"graphrag-export-{timestamp}.zip"
                archive_path = output_path.parent / archive_name if output_path.suffix else output_path / archive_name
                
                archive_path.parent.mkdir(parents=True, exist_ok=True)
                
                with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for file_path in export_files["files"]:
                        arcname = file_path.name
                        zipf.write(file_path, arcname)
                
                return {
                    "export_type": "compressed",
                    "output_path": str(archive_path),
                    "files_exported": len(export_files["files"]),
                    "timestamp": timestamp,
                    "size_bytes": archive_path.stat().st_size,
                    "summary": export_files["summary"]
                }
        else:
            # Create directory export
            if output_path.suffix:
                output_path = output_path.with_suffix('')
            
            output_dir = output_path / f"graphrag-export-{timestamp}"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            export_files = self._create_export_files(output_dir, include_metadata)
            
            return {
                "export_type": "directory",
                "output_path": str(output_dir),
                "files_exported": len(export_files["files"]),
                "timestamp": timestamp,
                "summary": export_files["summary"]
            }
    
    def _create_export_files(self, export_dir: Path, include_metadata: bool) -> Dict[str, Any]:
        """Create all export files in the specified directory."""
        exported_files = []
        summary = {
            "entities_count": 0,
            "relationships_count": 0,
            "variance_clusters": 0,
            "export_timestamp": datetime.now().isoformat()
        }
        
        # Export entities
        entities_file = export_dir / "entities.json"
        entities_data = self._load_json_file(self.config.get("data_sources.entities_file", ""))
        if entities_data:
            with open(entities_file, 'w', encoding='utf-8') as f:
                json.dump(entities_data, f, indent=2, ensure_ascii=False)
            exported_files.append(entities_file)
            summary["entities_count"] = len(entities_data)
        
        # Export relationships
        relationships_file = export_dir / "relationships.json"
        relationships_data = self._load_json_file(self.config.get("data_sources.relationships_file", ""))
        if relationships_data:
            with open(relationships_file, 'w', encoding='utf-8') as f:
                json.dump(relationships_data, f, indent=2, ensure_ascii=False)
            exported_files.append(relationships_file)
            summary["relationships_count"] = len(relationships_data)
        
        # Export variance mappings
        variance_file = export_dir / "variance_mappings.json"
        variance_data = self._load_json_file(self.config.get("data_sources.variance_mappings", ""))
        if variance_data:
            with open(variance_file, 'w', encoding='utf-8') as f:
                json.dump(variance_data, f, indent=2, ensure_ascii=False)
            exported_files.append(variance_file)
            summary["variance_clusters"] = len(variance_data)
        
        # Export protocols (if configured)
        protocols_file_config = self.config.get("data_sources.protocols_file")
        if protocols_file_config:
            protocols_file = export_dir / "protocols.json"
            protocols_data = self._load_json_file(protocols_file_config)
            if protocols_data:
                with open(protocols_file, 'w', encoding='utf-8') as f:
                    json.dump(protocols_data, f, indent=2, ensure_ascii=False)
                exported_files.append(protocols_file)
        
        # Export configuration snapshot
        config_file = export_dir / "config.json"
        config_snapshot = {
            "project": self.config.get("project", {}),
            "variance_resolution": self.config.get("variance_resolution", {}),
            "graphrag_settings": self.config.get("graphrag_settings", {}),
            "export_metadata": {
                "exported_at": datetime.now().isoformat(),
                "toolkit_version": "1.0.0"
            }
        }
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config_snapshot, f, indent=2, ensure_ascii=False)
        exported_files.append(config_file)
        
        if include_metadata:
            # Export metadata
            metadata_file = export_dir / "metadata.json"
            metadata = {
                "export_info": {
                    "timestamp": datetime.now().isoformat(),
                    "toolkit_version": "1.0.0",
                    "project_name": self.config.get("project.name", "Unknown"),
                    "project_version": self.config.get("project.version", "Unknown")
                },
                "data_summary": summary,
                "files_included": [f.name for f in exported_files]
            }
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            exported_files.append(metadata_file)
            
            # Create changelog
            changelog_file = export_dir / "changelog.md"
            changelog_content = self._generate_changelog()
            with open(changelog_file, 'w', encoding='utf-8') as f:
                f.write(changelog_content)
            exported_files.append(changelog_file)
        
        return {
            "files": exported_files,
            "summary": summary
        }
    
    def _load_json_file(self, file_path: str) -> Optional[Any]:
        """Load JSON data from file path."""
        if not file_path:
            return None
        
        path = Path(file_path)
        if not path.is_absolute():
            path = Path.cwd() / path
        
        if path.exists():
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Could not load {file_path}: {e}")
        
        return None
    
    def _generate_changelog(self) -> str:
        """Generate changelog for export."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        changelog = f"""# GraphRAG Export Changelog

## Export Details
- **Export Date**: {timestamp}
- **Toolkit Version**: 1.0.0
- **Project**: {self.config.get("project.name", "Unknown")}

## Data Included
- ✅ Entity definitions and metadata
- ✅ Relationship mappings
- ✅ Variance cluster mappings
- ✅ Configuration snapshot
- ✅ Export metadata

## Usage Notes
This export package can be imported into any GraphRAG Toolkit installation using:
```bash
graphrag-toolkit import --source=this-export.zip --merge-mode=smart
```

## Compatibility
- Compatible with GraphRAG Toolkit v1.0.0+
- Supports merge, replace, and append import modes
- Includes validation data for integrity checking
"""
        return changelog
    
    def export_entities_only(self, output_path: Union[str, Path]) -> Dict[str, Any]:
        """Export only entities data."""
        output_path = Path(output_path)
        
        entities_data = self._load_json_file(self.config.get("data_sources.entities_file", ""))
        if not entities_data:
            raise ValueError("No entities data found to export")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(entities_data, f, indent=2, ensure_ascii=False)
        
        return {
            "export_type": "entities_only",
            "output_path": str(output_path),
            "entities_count": len(entities_data),
            "timestamp": datetime.now().isoformat()
        }
    
    def export_relationships_only(self, output_path: Union[str, Path]) -> Dict[str, Any]:
        """Export only relationships data."""
        output_path = Path(output_path)
        
        relationships_data = self._load_json_file(self.config.get("data_sources.relationships_file", ""))
        if not relationships_data:
            raise ValueError("No relationships data found to export")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(relationships_data, f, indent=2, ensure_ascii=False)
        
        return {
            "export_type": "relationships_only", 
            "output_path": str(output_path),
            "relationships_count": len(relationships_data),
            "timestamp": datetime.now().isoformat()
        }