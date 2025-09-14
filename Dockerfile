# Receipt Carbon Analyzer - Docker Configuration
# EU-Compliant Environmental Impact Assessment Tool

FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgcc-s1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs data examples/sample_receipts examples/sample_outputs

# Set permissions
RUN chmod +x receipt_carbon_analyzer.py && \
    chmod +x scripts/*.sh && \
    chmod +x scripts/*.py

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash analyzer && \
    chown -R analyzer:analyzer /app
USER analyzer

# Expose port for web interface (optional)
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import receipt_carbon_analyzer; print('OK')" || exit 1

# Default command
CMD ["python", "receipt_carbon_analyzer.py", "--help"]

# Labels for EU compliance
LABEL maintainer="Environmental Technology Solutions <contact@envtech-solutions.eu>"
LABEL version="1.0.0"
LABEL description="EU-Compliant Receipt Carbon Footprint Analysis Tool"
LABEL eu.gdpr.compliant="true"
LABEL eu.green.deal.aligned="true"
LABEL eu.pef.methodology="true"
