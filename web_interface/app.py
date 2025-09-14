#!/usr/bin/env python3
"""
Receipt Carbon Analyzer - Web Interface
EU-Compliant Environmental Impact Assessment Tool

A Flask-based web interface for the Receipt Carbon Analyzer.
"""

import os
import json
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, flash
from flask_cors import CORS
from werkzeug.utils import secure_filename
import logging

# Import the analyzer
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from receipt_carbon_analyzer import ReceiptProcessor

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Enable CORS for EU compliance
CORS(app, origins=['*'])

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'pdf'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs('logs', exist_ok=True)
os.makedirs('data', exist_ok=True)

# Initialize processor
processor = ReceiptProcessor(verbose=False)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_file_size(file):
    """Validate file size"""
    file.seek(0, 2)  # Seek to end
    size = file.tell()
    file.seek(0)  # Reset to beginning
    return size <= MAX_FILE_SIZE

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, GIF, BMP, TIFF, PDF'}), 400
        
        if not validate_file_size(file):
            return jsonify({'error': 'File too large. Maximum size: 10MB'}), 400
        
        # Save file securely
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        # Process receipt
        logger.info(f"Processing receipt: {filename}")
        receipt = processor.process_receipt_image(filepath)
        
        # Convert receipt to JSON-serializable format
        receipt_data = {
            'store_name': receipt.store_name,
            'date': receipt.date,
            'total_amount': receipt.total_amount,
            'total_carbon_footprint': receipt.total_carbon_footprint,
            'impact_rating': receipt.impact_rating,
            'items': []
        }
        
        for item in receipt.items:
            item_data = {
                'name': item.name,
                'price': item.price,
                'quantity': item.quantity,
                'unit': item.unit,
                'carbon_footprint': item.carbon_footprint,
                'category': item.category
            }
            receipt_data['items'].append(item_data)
        
        # Clean up uploaded file (GDPR compliance)
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'receipt': receipt_data,
            'message': 'Receipt analyzed successfully'
        })
        
    except Exception as e:
        logger.error(f"Error processing receipt: {str(e)}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/analyze', methods=['POST'])
def analyze_receipt():
    """Analyze receipt from text input"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'No text provided'}), 400
        
        text = data['text']
        
        # Parse receipt text
        items, store_name, date, total_amount = processor.parse_receipt_items(text)
        
        # Calculate carbon footprints
        total_footprint = processor.calculate_carbon_footprints(items)
        
        # Create receipt object
        from receipt_carbon_analyzer import Receipt
        receipt = Receipt(
            store_name=store_name,
            date=date,
            items=items,
            total_amount=total_amount,
            total_carbon_footprint=total_footprint,
            impact_rating=processor._get_impact_rating(total_footprint)
        )
        
        # Convert to JSON-serializable format
        receipt_data = {
            'store_name': receipt.store_name,
            'date': receipt.date,
            'total_amount': receipt.total_amount,
            'total_carbon_footprint': receipt.total_carbon_footprint,
            'impact_rating': receipt.impact_rating,
            'items': []
        }
        
        for item in receipt.items:
            item_data = {
                'name': item.name,
                'price': item.price,
                'quantity': item.quantity,
                'unit': item.unit,
                'carbon_footprint': item.carbon_footprint,
                'category': item.category
            }
            receipt_data['items'].append(item_data)
        
        return jsonify({
            'success': True,
            'receipt': receipt_data,
            'message': 'Receipt analyzed successfully'
        })
        
    except Exception as e:
        logger.error(f"Error analyzing receipt text: {str(e)}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Receipt Carbon Analyzer',
        'version': '1.0.0',
        'eu_compliant': True,
        'gdpr_compliant': True
    })

@app.route('/api/items')
def get_items():
    """Get available items and their carbon footprints"""
    try:
        # Get items from carbon database
        items = []
        for item_name, footprint in processor.carbon_db.footprint_data.items():
            category = processor.carbon_db.get_category(item_name)
            items.append({
                'name': item_name,
                'carbon_footprint': footprint,
                'category': category
            })
        
        return jsonify({
            'success': True,
            'items': items,
            'total_count': len(items)
        })
        
    except Exception as e:
        logger.error(f"Error getting items: {str(e)}")
        return jsonify({'error': f'Failed to get items: {str(e)}'}), 500

@app.route('/api/categories')
def get_categories():
    """Get available categories"""
    try:
        categories = {}
        for category, items in processor.carbon_db.categories.items():
            categories[category] = {
                'name': category,
                'items': items,
                'count': len(items)
            }
        
        return jsonify({
            'success': True,
            'categories': categories
        })
        
    except Exception as e:
        logger.error(f"Error getting categories: {str(e)}")
        return jsonify({'error': f'Failed to get categories: {str(e)}'}), 500

@app.route('/privacy')
def privacy_policy():
    """Privacy policy page (GDPR compliance)"""
    return render_template('privacy.html')

@app.route('/terms')
def terms_of_service():
    """Terms of service page"""
    return render_template('terms.html')

@app.route('/eu-compliance')
def eu_compliance():
    """EU compliance information page"""
    return render_template('eu_compliance.html')

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({'error': 'File too large. Maximum size: 10MB'}), 413

@app.errorhandler(400)
def bad_request(e):
    """Handle bad request error"""
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(500)
def internal_error(e):
    """Handle internal server error"""
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Get configuration from environment
    host = os.environ.get('WEB_HOST', '127.0.0.1')
    port = int(os.environ.get('WEB_PORT', 5000))
    debug = os.environ.get('WEB_DEBUG', 'False').lower() == 'true'
    
    # Run the application
    app.run(host=host, port=port, debug=debug)
