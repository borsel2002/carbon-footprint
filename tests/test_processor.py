#!/usr/bin/env python3
"""
Test suite for ReceiptProcessor class
EU-Compliant Environmental Impact Assessment Tool
"""

import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import numpy as np
from PIL import Image

# Import the module under test
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from receipt_carbon_analyzer import ReceiptProcessor, ReceiptItem, Receipt, CarbonFootprintDatabase

class TestCarbonFootprintDatabase:
    """Test cases for CarbonFootprintDatabase class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.db = CarbonFootprintDatabase()
    
    def test_database_initialization(self):
        """Test database initialization"""
        assert self.db is not None
        assert len(self.db.footprint_data) > 0
        assert len(self.db.receipt_mappings) > 0
        assert len(self.db.categories) > 0
    
    def test_get_carbon_footprint_direct_match(self):
        """Test direct carbon footprint lookup"""
        # Test known items
        assert self.db.get_carbon_footprint("apple") == 0.4
        assert self.db.get_carbon_footprint("beef") == 27.0
        assert self.db.get_carbon_footprint("milk") == 1.9
    
    def test_get_carbon_footprint_mapping(self):
        """Test carbon footprint lookup with receipt mappings"""
        # Test mapped items
        assert self.db.get_carbon_footprint("grnd_beef") == 27.0
        assert self.db.get_carbon_footprint("whl_milk") == 1.9
        assert self.db.get_carbon_footprint("org_banana") == 0.7
    
    def test_get_carbon_footprint_fuzzy_match(self):
        """Test fuzzy matching for carbon footprint"""
        # Test fuzzy matches
        assert self.db.get_carbon_footprint("apples") == 0.4
        assert self.db.get_carbon_footprint("ground_beef") == 27.0
        assert self.db.get_carbon_footprint("whole_milk") == 1.9
    
    def test_get_carbon_footprint_unknown_item(self):
        """Test handling of unknown items"""
        assert self.db.get_carbon_footprint("unknown_item") is None
        assert self.db.get_carbon_footprint("") is None
        assert self.db.get_carbon_footprint(None) is None
    
    def test_clean_item_name(self):
        """Test item name cleaning"""
        assert self.db._clean_item_name("Apple") == "apple"
        assert self.db._clean_item_name("Ground Beef") == "ground_beef"
        assert self.db._clean_item_name("Whole Milk 2%") == "whole_milk_2%"
        assert self.db._clean_item_name("") == ""
    
    def test_get_category(self):
        """Test category assignment"""
        assert self.db.get_category("apple") == "produce"
        assert self.db.get_category("beef") == "meat"
        assert self.db.get_category("milk") == "dairy"
        assert self.db.get_category("bread") == "pantry"
        assert self.db.get_category("unknown") == "other"

class TestReceiptItem:
    """Test cases for ReceiptItem dataclass"""
    
    def test_receipt_item_creation(self):
        """Test ReceiptItem creation"""
        item = ReceiptItem(
            name="apple",
            price=2.50,
            quantity=1.0,
            unit="kg",
            carbon_footprint=0.4,
            category="produce"
        )
        
        assert item.name == "apple"
        assert item.price == 2.50
        assert item.quantity == 1.0
        assert item.unit == "kg"
        assert item.carbon_footprint == 0.4
        assert item.category == "produce"
    
    def test_receipt_item_optional_fields(self):
        """Test ReceiptItem with optional fields"""
        item = ReceiptItem(name="apple", price=2.50)
        
        assert item.name == "apple"
        assert item.price == 2.50
        assert item.quantity is None
        assert item.unit is None
        assert item.carbon_footprint is None
        assert item.category is None

class TestReceipt:
    """Test cases for Receipt dataclass"""
    
    def test_receipt_creation(self):
        """Test Receipt creation"""
        items = [
            ReceiptItem(name="apple", price=2.50, carbon_footprint=0.4),
            ReceiptItem(name="milk", price=3.00, carbon_footprint=1.9)
        ]
        
        receipt = Receipt(
            store_name="Test Store",
            date="2024-01-15",
            items=items,
            total_amount=5.50,
            total_carbon_footprint=2.3,
            impact_rating="🟡 MODERATE IMPACT"
        )
        
        assert receipt.store_name == "Test Store"
        assert receipt.date == "2024-01-15"
        assert len(receipt.items) == 2
        assert receipt.total_amount == 5.50
        assert receipt.total_carbon_footprint == 2.3
        assert receipt.impact_rating == "🟡 MODERATE IMPACT"

class TestReceiptProcessor:
    """Test cases for ReceiptProcessor class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    def test_processor_initialization(self):
        """Test processor initialization"""
        assert self.processor is not None
        assert self.processor.carbon_db is not None
        assert self.processor.verbose is False
    
    def test_clean_receipt_item_name(self):
        """Test receipt item name cleaning"""
        # Test various receipt item name formats
        assert self.processor._clean_receipt_item_name("1 Apple") == "Apple"
        assert self.processor._clean_receipt_item_name("2@ 3.50 Milk") == "2@ 3.50 Milk"
        assert self.processor._clean_receipt_item_name("*** Bread ***") == "Bread"
        assert self.processor._clean_receipt_item_name("  Multiple   Spaces  ") == "Multiple Spaces"
    
    def test_get_impact_rating(self):
        """Test impact rating calculation"""
        assert self.processor._get_impact_rating(3.0) == "🟢 LOW IMPACT"
        assert self.processor._get_impact_rating(10.0) == "🟡 MODERATE IMPACT"
        assert self.processor._get_impact_rating(20.0) == "🟠 HIGH IMPACT"
        assert self.processor._get_impact_rating(35.0) == "🔴 VERY HIGH IMPACT"
    
    def test_calculate_carbon_footprints(self):
        """Test carbon footprint calculation"""
        items = [
            ReceiptItem(name="apple", price=2.50),
            ReceiptItem(name="beef", price=15.00),
            ReceiptItem(name="unknown_item", price=5.00)
        ]
        
        total_footprint = self.processor.calculate_carbon_footprints(items)
        
        # Should calculate footprints for known items
        assert total_footprint > 0
        assert items[0].carbon_footprint == 0.4  # apple
        assert items[1].carbon_footprint == 27.0  # beef
        assert items[2].carbon_footprint is None  # unknown item
    
    def test_parse_receipt_items(self):
        """Test receipt text parsing"""
        sample_text = """
        Test Store
        123 Main Street
        Date: 15/01/2024
        
        Apple        2.50
        Milk         3.00
        Bread        1.50
        
        TOTAL       7.00
        """
        
        items, store_name, date, total = self.processor.parse_receipt_items(sample_text)
        
        assert len(items) >= 3
        assert store_name == "Test Store"
        assert date == "15/01/2024"
        assert total == 7.00
        
        # Check that items were parsed correctly
        item_names = [item.name for item in items]
        assert "Apple" in item_names
        assert "Milk" in item_names
        assert "Bread" in item_names
    
    @patch('cv2.imread')
    @patch('pytesseract.image_to_string')
    def test_extract_text_from_receipt(self, mock_tesseract, mock_imread):
        """Test text extraction from receipt image"""
        # Mock OpenCV and Tesseract
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_tesseract.return_value = "Test Store\nApple 2.50\nMilk 3.00\nTOTAL 5.50"
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            text = self.processor.extract_text_from_receipt(tmp_path)
            assert "Test Store" in text
            assert "Apple 2.50" in text
            assert "TOTAL 5.50" in text
        finally:
            os.unlink(tmp_path)
    
    @patch('cv2.imread')
    def test_preprocess_image(self, mock_imread):
        """Test image preprocessing"""
        # Mock OpenCV
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            processed_img = self.processor.preprocess_image(tmp_path)
            assert isinstance(processed_img, Image.Image)
        finally:
            os.unlink(tmp_path)
    
    def test_process_receipt_image_invalid_path(self):
        """Test processing with invalid image path"""
        with pytest.raises(Exception):
            self.processor.process_receipt_image("nonexistent_image.jpg")
    
    @patch('cv2.imread')
    @patch('pytesseract.image_to_string')
    def test_process_receipt_image_success(self, mock_tesseract, mock_imread):
        """Test successful receipt processing"""
        # Mock OpenCV and Tesseract
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_tesseract.return_value = """
        Test Store
        Date: 15/01/2024
        Apple        2.50
        Milk         3.00
        TOTAL       5.50
        """
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            receipt = self.processor.process_receipt_image(tmp_path)
            
            assert isinstance(receipt, Receipt)
            assert receipt.store_name == "Test Store"
            assert receipt.date == "15/01/2024"
            assert receipt.total_amount == 5.50
            assert len(receipt.items) >= 2
        finally:
            os.unlink(tmp_path)
    
    def test_save_results(self):
        """Test saving results to JSON"""
        items = [
            ReceiptItem(name="apple", price=2.50, carbon_footprint=0.4),
            ReceiptItem(name="milk", price=3.00, carbon_footprint=1.9)
        ]
        
        receipt = Receipt(
            store_name="Test Store",
            date="2024-01-15",
            items=items,
            total_amount=5.50,
            total_carbon_footprint=2.3,
            impact_rating="🟡 MODERATE IMPACT"
        )
        
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            self.processor.save_results(receipt, tmp_path)
            
            # Verify file was created and contains expected data
            assert os.path.exists(tmp_path)
            
            import json
            with open(tmp_path, 'r') as f:
                data = json.load(f)
            
            assert data['store_name'] == "Test Store"
            assert data['total_amount'] == 5.50
            assert data['total_carbon_footprint'] == 2.3
            assert len(data['items']) == 2
        finally:
            os.unlink(tmp_path)

