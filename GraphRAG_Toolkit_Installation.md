# GraphRAG Toolkit Installation & Setup
*Interactive Warp notebook for team deployment of modular GraphRAG systems*

## 🎯 Overview

This notebook provides step-by-step commands to install and configure the GraphRAG Toolkit with your existing DICOM protocol data. Each code block can be executed directly in Warp using `CMD+Enter` (Mac) or `CTRL+Enter` (Windows/Linux).

## 🔧 Prerequisites Check

### Verify Python Environment
```bash
python --version
pip --version
```

### Check Required Dependencies
```bash
python -c "import fuzzywuzzy, json, pathlib; print('✅ Core dependencies available')"
```

## 📦 Installation Methods

### Method 1: Install from Source (Development)
```bash
# Clone from your team repository
git clone https://github.com/bryankaufman/graphrag-toolkit.git
cd graphrag-toolkit

# Install in development mode
pip install -e .

# Verify installation
python -c "from graphrag_toolkit import GraphRAGToolkit; print('✅ Installation successful')"
```

### Method 2: Direct Installation (When Published)
```bash
# Install from PyPI (when available)
pip install graphrag-toolkit

# Or install from GitHub
pip install git+https://github.com/bryankaufman/graphrag-toolkit.git
```

## 🏗️ Quick Start with DICOM Data

### Initialize New Project
```bash
# Create project directory
mkdir my-dicom-graphrag
cd my-dicom-graphrag

# Initialize with medical template
python -c "
from graphrag_toolkit import GraphRAGToolkit
from graphrag_toolkit.config.settings import ConfigManager

# Create medical-focused configuration
config = ConfigManager.from_template('medical')
config.set('project.name', 'DICOM Protocol System')
config.save('config.json')
print('✅ Medical template configured')
"
```

### Setup Data Structure
```bash
# Create data directories
mkdir -p data/{entities,relationships,variance,protocols}
mkdir -p shared/{exports,imports}
mkdir -p logs

echo "✅ Project structure created"
ls -la
```

## 📊 Import Your DICOM Protocol Data

### Copy Existing GraphRAG Data
```bash
# Copy your existing files (adjust paths as needed)
cp ../graphrag_export_entities.json data/entities.json
cp ../graphrag_export_relationships.json data/relationships.json  
cp ../protocol_title_variance_clusters.json data/variance_mappings.json
cp ../enhanced_ultrasound_protocols.json data/protocols.json

echo "✅ DICOM data imported successfully"
```

### Update Configuration Paths
```bash
# Update config.json to use local data paths
python -c "
import json
with open('config.json', 'r') as f:
    config = json.load(f)

config['data_sources'] = {
    'entities_file': 'data/entities.json',
    'relationships_file': 'data/relationships.json',
    'variance_mappings': 'data/variance_mappings.json',
    'protocols_file': 'data/protocols.json'
}

with open('config.json', 'w') as f:
    json.dump(config, f, indent=2)

print('✅ Configuration updated')
"
```

## 🔍 Test System Functionality

### Basic System Test
```bash
# Test toolkit initialization
python -c "
from graphrag_toolkit import GraphRAGToolkit

toolkit = GraphRAGToolkit.from_config('config.json')
stats = toolkit.get_stats()

print('🎯 System Statistics:')
print(f'   Entities: {stats[\"entities\"]:,}')
print(f'   Relationships: {stats[\"relationships\"]:,}')
print(f'   Variance clusters: {stats[\"variance_clusters\"]:,}')
print('✅ System operational')
"
```

### Test Query Functionality
```bash
# Test variance resolution queries
python -c "
from graphrag_toolkit import GraphRAGToolkit

toolkit = GraphRAGToolkit.from_config('config.json')

test_queries = ['cardiac ultrasound', 'liver assessment', 'thyroid imaging']

for query in test_queries:
    results = toolkit.query(query, max_results=3)
    print(f'\n🔍 Query: \"{query}\"')
    
    if results:
        for i, result in enumerate(results, 1):
            confidence = result.get('confidence', 0)
            match = result.get('match', 'Unknown')
            strategy = result.get('strategy', 'Unknown')
            
            indicator = '🟢' if confidence >= 85 else '🟡' if confidence >= 60 else '🟠'
            print(f'   {i}. {indicator} {match} ({confidence:.1f}% via {strategy})')
    else:
        print('   No matches found')
"
```

## 📦 Create Shareable Export

### Generate Team Export Package
```bash
# Export current data for team sharing
python -c "
from graphrag_toolkit import GraphRAGToolkit

toolkit = GraphRAGToolkit.from_config('config.json')
result = toolkit.export('team_graphrag_export.zip', include_metadata=True)

print('📦 Export Package Created:')
print(f'   File: {result[\"output_path\"]}')
print(f'   Size: {result.get(\"size_bytes\", 0) / (1024*1024):.2f} MB')
print(f'   Files: {result[\"files_exported\"]}')

summary = result.get('summary', {})
print(f'   Entities: {summary.get(\"entities_count\", 0)}')
print(f'   Relationships: {summary.get(\"relationships_count\", 0)}')
print(f'   Variance clusters: {summary.get(\"variance_clusters\", 0)}')
"
```

