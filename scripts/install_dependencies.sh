#!/bin/bash
# Receipt Carbon Analyzer - Dependency Installation Script
# EU-Compliant Environmental Impact Assessment Tool

set -e  # Exit on any error

echo "🌍 Receipt Carbon Analyzer - Dependency Installation"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python is installed
check_python() {
    print_status "Checking Python installation..."
    
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
        print_success "Python 3 found: $PYTHON_VERSION"
        
        # Check if version is 3.8 or higher
        if python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
            print_success "Python version is compatible (3.8+)"
        else
            print_error "Python 3.8 or higher is required. Current version: $PYTHON_VERSION"
            exit 1
        fi
    else
        print_error "Python 3 is not installed. Please install Python 3.8 or higher."
        exit 1
    fi
}

# Check if pip is installed
check_pip() {
    print_status "Checking pip installation..."
    
    if command -v pip3 &> /dev/null; then
        print_success "pip3 found"
    else
        print_error "pip3 is not installed. Please install pip3."
        exit 1
    fi
}

# Install Python dependencies
install_python_deps() {
    print_status "Installing Python dependencies..."
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    print_status "Activating virtual environment..."
    source venv/bin/activate
    
    # Upgrade pip
    print_status "Upgrading pip..."
    pip install --upgrade pip
    
    # Install requirements
    print_status "Installing requirements from requirements.txt..."
    pip install -r requirements.txt
    
    print_success "Python dependencies installed successfully"
}

# Install Tesseract OCR
install_tesseract() {
    print_status "Installing Tesseract OCR..."
    
    if command -v tesseract &> /dev/null; then
        TESSERACT_VERSION=$(tesseract --version 2>&1 | head -n1)
        print_success "Tesseract already installed: $TESSERACT_VERSION"
        return
    fi
    
    # Detect operating system
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command -v apt-get &> /dev/null; then
            # Ubuntu/Debian
            print_status "Installing Tesseract on Ubuntu/Debian..."
            sudo apt-get update
            sudo apt-get install -y tesseract-ocr tesseract-ocr-eng
        elif command -v yum &> /dev/null; then
            # CentOS/RHEL
            print_status "Installing Tesseract on CentOS/RHEL..."
            sudo yum install -y tesseract tesseract-langpack-eng
        elif command -v dnf &> /dev/null; then
            # Fedora
            print_status "Installing Tesseract on Fedora..."
            sudo dnf install -y tesseract tesseract-langpack-eng
        else
            print_error "Unsupported Linux distribution. Please install Tesseract manually."
            exit 1
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            print_status "Installing Tesseract on macOS with Homebrew..."
            brew install tesseract
        else
            print_error "Homebrew not found. Please install Homebrew first or install Tesseract manually."
            exit 1
        fi
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
        # Windows (Git Bash)
        print_warning "Windows detected. Please install Tesseract manually from:"
        print_warning "https://github.com/UB-Mannheim/tesseract/wiki"
        print_warning "Then add it to your PATH environment variable."
    else
        print_error "Unsupported operating system: $OSTYPE"
        exit 1
    fi
    
    # Verify installation
    if command -v tesseract &> /dev/null; then
        TESSERACT_VERSION=$(tesseract --version 2>&1 | head -n1)
        print_success "Tesseract installed successfully: $TESSERACT_VERSION"
    else
        print_error "Tesseract installation failed. Please install manually."
        exit 1
    fi
}

# Download spaCy language model
download_spacy_model() {
    print_status "Downloading spaCy English language model..."
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Download the model
    python -m spacy download en_core_web_sm
    
    print_success "spaCy model downloaded successfully"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p logs
    mkdir -p data
    mkdir -p examples/sample_receipts
    mkdir -p examples/sample_outputs
    mkdir -p config
    mkdir -p tests
    mkdir -p docs
    
    print_success "Directories created successfully"
}

# Set up configuration
setup_config() {
    print_status "Setting up configuration..."
    
    # Copy example config if it doesn't exist
    if [ ! -f ".env" ] && [ -f "config.env.example" ]; then
        cp config.env.example .env
        print_success "Configuration file created from example"
    fi
    
    # Set executable permissions
    chmod +x receipt_carbon_analyzer.py
    
    print_success "Configuration setup completed"
}

# Verify installation
verify_installation() {
    print_status "Verifying installation..."
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Test Python imports
    python3 -c "
import cv2
import pytesseract
import spacy
import numpy as np
from PIL import Image
print('✓ All Python dependencies imported successfully')
"
    
    # Test Tesseract
    tesseract --version > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        print_success "✓ Tesseract OCR is working"
    else
        print_error "✗ Tesseract OCR test failed"
        exit 1
    fi
    
    # Test spaCy model
    python3 -c "
import spacy
nlp = spacy.load('en_core_web_sm')
print('✓ spaCy model loaded successfully')
"
    
    print_success "Installation verification completed successfully!"
}

# Main installation process
main() {
    echo "Starting installation process..."
    echo ""
    
    check_python
    check_pip
    install_python_deps
    install_tesseract
    download_spacy_model
    create_directories
    setup_config
    verify_installation
    
    echo ""
    echo "🎉 Installation completed successfully!"
    echo ""
    echo "To get started:"
    echo "1. Activate the virtual environment: source venv/bin/activate"
    echo "2. Run the analyzer: python receipt_carbon_analyzer.py receipt_image.jpg"
    echo "3. Or use the command-line tool: receipt-analyzer receipt_image.jpg"
    echo ""
    echo "For more information, see the README.md file."
    echo ""
    echo "🌍 Thank you for contributing to a sustainable Europe!"
}

# Run main function
main "$@"
