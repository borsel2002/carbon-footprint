#!/usr/bin/env python3
"""
Setup script for Receipt Carbon Footprint Analyzer
EU-Compliant Environmental Impact Assessment Tool
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="receipt-carbon-analyzer",
    version="1.0.0",
    author="Environmental Technology Solutions",
    author_email="contact@envtech-solutions.eu",
    description="EU-Compliant Receipt Carbon Footprint Analysis Tool for Sustainable Shopping",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/envtech-solutions/receipt-carbon-analyzer",
    project_urls={
        "Bug Reports": "https://github.com/envtech-solutions/receipt-carbon-analyzer/issues",
        "Source": "https://github.com/envtech-solutions/receipt-carbon-analyzer",
        "Documentation": "https://receipt-carbon-analyzer.readthedocs.io/",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: End Users/Desktop",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Environmental Science",
        "Topic :: Scientific/Engineering :: Image Processing",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Environment :: Web Environment",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
            "black>=23.9.1",
            "flake8>=6.1.0",
            "mypy>=1.6.1",
        ],
        "web": [
            "flask>=3.0.0",
            "flask-cors>=4.0.0",
        ],
        "docs": [
            "sphinx>=7.2.6",
            "sphinx-rtd-theme>=1.3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "receipt-analyzer=receipt_carbon_analyzer:main",
        ],
    },
    include_package_data=True,
    package_data={
        "receipt_carbon_analyzer": [
            "data/*.json",
            "models/*.pkl",
            "templates/*.html",
            "static/*.css",
            "static/*.js",
        ],
    },
    keywords=[
        "carbon footprint",
        "environmental impact",
        "sustainability",
        "receipt analysis",
        "OCR",
        "EU compliance",
        "green technology",
        "climate change",
    ],
    zip_safe=False,
)