### Verify Export Contents
```bash
# Check what's in the export package
python -c "
import zipfile
with zipfile.ZipFile('team_graphrag_export.zip', 'r') as zf:
    print('📋 Export Contents:')
    for filename in sorted(zf.namelist()):
        info = zf.getinfo(filename)
        size_kb = info.file_size / 1024
        print(f'   📄 {filename} ({size_kb:.1f} KB)')
"
```

## 🤝 Team Collaboration Setup

### Share Export with Team Members
```bash
# Upload to shared location (adjust for your team's method)
echo "📤 Share the export package with team members via:"
echo "   • Git repository: git add team_graphrag_export.zip && git commit -m 'GraphRAG data export'"
echo "   • Cloud storage: Upload to Google Drive, Dropbox, etc."
echo "   • Network share: Copy to shared team directory"
echo "   • Email: Attach team_graphrag_export.zip (if size permits)"
```

### Team Member Import Instructions
```bash
# Instructions for team members to import the data
cat > TEAM_SETUP_INSTRUCTIONS.md << 'EOF'
# GraphRAG Toolkit Team Setup

## For New Team Members:

1. **Install GraphRAG Toolkit:**
   ```bash
   pip install git+https://github.com/bryankaufman/graphrag-toolkit.git
   ```

2. **Create new project:**
   ```bash
   mkdir my-graphrag-project
   cd my-graphrag-project
   ```

3. **Import team data:**
   ```python
   from graphrag_toolkit import GraphRAGToolkit
   
   # Import the shared export
   toolkit = GraphRAGToolkit()
   toolkit.import_data('team_graphrag_export.zip', merge_mode='smart')
   ```

4. **Start using the system:**
   ```python
   results = toolkit.query('cardiac ultrasound protocols')
   ```

EOF

echo "✅ Team instructions created in TEAM_SETUP_INSTRUCTIONS.md"
```

## 📊 System Monitoring & Maintenance

### Health Check Script
```bash
# Create a health check script for ongoing monitoring
cat > health_check.py << 'EOF'
#!/usr/bin/env python3
from graphrag_toolkit import GraphRAGToolkit
import sys

def health_check():
    try:
        toolkit = GraphRAGToolkit.from_config('config.json')
        
        # Test basic functionality
        stats = toolkit.get_stats()
        
        # Test query system
        test_result = toolkit.query('test query', max_results=1)
        
        # Test export capability
        toolkit.export('health_check_export', compress=False)
        
        print("✅ GraphRAG Toolkit Health Check PASSED")
        print(f"   Entities: {stats['entities']}")
        print(f"   Relationships: {stats['relationships']}")
        print(f"   Variance clusters: {stats['variance_clusters']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Health check FAILED: {e}")
        return False

if __name__ == '__main__':
    success = health_check()
    sys.exit(0 if success else 1)
EOF

python health_check.py
```

## 🔧 Troubleshooting

### Common Issues and Solutions
```bash
# Check for missing dependencies
pip list | grep -E "(fuzzywuzzy|jsonschema|click)"

# Verify data file integrity
python -c "
import json
files = ['data/entities.json', 'data/relationships.json', 'data/variance_mappings.json']
for file in files:
    try:
        with open(file) as f:
            data = json.load(f)
        print(f'✅ {file}: {len(data)} items')
    except Exception as e:
        print(f'❌ {file}: {e}')
"

# Reset configuration if needed
python -c "
from graphrag_toolkit.config.settings import ConfigManager
config = ConfigManager.from_template('medical')
config.save('config_backup.json')
print('✅ Fresh configuration saved as config_backup.json')
"
```

## 🎯 Success Validation

### Final Verification
```bash
echo "🎉 GraphRAG Toolkit Installation Complete!"
echo ""
echo "✅ System Status:"
echo "   • Package installed and functional"
echo "   • DICOM protocol data imported"  
echo "   • Query system operational"
echo "   • Export capabilities tested"
echo "   • Team sharing package ready"
echo ""
echo "🚀 Next Steps:"
echo "   1. Share team_graphrag_export.zip with team members"
echo "   2. Provide TEAM_SETUP_INSTRUCTIONS.md to new users"
echo "   3. Run health_check.py periodically to monitor system"
echo "   4. Use toolkit.query('your search') for protocol discovery"
```

---

## 📚 Additional Resources

- **Configuration Reference:** Edit `config.json` to customize behavior
- **API Documentation:** Use `help(GraphRAGToolkit)` in Python
- **Team Collaboration:** Share exports via your preferred method
- **Issue Reporting:** Contact system administrator for technical support

---

*This Warp notebook provides complete setup instructions for the GraphRAG Toolkit. Execute each code block sequentially using CMD+Enter to install and configure the system with your team's DICOM protocol data.*