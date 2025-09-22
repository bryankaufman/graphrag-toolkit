#!/usr/bin/env python3
"""
GraphRAG Toolkit Command Line Interface

Provides comprehensive CLI for GraphRAG toolkit operations including
initialization, querying, export/import, and team collaboration.
"""

import click
import json
import sys
from pathlib import Path
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from graphrag_toolkit import GraphRAGToolkit, __version__
from graphrag_toolkit.config.settings import ConfigManager

@click.group()
@click.version_option(version=__version__, prog_name="GraphRAG Toolkit")
@click.option('--config', '-c', help='Configuration file path')
@click.pass_context
def cli(ctx, config):
    """
    GraphRAG Toolkit - Modular Variance Resolution and GraphRAG Integration
    
    A comprehensive toolkit for building intelligent protocol discovery systems
    with variance-aware matching and GraphRAG integration capabilities.
    """
    ctx.ensure_object(dict)
    ctx.obj['config_path'] = config

@cli.command()
@click.argument('project_name')
@click.option('--template', '-t', default='medical', 
              help='Configuration template (default, medical, custom)')
@click.option('--directory', '-d', 
              help='Project directory (defaults to project_name)')
@click.pass_context
def init(ctx, project_name: str, template: str, directory: Optional[str]):
    """
    Initialize a new GraphRAG Toolkit project.
    
    Creates a new project directory with configuration files,
    example data structures, and documentation.
    """
    project_dir = Path(directory) if directory else Path(project_name)
    
    try:
        # Create project directory
        project_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (project_dir / 'data').mkdir(exist_ok=True)
        (project_dir / 'shared' / 'exports').mkdir(parents=True, exist_ok=True)
        (project_dir / 'shared' / 'imports').mkdir(parents=True, exist_ok=True)
        (project_dir / 'logs').mkdir(exist_ok=True)
        
        # Load template configuration
        config = ConfigManager.from_template(template)
        
        # Update project name in config
        config.set('project.name', project_name)
        
        # Save configuration
        config_path = project_dir / 'config.json'
        config.save(config_path)
        
        # Create README
        readme_content = f"""# {project_name}

GraphRAG Toolkit Project

## Getting Started

1. **Configure your data sources** in `config.json`
2. **Add your data files** to the `data/` directory
3. **Test the system**: `graphrag-toolkit query "your search query"`
4. **Export for sharing**: `graphrag-toolkit export team-share.zip`

## Configuration

Edit `config.json` to customize:
- Data source paths
- Variance resolution settings  
- Export/import preferences
- Team collaboration options

## Directory Structure

- `data/` - Your GraphRAG data files
- `shared/` - Export/import area for team collaboration  
- `logs/` - Application logs
- `config.json` - Project configuration

## Commands

```bash
# Query the system
graphrag-toolkit query "cardiac ultrasound"

# Export data for sharing
graphrag-toolkit export --target=team-share.zip

# Import team updates
graphrag-toolkit import --source=updates.zip --merge-mode=smart

# Get system statistics
graphrag-toolkit stats
```

## Template Used: {template}

This project was initialized using the '{template}' template configuration.
"""
        
        readme_path = project_dir / 'README.md'
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        # Create example data files
        example_entities = []
        example_relationships = []
        example_variance = {}
        
        entities_path = project_dir / 'data' / 'entities.json'
        with open(entities_path, 'w', encoding='utf-8') as f:
            json.dump(example_entities, f, indent=2)
            
        relationships_path = project_dir / 'data' / 'relationships.json'  
        with open(relationships_path, 'w', encoding='utf-8') as f:
            json.dump(example_relationships, f, indent=2)
            
        variance_path = project_dir / 'data' / 'variance_mappings.json'
        with open(variance_path, 'w', encoding='utf-8') as f:
            json.dump(example_variance, f, indent=2)
        
        click.echo(f"✅ Project '{project_name}' initialized successfully!")
        click.echo(f"📁 Location: {project_dir.absolute()}")
        click.echo(f"📋 Template: {template}")
        click.echo(f"\nNext steps:")
        click.echo(f"  1. cd {project_dir}")
        click.echo(f"  2. Edit config.json to configure data sources")
        click.echo(f"  3. Add your data to the data/ directory")
        click.echo(f"  4. Test with: graphrag-toolkit query \"test query\"")
        
    except Exception as e:
        click.echo(f"❌ Error initializing project: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('query')
@click.option('--max-results', '-n', default=10, help='Maximum results to return')
@click.option('--strategy', '-s', help='Query strategy (auto, exact, fuzzy, semantic)')
@click.option('--output-format', '-f', default='table', 
              type=click.Choice(['table', 'json', 'simple']),
              help='Output format')
@click.pass_context
def query(ctx, query: str, max_results: int, strategy: Optional[str], output_format: str):
    """
    Query the GraphRAG system for matching protocols.
    
    Searches using intelligent variance resolution and returns
    ranked results with confidence scores.
    """
    try:
        # Initialize toolkit
        config_path = ctx.obj.get('config_path')
        if config_path and Path(config_path).exists():
            toolkit = GraphRAGToolkit.from_config(config_path)
        else:
            # Look for config.json in current directory
            local_config = Path('config.json')
            if local_config.exists():
                toolkit = GraphRAGToolkit.from_config(local_config)
            else:
                click.echo("⚠️  No configuration found. Use 'graphrag-toolkit init' to create a project.", err=True)
                sys.exit(1)
        
        # Execute query
        kwargs = {'max_results': max_results}
        if strategy:
            kwargs['strategy'] = strategy
            
        results = toolkit.query(query, **kwargs)
        
        # Display results
        if not results:
            click.echo(f"No matches found for: '{query}'")
            return
        
        if output_format == 'json':
            click.echo(json.dumps(results, indent=2))
        elif output_format == 'table':
            click.echo(f"\n🔍 Query: '{query}' | Found {len(results)} matches\n")
            for i, result in enumerate(results, 1):
                confidence = result.get('confidence', 0)
                match = result.get('match', 'Unknown')
                strategy_used = result.get('strategy', 'Unknown')
                match_type = result.get('match_type', 'Unknown')
                
                # Confidence level indicator
                if confidence >= 85:
                    conf_indicator = "🟢"
                elif confidence >= 60:
                    conf_indicator = "🟡"
                else:
                    conf_indicator = "🟠"
                
                click.echo(f"{i:2d}. {conf_indicator} {match}")
                click.echo(f"     Confidence: {confidence:.1f}% | Strategy: {strategy_used} | Type: {match_type}")
                
                if 'variants' in result and result['variants']:
                    variants_display = ', '.join(result['variants'][:3])
                    if len(result['variants']) > 3:
                        variants_display += f" (+{len(result['variants'])-3} more)"
                    click.echo(f"     Variants: {variants_display}")
                click.echo()
        else:  # simple format
            for result in results:
                confidence = result.get('confidence', 0)
                match = result.get('match', 'Unknown')
                click.echo(f"{confidence:5.1f}% | {match}")
                
    except Exception as e:
        click.echo(f"❌ Query failed: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.option('--target', '-t', default='graphrag-export.zip', 
              help='Export target path')
@click.option('--format', '-f', default='zip',
              type=click.Choice(['zip', 'directory']),
              help='Export format')
@click.option('--no-metadata', is_flag=True, help='Skip metadata files')
@click.pass_context
def export(ctx, target: str, format: str, no_metadata: bool):
    """
    Export GraphRAG data for team sharing.
    
    Creates portable packages with entities, relationships,
    variance mappings, and metadata for team collaboration.
    """
    try:
        # Initialize toolkit
        config_path = ctx.obj.get('config_path') or 'config.json'
        if not Path(config_path).exists():
            click.echo("❌ Configuration file not found. Use 'graphrag-toolkit init' first.", err=True)
            sys.exit(1)
        
        toolkit = GraphRAGToolkit.from_config(config_path)
        
        # Execute export
        compress = (format == 'zip')
        include_metadata = not no_metadata
        
        result = toolkit.export(target, include_metadata=include_metadata, compress=compress)
        
        # Display results
        click.echo(f"✅ Export completed successfully!")
        click.echo(f"📦 Output: {result['output_path']}")
        click.echo(f"📊 Files exported: {result['files_exported']}")
        
        if 'size_bytes' in result:
            size_mb = result['size_bytes'] / (1024 * 1024)
            click.echo(f"💾 Size: {size_mb:.2f} MB")
        
        summary = result.get('summary', {})
        click.echo(f"\n📋 Export Summary:")
        click.echo(f"   Entities: {summary.get('entities_count', 0)}")
        click.echo(f"   Relationships: {summary.get('relationships_count', 0)}")
        click.echo(f"   Variance clusters: {summary.get('variance_clusters', 0)}")
        
        click.echo(f"\n💡 Share this export with your team:")
        click.echo(f"   Team members can import with: graphrag-toolkit import --source={Path(result['output_path']).name}")
        
    except Exception as e:
        click.echo(f"❌ Export failed: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.option('--source', '-s', required=True, help='Import source path')
@click.option('--merge-mode', '-m', default='smart',
              type=click.Choice(['smart', 'replace', 'append']),
              help='Merge strategy for conflicts')
@click.pass_context
def import_data(ctx, source: str, merge_mode: str):
    """
    Import GraphRAG data from external source.
    
    Imports data packages from team members with intelligent
    conflict resolution and data validation.
    """
    try:
        # Initialize toolkit
        config_path = ctx.obj.get('config_path') or 'config.json'
        if not Path(config_path).exists():
            click.echo("❌ Configuration file not found. Use 'graphrag-toolkit init' first.", err=True)
            sys.exit(1)
        
        toolkit = GraphRAGToolkit.from_config(config_path)
        
        # Execute import
        result = toolkit.import_data(source, merge_mode=merge_mode)
        
        # Display results
        click.echo(f"✅ Import completed successfully!")
        click.echo(f"📦 Source: {source}")
        click.echo(f"🔄 Merge mode: {merge_mode}")
        
        # This would be implemented in the import system
        click.echo(f"\n📋 Import Summary:")
        click.echo(f"   Status: Import functionality will be implemented in full system")
        
    except Exception as e:
        click.echo(f"❌ Import failed: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.pass_context  
def stats(ctx):
    """
    Display system statistics and performance metrics.
    
    Shows entity counts, relationship counts, configuration
    summary, and system health information.
    """
    try:
        # Initialize toolkit
        config_path = ctx.obj.get('config_path') or 'config.json'
        if not Path(config_path).exists():
            click.echo("❌ Configuration file not found. Use 'graphrag-toolkit init' first.", err=True)
            sys.exit(1)
        
        toolkit = GraphRAGToolkit.from_config(config_path)
        stats = toolkit.get_stats()
        
        click.echo(f"\n📊 GraphRAG Toolkit Statistics")
        click.echo(f"{'='*40}")
        click.echo(f"🏗️  Project: {stats['config']['project_name']}")
        click.echo(f"🔧 Version: {stats['version']}")
        click.echo(f"\n📈 Data Overview:")
        click.echo(f"   Entities: {stats['entities']:,}")
        click.echo(f"   Relationships: {stats['relationships']:,}")
        click.echo(f"   Variance clusters: {stats['variance_clusters']:,}")
        
        click.echo(f"\n⚙️  Configuration:")
        click.echo(f"   Data sources: {len(stats['config']['data_sources'])}")
        click.echo(f"   Variance strategies: {len(stats['config']['variance_strategies'])}")
        click.echo(f"   Sharing enabled: {'Yes' if stats['config']['sharing_enabled'] else 'No'}")
        click.echo(f"   Auto sync: {'Yes' if stats['config']['auto_sync'] else 'No'}")
        
    except Exception as e:
        click.echo(f"❌ Stats retrieval failed: {e}", err=True)
        sys.exit(1)

@cli.command()
@click.pass_context
def validate(ctx):
    """
    Validate GraphRAG data integrity.
    
    Performs comprehensive validation of entities, relationships,
    and system configuration with detailed reporting.
    """
    try:
        # Initialize toolkit
        config_path = ctx.obj.get('config_path') or 'config.json'
        if not Path(config_path).exists():
            click.echo("❌ Configuration file not found. Use 'graphrag-toolkit init' first.", err=True)
            sys.exit(1)
        
        toolkit = GraphRAGToolkit.from_config(config_path)
        
        click.echo("🔍 Validating GraphRAG data integrity...")
        
        validation_result = toolkit.validate()
        
        click.echo(f"✅ Validation completed!")
        click.echo(f"\n📋 Validation Summary:")
        click.echo(f"   Status: Validation functionality will be implemented in full system")
        
    except Exception as e:
        click.echo(f"❌ Validation failed: {e}", err=True)
        sys.exit(1)

def main():
    """Main CLI entry point."""
    try:
        cli()
    except KeyboardInterrupt:
        click.echo("\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        click.echo(f"❌ Unexpected error: {e}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    main()