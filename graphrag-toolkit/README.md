# 📦 GraphRAG Toolkit

**Modular Variance Resolution and GraphRAG Integration**

A comprehensive toolkit for building intelligent protocol discovery systems with variance-aware matching and GraphRAG integration capabilities.

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/bryankaufman/graphrag-toolkit)
[![Python](https://img.shields.io/badge/python-3.8+-green.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## 🎯 **Key Features**

- **🔍 Intelligent Query Resolution** - Multi-strategy variance resolution using exact matching, fuzzy matching, and semantic analysis
- **📊 GraphRAG Integration** - Complete entity and relationship management for knowledge graph applications
- **🤝 Team Collaboration** - File-based sharing with export/import capabilities and conflict resolution
- **⚙️ Configuration-Driven** - Flexible configuration system with templates for different use cases
- **🚀 Production Ready** - Comprehensive CLI, validation, and monitoring capabilities
- **🏥 Healthcare Focused** - Specialized templates and validation for medical protocols

## 🚀 **Quick Start**

### Installation

```bash
pip install graphrag-toolkit
```

### Initialize New Project

```bash
# Create new medical protocols project
graphrag-toolkit init my-medical-project --template=medical

# Navigate to project
cd my-medical-project

# Configure your data sources in config.json
```

### Basic Usage

```python
from graphrag_toolkit import GraphRAGToolkit

# Initialize with configuration
toolkit = GraphRAGToolkit.from_config("config.json")

# Query protocols
results = toolkit.query("cardiac ultrasound", max_results=5)
for result in results:
    print(f"{result['confidence']:.1f}% - {result['match']}")

# Export for sharing
toolkit.export("team_share.zip", include_metadata=True)

# Import team updates  
toolkit.import_data("team_updates.zip", merge_mode="smart")
```

### Command Line Interface

```bash
# Query the system
graphrag-toolkit query "liver assessment protocols"

# Export data for team sharing
graphrag-toolkit export --target=team-share.zip

# Import team updates
graphrag-toolkit import --source=updates.zip --merge-mode=smart

# View system statistics
graphrag-toolkit stats

# Validate data integrity
graphrag-toolkit validate
```

## 📖 **Documentation**

### Project Structure

```
my-project/
├── config.json              # Project configuration
├── data/                     # Your GraphRAG data files
│   ├── entities.json         # Entity definitions
│   ├── relationships.json    # Relationship mappings
│   ├── variance_mappings.json # Variance cluster mappings
│   └── protocols.json        # Protocol data (optional)
├── shared/                   # Team collaboration area
│   ├── exports/             # Export staging area
│   └── imports/             # Import staging area
├── logs/                    # Application logs
└── README.md               # Project documentation
```

### Configuration Templates

- **`medical`** - Healthcare/medical protocols with CPT codes, anatomical terms, and HIPAA compliance
- **`default`** - General-purpose configuration for any domain
- **`custom`** - Minimal template for custom implementations

### Variance Resolution Strategies

1. **Exact Variance** - Direct matches against known protocol name variations
2. **Fuzzy Matching** - String similarity matching with confidence thresholds
3. **Entity Matching** - Matches against entity names in the knowledge graph
4. **Semantic Components** - Component-based matching using word overlap analysis

## 🤝 **Team Collaboration**

### Sharing Workflow

1. **Export Data Package**
   ```bash
   graphrag-toolkit export --target=my-export.zip
   ```

2. **Share via Git/Cloud/Network**
   - Commit export to version control
   - Share via cloud storage
   - Transfer via network/email

3. **Import Team Updates**
   ```bash
   graphrag-toolkit import --source=team-export.zip --merge-mode=smart
   ```

### Merge Strategies

- **`smart`** - Intelligent conflict resolution with timestamp-based preferences
- **`replace`** - Replace existing data with imported data
- **`append`** - Add imported data without overwriting existing entries

## 🏥 **Medical/Healthcare Features**

### Specialized Templates

The medical template includes:
- **CPT Code Integration** - Automatic validation and mapping
- **Anatomical Term Support** - SNOMED, RadLex, and LOINC integration
- **HIPAA Compliance** - Data anonymization and audit trails
- **Clinical Validation** - Protocol name and procedure validation

### Medical Configuration Example

```json
{
  "project": {
    "name": "Radiology Protocols",
    "version": "1.0.0"
  },
  "variance_resolution": {
    "medical_specialties": {
      "radiology": {
        "ultrasound": ["cardiac", "abdominal", "pelvic"],
        "ct": ["contrast", "non-contrast", "angiography"]
      }
    }
  },
  "sharing": {
    "hipaa_compliant": true,
    "anonymize_exports": true
  }
}
```

## 🛠️ **Development**

### Installation for Development

```bash
git clone https://github.com/bryankaufman/graphrag-toolkit
cd graphrag-toolkit

# Install in development mode
pip install -e .

# Install development dependencies
pip install -e .[dev]

# Run tests
pytest

# Run linting
flake8 graphrag_toolkit/
black graphrag_toolkit/
```

### Extending the Toolkit

The toolkit is designed for extensibility:

```python
from graphrag_toolkit.core.variance_resolver import VarianceResolver

class CustomResolver(VarianceResolver):
    def custom_strategy(self, query):
        # Implement custom resolution logic
        return matches

# Use in configuration
config.set("variance_resolution.strategies", ["custom_strategy"])
```

## 📊 **Use Cases**

### Medical/Healthcare
- **Protocol Standardization** - Normalize varying protocol names across systems
- **CPT Code Mapping** - Automatic assignment of billing codes to procedures
- **Clinical Decision Support** - Match clinical scenarios to appropriate protocols

### General Applications
- **Document Classification** - Intelligent document categorization with variance handling
- **Knowledge Management** - Build searchable knowledge bases with semantic understanding
- **Data Integration** - Merge datasets with varying naming conventions

## 🔧 **Configuration Reference**

### Core Configuration Sections

- **`project`** - Project metadata and identification
- **`data_sources`** - File paths for entities, relationships, and variance data
- **`variance_resolution`** - Query resolution settings and strategies
- **`graphrag_settings`** - Entity management and export preferences
- **`sharing`** - Team collaboration and file sharing options

### Advanced Settings

```json
{
  "variance_resolution": {
    "fuzzy_threshold": 60,
    "confidence_levels": {
      "high": 85,
      "medium": 60,
      "low": 40
    },
    "strategies": [
      "exact_variance",
      "fuzzy_match", 
      "entity_match",
      "semantic_components"
    ]
  }
}
```

## 🤝 **Contributing**

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 **Acknowledgments**

- Built for the healthcare community with focus on protocol standardization
- Designed for enterprise deployment with team collaboration in mind
- Inspired by the need for intelligent variance resolution in medical informatics

## 📞 **Support**

- 📧 Email: bryankaufman@mac.com
- 🐛 Issues: [GitHub Issues](https://github.com/bryankaufman/graphrag-toolkit/issues)
- 📖 Documentation: [GitHub Wiki](https://github.com/bryankaufman/graphrag-toolkit/wiki)

---

**GraphRAG Toolkit** - Transforming how teams work with intelligent protocol discovery and GraphRAG integration! 🚀