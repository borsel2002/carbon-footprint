# Installation Guide

## Receipt Carbon Analyzer - EU-Compliant Environmental Impact Assessment Tool

This guide provides detailed installation instructions for the Receipt Carbon Analyzer, designed to meet European Union standards and regulations.

## Table of Contents

- [System Requirements](#system-requirements)
- [Quick Installation](#quick-installation)
- [Detailed Installation](#detailed-installation)
- [Platform-Specific Instructions](#platform-specific-instructions)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)
- [EU Compliance Setup](#eu-compliance-setup)

## System Requirements

### Minimum Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: Version 3.8 or higher
- **Memory**: 4 GB RAM minimum, 8 GB recommended
- **Storage**: 2 GB free disk space
- **Internet**: Required for initial setup and updates

### Recommended Requirements

- **Memory**: 8 GB RAM or more
- **Storage**: 5 GB free disk space
- **CPU**: Multi-core processor for better performance
- **Display**: 1920x1080 resolution or higher

## Quick Installation

### Option 1: Automated Installation (Recommended)

```bash
# Clone the repository
git clone https://github.com/envtech-solutions/receipt-carbon-analyzer.git
cd receipt-carbon-analyzer

# Run the automated installation script
chmod +x scripts/install_dependencies.sh
./scripts/install_dependencies.sh
```

### Option 2: Python Environment Setup

```bash
# Clone the repository
git clone https://github.com/envtech-solutions/receipt-carbon-analyzer.git
cd receipt-carbon-analyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Setup environment
python scripts/setup_environment.py
```

## Detailed Installation

### Step 1: Prerequisites

#### Python Installation

**Windows:**
1. Download Python 3.8+ from [python.org](https://www.python.org/downloads/)
2. During installation, check "Add Python to PATH"
3. Verify installation: `python --version`

**macOS:**
```bash
# Using Homebrew (recommended)
brew install python@3.9

# Or download from python.org
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

#### Tesseract OCR Installation

**Windows:**
1. Download from [UB-Mannheim Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
2. Install and add to PATH
3. Verify: `tesseract --version`

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
# Ubuntu/Debian
sudo apt install tesseract-ocr tesseract-ocr-eng

# CentOS/RHEL
sudo yum install tesseract tesseract-langpack-eng

# Fedora
sudo dnf install tesseract tesseract-langpack-eng
```

### Step 2: Project Setup

```bash
# Clone repository
git clone https://github.com/envtech-solutions/receipt-carbon-analyzer.git
cd receipt-carbon-analyzer

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt

# Download spaCy language model
python -m spacy download en_core_web_sm

# Setup environment configuration
python scripts/setup_environment.py
```

### Step 3: Configuration

The setup script creates a `.env` file with default configuration. You can customize settings:

```bash
# Edit configuration
nano .env  # or use your preferred editor

# Key configuration options:
# - TESSERACT_PATH: Path to Tesseract executable
# - LOG_LEVEL: Logging level (DEBUG, INFO, WARNING, ERROR)
# - GDPR_MODE: Enable GDPR compliance features
# - ENCRYPTION_KEY: Data encryption key (auto-generated)
```

## Platform-Specific Instructions

### Windows

1. **Install Python 3.8+** from [python.org](https://www.python.org/downloads/)
2. **Install Tesseract** from [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
3. **Install Git** from [git-scm.com](https://git-scm.com/download/win)
4. **Run installation script**:
   ```cmd
   git clone https://github.com/envtech-solutions/receipt-carbon-analyzer.git
   cd receipt-carbon-analyzer
   scripts\install_dependencies.bat
   ```

### macOS

1. **Install Homebrew** (if not already installed):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **Install dependencies**:
   ```bash
   brew install python@3.9 tesseract git
   ```

3. **Run installation**:
   ```bash
   git clone https://github.com/envtech-solutions/receipt-carbon-analyzer.git
   cd receipt-carbon-analyzer
   ./scripts/install_dependencies.sh
   ```

### Linux (Ubuntu/Debian)

```bash
# Update package list
sudo apt update

# Install system dependencies
sudo apt install python3 python3-pip python3-venv tesseract-ocr tesseract-ocr-eng git

# Clone and setup project
git clone https://github.com/envtech-solutions/receipt-carbon-analyzer.git
cd receipt-carbon-analyzer
./scripts/install_dependencies.sh
```

### Linux (CentOS/RHEL/Fedora)

```bash
# CentOS/RHEL
sudo yum install python3 python3-pip tesseract tesseract-langpack-eng git

# Fedora
sudo dnf install python3 python3-pip tesseract tesseract-langpack-eng git

# Setup project
git clone https://github.com/envtech-solutions/receipt-carbon-analyzer.git
cd receipt-carbon-analyzer
./scripts/install_dependencies.sh
```

## Verification

### Test Installation

```bash
# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run verification tests
python scripts/setup_environment.py --test-only

# Test basic functionality
python receipt_carbon_analyzer.py --help
```

### Expected Output

```
[INFO] Checking Python version...
[SUCCESS] Python 3.9.7 is compatible ✓
[INFO] Checking dependencies...
[SUCCESS] opencv-python ✓
[SUCCESS] Pillow ✓
[SUCCESS] pytesseract ✓
[SUCCESS] spacy ✓
[SUCCESS] numpy ✓
[SUCCESS] Tesseract OCR ✓
[SUCCESS] spaCy model ✓
[SUCCESS] Installation verification completed successfully!
```

### Test with Sample Receipt

```bash
# Create a test receipt (if you have one)
python receipt_carbon_analyzer.py examples/sample_receipts/test_receipt.jpg --verbose
```

## Troubleshooting

### Common Issues

#### 1. Tesseract Not Found

**Error**: `TesseractNotFoundError: tesseract is not installed or it's not in your PATH`

**Solution**:
```bash
# Find Tesseract installation
which tesseract  # Linux/macOS
where tesseract  # Windows

# Add to PATH or update .env file
echo 'TESSERACT_PATH="/usr/bin/tesseract"' >> .env
```

#### 2. spaCy Model Not Found

**Error**: `OSError: [E050] Can't find model 'en_core_web_sm'`

**Solution**:
```bash
# Download the model
python -m spacy download en_core_web_sm

# Verify installation
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('Model loaded successfully')"
```

#### 3. OpenCV Import Error

**Error**: `ImportError: No module named 'cv2'`

**Solution**:
```bash
# Reinstall OpenCV
pip uninstall opencv-python
pip install opencv-python

# Or install with specific version
pip install opencv-python==4.8.1.78
```

#### 4. Permission Denied

**Error**: `PermissionError: [Errno 13] Permission denied`

**Solution**:
```bash
# Make scripts executable
chmod +x scripts/*.sh
chmod +x scripts/*.py

# Run with proper permissions
sudo ./scripts/install_dependencies.sh  # Only if necessary
```

#### 5. Virtual Environment Issues

**Error**: `ModuleNotFoundError: No module named 'receipt_carbon_analyzer'`

**Solution**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install in development mode
pip install -e .
```

### Getting Help

If you encounter issues not covered here:

1. **Check the logs**: `tail -f logs/analyzer.log`
2. **Run in verbose mode**: `python receipt_carbon_analyzer.py --verbose`
3. **Check system requirements**: `python scripts/setup_environment.py --test-only`
4. **Open an issue**: [GitHub Issues](https://github.com/envtech-solutions/receipt-carbon-analyzer/issues)
5. **Contact support**: support@envtech-solutions.eu

## EU Compliance Setup

### GDPR Compliance

The tool is designed to be GDPR compliant by default:

- **Local Processing**: All data stays on your device
- **No Cloud Dependencies**: Complete offline functionality
- **Data Encryption**: Optional local data encryption
- **Audit Logging**: Complete processing audit trail

### Configuration for EU Standards

```bash
# Enable full EU compliance mode
echo 'GDPR_MODE=True' >> .env
echo 'LOCAL_PROCESSING_ONLY=True' >> .env
echo 'AUDIT_LOGGING=True' >> .env
echo 'ENABLE_DATA_ANONYMIZATION=True' >> .env
```

### Data Privacy Settings

```yaml
# config/settings.yaml
privacy:
  gdpr_compliance: true
  data_retention_days: 30
  local_processing_only: true
  enable_anonymization: true
  audit_logging: true
  consent_required: true
```

## Next Steps

After successful installation:

1. **Read the User Guide**: [docs/user_guide.md](user_guide.md)
2. **Check API Reference**: [docs/api_reference.md](api_reference.md)
3. **Review EU Compliance**: [docs/eu_compliance.md](eu_compliance.md)
4. **Try the Examples**: Check the `examples/` directory
5. **Run Tests**: `pytest tests/`

## Support

- **Documentation**: [https://receipt-carbon-analyzer.readthedocs.io/](https://receipt-carbon-analyzer.readthedocs.io/)
- **Issues**: [GitHub Issues](https://github.com/envtech-solutions/receipt-carbon-analyzer/issues)
- **Email**: support@envtech-solutions.eu
- **EU Support**: Available in all EU official languages

---

**Made with 🌱 for a sustainable Europe**
