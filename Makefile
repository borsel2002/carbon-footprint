# Receipt Carbon Analyzer - Makefile
# EU-Compliant Environmental Impact Assessment Tool

.PHONY: help install test lint format clean docker build deploy validate compliance

# Default target
help:
	@echo "🌍 Receipt Carbon Analyzer - EU-Compliant Environmental Impact Assessment Tool"
	@echo "=================================================================="
	@echo ""
	@echo "Available targets:"
	@echo "  install     - Install dependencies and setup environment"
	@echo "  test        - Run test suite"
	@echo "  lint        - Run linting checks"
	@echo "  format      - Format code with black"
	@echo "  clean       - Clean temporary files"
	@echo "  docker      - Build Docker image"
	@echo "  build       - Build package"
	@echo "  deploy      - Deploy application"
	@echo "  validate    - Validate EU compliance"
	@echo "  compliance  - Run full compliance check"
	@echo "  docs        - Generate documentation"
	@echo "  web         - Start web interface"
	@echo ""

# Installation
install:
	@echo "🔧 Installing dependencies..."
	python -m venv venv
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r requirements.txt
	. venv/bin/activate && python -m spacy download en_core_web_sm
	@echo "✅ Installation complete!"

# Test suite
test:
	@echo "🧪 Running test suite..."
	. venv/bin/activate && pytest tests/ -v --cov=receipt_carbon_analyzer --cov-report=html --cov-report=term
	@echo "✅ Tests complete!"

# Linting
lint:
	@echo "🔍 Running linting checks..."
	. venv/bin/activate && flake8 receipt_carbon_analyzer.py tests/ --max-line-length=100
	. venv/bin/activate && mypy receipt_carbon_analyzer.py --ignore-missing-imports
	@echo "✅ Linting complete!"

# Code formatting
format:
	@echo "🎨 Formatting code..."
	. venv/bin/activate && black receipt_carbon_analyzer.py tests/ --line-length=100
	@echo "✅ Formatting complete!"

# Clean temporary files
clean:
	@echo "🧹 Cleaning temporary files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/
	rm -rf dist/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	@echo "✅ Cleanup complete!"

# Docker operations
docker:
	@echo "🐳 Building Docker image..."
	docker build -t receipt-carbon-analyzer:latest .
	@echo "✅ Docker image built!"

docker-run:
	@echo "🐳 Running Docker container..."
	docker run -p 5000:5000 -v $(PWD)/data:/app/data receipt-carbon-analyzer:latest

# Package building
build:
	@echo "📦 Building package..."
	. venv/bin/activate && python setup.py sdist bdist_wheel
	@echo "✅ Package built!"

# Deployment
deploy:
	@echo "🚀 Deploying application..."
	@echo "Deployment steps would go here..."
	@echo "✅ Deployment complete!"

# EU Compliance validation
validate:
	@echo "🇪🇺 Validating EU compliance..."
	. venv/bin/activate && python scripts/validate_eu_standards.py --verbose
	@echo "✅ EU compliance validation complete!"

# GDPR compliance check
gdpr:
	@echo "🔒 Checking GDPR compliance..."
	. venv/bin/activate && python scripts/gdpr_compliance.py --verbose
	@echo "✅ GDPR compliance check complete!"

# Full compliance check
compliance: validate gdpr
	@echo "✅ Full compliance check complete!"

# Documentation
docs:
	@echo "📚 Generating documentation..."
	. venv/bin/activate && sphinx-build -b html docs/ docs/_build/html
	@echo "✅ Documentation generated!"

# Web interface
web:
	@echo "🌐 Starting web interface..."
	. venv/bin/activate && python web_interface/app.py

# Development setup
dev-setup: install
	@echo "🛠️ Setting up development environment..."
	. venv/bin/activate && python scripts/setup_environment.py
	@echo "✅ Development setup complete!"

# Production setup
prod-setup: install
	@echo "🏭 Setting up production environment..."
	. venv/bin/activate && python scripts/setup_environment.py
	@echo "✅ Production setup complete!"

# Security scan
security:
	@echo "🔐 Running security scan..."
	. venv/bin/activate && bandit -r receipt_carbon_analyzer.py
	. venv/bin/activate && safety check
	@echo "✅ Security scan complete!"

# Performance test
perf:
	@echo "⚡ Running performance tests..."
	. venv/bin/activate && pytest tests/test_integration.py::TestPerformanceIntegration -v
	@echo "✅ Performance tests complete!"

# Full CI pipeline
ci: clean install lint test security validate
	@echo "✅ Full CI pipeline complete!"

# Quick start
quick-start: install
	@echo "🚀 Quick start setup..."
	. venv/bin/activate && python scripts/setup_environment.py
	@echo "✅ Quick start complete!"
	@echo ""
	@echo "To get started:"
	@echo "  make web          # Start web interface"
	@echo "  make test         # Run tests"
	@echo "  make validate     # Check EU compliance"

# Help for specific targets
help-install:
	@echo "Installation help:"
	@echo "  make install      - Install all dependencies"
	@echo "  make dev-setup    - Setup development environment"
	@echo "  make prod-setup   - Setup production environment"

help-test:
	@echo "Testing help:"
	@echo "  make test         - Run all tests"
	@echo "  make perf         - Run performance tests"
	@echo "  make security     - Run security tests"

help-compliance:
	@echo "Compliance help:"
	@echo "  make validate     - Validate EU standards"
	@echo "  make gdpr         - Check GDPR compliance"
	@echo "  make compliance   - Run full compliance check"
