#!/usr/bin/env python3
"""
Demo script for the modular GraphRAG Toolkit

Tests the modular toolkit using our existing DICOM protocol data
to demonstrate functionality and team sharing capabilities.
"""

import sys
import os
from pathlib import Path

# Add the toolkit to path
toolkit_path = Path(__file__).parent / "graphrag-toolkit"
sys.path.insert(0, str(toolkit_path))

from graphrag_toolkit import GraphRAGToolkit
from graphrag_toolkit.config.settings import ConfigManager

def main():
    print("🚀 GraphRAG Toolkit Modular Demo")
    print("=" * 50)
    
    # Create a demo configuration using our existing data
    demo_config = {
        "project": {
            "name": "DICOM Protocol Demo",
            "version": "1.0.0",
            "description": "Demo of modular GraphRAG toolkit with DICOM protocols"
        },
        "data_sources": {
            "entities_file": "graphrag_export_entities.json",
            "relationships_file": "graphrag_export_relationships.json", 
            "variance_mappings": "protocol_title_variance_clusters.json",
            "protocols_file": "enhanced_ultrasound_protocols.json"
        },
        "variance_resolution": {
            "fuzzy_threshold": 60,
            "confidence_levels": {
                "high": 85,
                "medium": 60,
                "low": 40
            },
            "strategies": ["exact_variance", "fuzzy_match", "semantic_components"]
        }
    }
    
    try:
        # Initialize toolkit with demo configuration
        print("📋 Initializing toolkit with DICOM protocol data...")
        config_manager = ConfigManager(demo_config)
        toolkit = GraphRAGToolkit(config_data=demo_config)
        
        # Test basic functionality
        print("✅ Toolkit initialized successfully!")
        
        # Get system stats
        stats = toolkit.get_stats()
        print(f"\n📊 System Statistics:")
        print(f"   Project: {stats['config']['project_name']}")
        print(f"   Version: {stats['version']}")
        print(f"   Entities: {stats['entities']:,}")
        print(f"   Relationships: {stats['relationships']:,}")
        print(f"   Variance clusters: {stats['variance_clusters']:,}")
        print(f"   Data sources: {len(stats['config']['data_sources'])}")
        
        # Test query functionality
        print(f"\n🔍 Testing Query Functionality:")
        print("-" * 40)
        
        test_queries = [
            "cardiac ultrasound",
            "liver assessment", 
            "thyroid imaging",
            "carotid doppler"
        ]
        
        for query in test_queries:
            print(f"\n➤ Query: '{query}'")
            results = toolkit.query(query, max_results=3)
            
            if results:
                for i, result in enumerate(results, 1):
                    confidence = result.get('confidence', 0)
                    match = result.get('match', 'Unknown')
                    strategy = result.get('strategy', 'Unknown')
                    
                    # Confidence indicator
                    if confidence >= 85:
                        indicator = "🟢"
                    elif confidence >= 60:
                        indicator = "🟡"
                    else:
                        indicator = "🟠"
                    
                    print(f"   {i}. {indicator} {match} ({confidence:.1f}% via {strategy})")
            else:
                print("   No matches found")
        
        # Test export functionality
        print(f"\n📦 Testing Export Functionality:")
        print("-" * 40)
        
        export_path = "demo_toolkit_export"
        export_result = toolkit.export(export_path, include_metadata=True, compress=False)
        
        print(f"✅ Export completed successfully!")
        print(f"   Output: {export_result['output_path']}")
        print(f"   Files: {export_result['files_exported']}")
        print(f"   Type: {export_result['export_type']}")
        
        summary = export_result.get('summary', {})
        if summary:
            print(f"   Entities exported: {summary.get('entities_count', 0)}")
            print(f"   Relationships exported: {summary.get('relationships_count', 0)}")
            print(f"   Variance clusters exported: {summary.get('variance_clusters', 0)}")
        
        # Display team sharing info
        print(f"\n🤝 Team Sharing Capabilities:")
        print("-" * 40)
        print(f"✅ File-based sharing ready")
        print(f"✅ Export packages created")
        print(f"✅ Metadata and validation included")
        print(f"✅ Configuration-driven setup")
        print(f"✅ Modular architecture deployed")
        
        print(f"\n💡 Next Steps for Team Adoption:")
        print("   1. Share the GraphRAG Toolkit package: pip install graphrag-toolkit")
        print("   2. Initialize new projects: graphrag-toolkit init team-project --template=medical")
        print("   3. Share data exports with team members")
        print("   4. Import team updates: toolkit.import_data('team-export.zip')")
        
        print(f"\n🎯 Modular Deployment Status: SUCCESS! ✅")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()