class TestIntegration:
    """Integration tests for the complete workflow"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    @patch('cv2.imread')
    @patch('pytesseract.image_to_string')
    def test_complete_workflow(self, mock_tesseract, mock_imread):
        """Test complete receipt processing workflow"""
        # Mock OpenCV and Tesseract
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_tesseract.return_value = """
        Organic Market
        Date: 15/01/2024
        
        Organic Apple    2.50
        Whole Milk       3.00
        Whole Wheat Bread 2.00
        Ground Beef      12.00
        
        TOTAL           19.50
        """
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            # Process receipt
            receipt = self.processor.process_receipt_image(tmp_path)
            
            # Verify basic receipt data
            assert receipt.store_name == "Organic Market"
            assert receipt.date == "15/01/2024"
            assert receipt.total_amount == 19.50
            assert len(receipt.items) >= 4
            
            # Verify carbon footprints were calculated
            total_footprint = sum(item.carbon_footprint or 0 for item in receipt.items)
            assert total_footprint > 0
            
            # Verify impact rating
            assert receipt.impact_rating in ["🟢 LOW IMPACT", "🟡 MODERATE IMPACT", "🟠 HIGH IMPACT", "🔴 VERY HIGH IMPACT"]
            
        finally:
            os.unlink(tmp_path)

# Test fixtures and utilities
@pytest.fixture
def sample_receipt_text():
    """Sample receipt text for testing"""
    return """
    Test Store
    123 Main Street
    Phone: (555) 123-4567
    
    Date: 15/01/2024
    Time: 14:30
    
    Apple (organic)     2.50
    Milk (whole)        3.00
    Bread (wheat)       2.00
    Ground Beef         8.50
    Rice (brown)        4.00
    
    Subtotal           20.00
    Tax                 1.60
    TOTAL             21.60
    
    Thank you for shopping!
    """

@pytest.fixture
def sample_receipt_items():
    """Sample receipt items for testing"""
    return [
        ReceiptItem(name="apple", price=2.50, carbon_footprint=0.4, category="produce"),
        ReceiptItem(name="milk", price=3.00, carbon_footprint=1.9, category="dairy"),
        ReceiptItem(name="bread", price=2.00, carbon_footprint=1.6, category="pantry"),
        ReceiptItem(name="ground_beef", price=8.50, carbon_footprint=27.0, category="meat"),
        ReceiptItem(name="rice", price=4.00, carbon_footprint=2.7, category="pantry")
    ]

# Performance tests
class TestPerformance:
    """Performance tests for the processor"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    def test_large_receipt_processing(self):
        """Test processing of large receipts"""
        # Create a large receipt text
        large_text = "Test Store\nDate: 15/01/2024\n"
        for i in range(100):
            large_text += f"Item {i:03d} {i * 0.1:.2f}\n"
        large_text += "TOTAL 50.00"
        
        items, store_name, date, total = self.processor.parse_receipt_items(large_text)
        
        assert len(items) == 100
        assert store_name == "Test Store"
        assert total == 50.00
    
    def test_carbon_footprint_calculation_performance(self):
        """Test carbon footprint calculation performance"""
        # Create many items
        items = []
        for i in range(1000):
            items.append(ReceiptItem(name="apple", price=1.0))
        
        import time
        start_time = time.time()
        total_footprint = self.processor.calculate_carbon_footprints(items)
        end_time = time.time()
        
        # Should complete in reasonable time (< 1 second)
        assert (end_time - start_time) < 1.0
        assert total_footprint > 0

if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
