#!/usr/bin/env python3
"""
GraphRAG Toolkit - Modular Variance Resolution and GraphRAG Integration
"""

from setuptools import setup, find_packages
import os

# Read README for long description
def read_readme():
    try:
        with open("README.md", "r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return "GraphRAG Toolkit - Modular Variance Resolution and GraphRAG Integration"

# Read requirements
def read_requirements():
    try:
        with open("requirements.txt", "r", encoding="utf-8") as fh:
            return [line.strip() for line in fh if line.strip() and not line.startswith("#")]
    except FileNotFoundError:
        return [
            "fuzzywuzzy>=0.18.0",
            "python-Levenshtein>=0.12.0",
            "jsonschema>=4.0.0",
            "click>=8.0.0",
            "typing-extensions>=4.0.0"
        ]

setup(
    name="graphrag-toolkit",
    version="1.0.0",
    author="Bryan Kaufman",
    author_email="bryankaufman@mac.com",
    description="Modular toolkit for variance resolution and GraphRAG integration",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/bryankaufman/graphrag-toolkit",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Healthcare Industry",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Text Processing :: Indexing",
        "Topic :: Database :: Database Engines/Servers",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=0.990",
        ],
        "docs": [
            "sphinx>=5.0.0",
            "sphinx-rtd-theme>=1.0.0",
            "myst-parser>=0.18.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "graphrag-toolkit=graphrag_toolkit.cli.main:main",
            "grt=graphrag_toolkit.cli.main:main",  # Short alias
        ],
    },
    package_data={
        "graphrag_toolkit": [
            "config/templates/*.json",
            "config/schemas/*.json",
            "cli/templates/**/*",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords=[
        "graphrag", "variance-resolution", "fuzzy-matching", 
        "knowledge-graph", "entity-resolution", "medical-protocols",
        "semantic-search", "data-integration", "nlp", "ai"
    ],
    project_urls={
        "Bug Reports": "https://github.com/bryankaufman/graphrag-toolkit/issues",
        "Source": "https://github.com/bryankaufman/graphrag-toolkit",
        "Documentation": "https://github.com/bryankaufman/graphrag-toolkit/docs",
    },
)