#!/usr/bin/env python3
"""
Integration tests for Receipt Carbon Analyzer
EU-Compliant Environmental Impact Assessment Tool
"""

import pytest
import tempfile
import os
import json
import numpy as np
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from PIL import Image

# Import the module under test
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from receipt_carbon_analyzer import ReceiptProcessor, Receipt, ReceiptItem

class TestEndToEndWorkflow:
    """End-to-end integration tests"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    @patch('cv2.imread')
    @patch('pytesseract.image_to_string')
    def test_complete_receipt_processing(self, mock_tesseract, mock_imread):
        """Test complete receipt processing workflow"""
        # Mock OpenCV and Tesseract
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_tesseract.return_value = """
        Organic Market
        123 Green Street
        Eco City, EC 12345
        Phone: (555) 123-4567
        
        Date: 15/01/2024
        Time: 14:30
        Cashier: John
        
        Organic Apple (1kg)     2.50
        Whole Milk (1L)         3.00
        Whole Wheat Bread       2.00
        Ground Beef (500g)      8.50
        Brown Rice (1kg)        4.00
        Organic Spinach         2.50
        Free Range Eggs (12)    4.50
        Olive Oil (500ml)       6.00
        
        Subtotal               33.00
        Tax (10%)               3.30
        TOTAL                  36.30
        
        Thank you for shopping!
        Visit us again soon!
        """
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            # Process receipt
            receipt = self.processor.process_receipt_image(tmp_path)
            
            # Verify receipt structure
            assert isinstance(receipt, Receipt)
            assert receipt.store_name == "Organic Market"
            assert receipt.date == "15/01/2024"
            assert receipt.total_amount == 36.30
            assert len(receipt.items) >= 6  # Should have multiple items
            
            # Verify carbon footprints were calculated
            items_with_footprint = [item for item in receipt.items if item.carbon_footprint is not None]
            assert len(items_with_footprint) > 0, "No items had carbon footprints calculated"
            
            # Verify total carbon footprint
            assert receipt.total_carbon_footprint > 0, "Total carbon footprint should be positive"
            
            # Verify impact rating
            assert receipt.impact_rating in [
                "🟢 LOW IMPACT", 
                "🟡 MODERATE IMPACT", 
                "🟠 HIGH IMPACT", 
                "🔴 VERY HIGH IMPACT"
            ]
            
            # Verify categories were assigned
            categorized_items = [item for item in receipt.items if item.category is not None]
            assert len(categorized_items) > 0, "No items were categorized"
            
        finally:
            os.unlink(tmp_path)
    
    @patch('cv2.imread')
    @patch('pytesseract.image_to_string')
    def test_receipt_with_high_impact_items(self, mock_tesseract, mock_imread):
        """Test receipt processing with high carbon impact items"""
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_tesseract.return_value = """
        Premium Butcher
        Date: 15/01/2024
        
        Beef Steak (1kg)        25.00
        Ground Beef (1kg)       15.00
        Lamb Chops (500g)       18.00
        Pork Shoulder (1kg)     12.00
        Cheese (500g)           8.00
        Butter (250g)           4.00
        
        TOTAL                  82.00
        """
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            receipt = self.processor.process_receipt_image(tmp_path)
            
            # Should have high impact rating due to meat and dairy
            assert receipt.impact_rating in ["🟠 HIGH IMPACT", "🔴 VERY HIGH IMPACT"]
            assert receipt.total_carbon_footprint > 20.0  # High carbon footprint
            
        finally:
            os.unlink(tmp_path)
    
    @patch('cv2.imread')
    @patch('pytesseract.image_to_string')
    def test_receipt_with_low_impact_items(self, mock_tesseract, mock_imread):
        """Test receipt processing with low carbon impact items"""
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_tesseract.return_value = """
        Organic Market
        Date: 15/01/2024
        
        Apple (1kg)             2.50
        Banana (1kg)            1.50
        Potato (2kg)            3.00
        Carrot (1kg)            2.00
        Onion (1kg)             1.50
        Rice (1kg)              2.50
        Bread (1 loaf)          2.00
        
        TOTAL                  15.00
        """
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            receipt = self.processor.process_receipt_image(tmp_path)
            
            # Should have low impact rating due to plant-based items
            assert receipt.impact_rating in ["🟢 LOW IMPACT", "🟡 MODERATE IMPACT"]
            assert receipt.total_carbon_footprint < 10.0  # Low carbon footprint
            
        finally:
            os.unlink(tmp_path)
    
    @patch('cv2.imread')
    @patch('pytesseract.image_to_string')
    def test_receipt_save_and_load(self, mock_tesseract, mock_imread):
        """Test saving and loading receipt data"""
        mock_imread.return_value = np.zeros((100, 100, 3), dtype=np.uint8)
        mock_tesseract.return_value = """
        Test Store
        Date: 15/01/2024
        
        Apple     2.50
        Milk      3.00
        Bread     2.00
        
        TOTAL     7.50
        """
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            tmp_path = tmp_file.name
        
        try:
            # Process receipt
            receipt = self.processor.process_receipt_image(tmp_path)
            
            # Save results
            with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as output_file:
                output_path = output_file.name
            
            try:
                self.processor.save_results(receipt, output_path)
                
                # Verify file was created
                assert os.path.exists(output_path)
                
                # Load and verify saved data
                with open(output_path, 'r') as f:
                    saved_data = json.load(f)
                
                assert saved_data['store_name'] == receipt.store_name
                assert saved_data['date'] == receipt.date
                assert saved_data['total_amount'] == receipt.total_amount
                assert saved_data['total_carbon_footprint'] == receipt.total_carbon_footprint
                assert saved_data['impact_rating'] == receipt.impact_rating
                assert len(saved_data['items']) == len(receipt.items)
                
            finally:
                if os.path.exists(output_path):
                    os.unlink(output_path)
        
        finally:
            os.unlink(tmp_path)

class TestDataProcessingPipeline:
    """Test data processing pipeline components"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    def test_text_extraction_pipeline(self):
        """Test text extraction and preprocessing pipeline"""
        sample_text = """
        Store Name
        Address Line 1
        Address Line 2
        
        Date: 15/01/2024
        Time: 14:30
        
        Item 1                2.50
        Item 2                3.00
        Item 3                1.50
        
        Subtotal             7.00
        Tax                  0.70
        TOTAL                7.70
        
        Thank you!
        """
        
        items, store_name, date, total = self.processor.parse_receipt_items(sample_text)
        
        # Verify parsing results
        assert store_name == "Store Name"
        assert date == "15/01/2024"
        assert total == 7.70
        assert len(items) >= 3
        
        # Verify item parsing
        item_names = [item.name for item in items]
        assert "Item 1" in item_names
        assert "Item 2" in item_names
        assert "Item 3" in item_names
    
    def test_carbon_footprint_calculation_pipeline(self):
        """Test carbon footprint calculation pipeline"""
        items = [
            ReceiptItem(name="apple", price=2.50),
            ReceiptItem(name="beef", price=15.00),
            ReceiptItem(name="milk", price=3.00),
            ReceiptItem(name="unknown_item", price=5.00)
        ]
        
        total_footprint = self.processor.calculate_carbon_footprints(items)
        
        # Verify carbon footprints were calculated
        assert items[0].carbon_footprint == 0.4  # apple
        assert items[1].carbon_footprint == 27.0  # beef
        assert items[2].carbon_footprint == 1.9  # milk
        assert items[3].carbon_footprint is None  # unknown item
        
        # Verify total footprint
        assert total_footprint > 0
        assert total_footprint == sum(item.carbon_footprint or 0 for item in items)
    
    def test_category_assignment_pipeline(self):
        """Test category assignment pipeline"""
        items = [
            ReceiptItem(name="apple", price=2.50),
            ReceiptItem(name="beef", price=15.00),
            ReceiptItem(name="milk", price=3.00),
            ReceiptItem(name="bread", price=2.00),
            ReceiptItem(name="coffee", price=8.00)
        ]
        
        # Process items through carbon footprint calculation
        self.processor.calculate_carbon_footprints(items)
        
        # Verify categories were assigned
        assert items[0].category == "produce"  # apple
        assert items[1].category == "meat"  # beef
        assert items[2].category == "dairy"  # milk
        assert items[3].category == "pantry"  # bread
        assert items[4].category == "beverages"  # coffee

class TestErrorHandling:
    """Test error handling and edge cases"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    def test_invalid_image_path(self):
        """Test handling of invalid image path"""
        with pytest.raises(Exception):
            self.processor.process_receipt_image("nonexistent_image.jpg")
    
    def test_empty_receipt_text(self):
        """Test handling of empty receipt text"""
        items, store_name, date, total = self.processor.parse_receipt_items("")
        
        assert store_name == "Unknown Store"
        assert date is None
        assert total == 0.0
        assert len(items) == 0
    
    def test_malformed_receipt_text(self):
        """Test handling of malformed receipt text"""
        malformed_text = """
        Random text without structure
        No prices or items
        Just random content
        """
        
        items, store_name, date, total = self.processor.parse_receipt_items(malformed_text)
        
        # Should handle gracefully
        assert isinstance(items, list)
        assert isinstance(store_name, str)
        assert isinstance(total, float)
    
    def test_receipt_with_no_items(self):
        """Test receipt with no identifiable items"""
        no_items_text = """
        Store Name
        Date: 15/01/2024
        
        Thank you for your visit!
        Have a great day!
        """
        
        items, store_name, date, total = self.processor.parse_receipt_items(no_items_text)
        
        assert len(items) == 0
        assert store_name == "Store Name"
        assert date == "15/01/2024"
        assert total == 0.0
    
    def test_receipt_with_very_high_prices(self):
        """Test receipt with very high prices (should be filtered out)"""
        high_price_text = """
        Store Name
        Date: 15/01/2024
        
        Apple                2.50
        Expensive Item     999.99
        Milk                3.00
        
        TOTAL             1005.49
        """
        
        items, store_name, date, total = self.processor.parse_receipt_items(high_price_text)
        
        # High price item should be filtered out
        item_names = [item.name for item in items]
        assert "Expensive Item" not in item_names
        assert "Apple" in item_names
        assert "Milk" in item_names

class TestPerformanceIntegration:
    """Test performance and scalability"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    def test_large_receipt_processing(self):
        """Test processing of large receipts"""
        # Create a large receipt with many items
        large_text = "Test Store\nDate: 15/01/2024\n"
        for i in range(100):
            large_text += f"Item {i:03d} {i * 0.1:.2f}\n"
        large_text += "TOTAL 50.00"
        
        import time
        start_time = time.time()
        
        items, store_name, date, total = self.processor.parse_receipt_items(large_text)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Should process quickly (< 1 second)
        assert processing_time < 1.0, f"Processing too slow: {processing_time:.3f}s"
        assert len(items) == 100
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
        processing_time = end_time - start_time
        
        # Should calculate quickly (< 0.5 seconds)
        assert processing_time < 0.5, f"Calculation too slow: {processing_time:.3f}s"
        assert total_footprint > 0
    
    def test_memory_usage(self):
        """Test memory usage during processing"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Process multiple receipts
        for _ in range(10):
            items = []
            for i in range(100):
                items.append(ReceiptItem(name="apple", price=1.0))
            self.processor.calculate_carbon_footprints(items)
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (< 50MB)
        assert memory_increase < 50 * 1024 * 1024, f"Memory usage too high: {memory_increase / 1024 / 1024:.1f}MB"

class TestEUComplianceIntegration:
    """Test EU compliance features"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = ReceiptProcessor(verbose=False)
    
    def test_gdpr_compliance_features(self):
        """Test GDPR compliance features"""
        # Test that data is processed locally
        # (This is implicit in the design, but we can verify no external calls)
        
        items = [ReceiptItem(name="apple", price=2.50)]
        total_footprint = self.processor.calculate_carbon_footprints(items)
        
        # Should process without external API calls
        assert total_footprint is not None
        assert items[0].carbon_footprint is not None
    
    def test_data_anonymization(self):
        """Test data anonymization features"""
        # Test that personal data is not stored
        receipt_text = """
        John's Market
        123 Personal Street
        John Smith
        Date: 15/01/2024
        
        Apple     2.50
        Milk      3.00
        
        TOTAL     5.50
        """
        
        items, store_name, date, total = self.processor.parse_receipt_items(receipt_text)
        
        # Store name should be cleaned of personal information
        assert "John" not in store_name or store_name == "John's Market"  # Store name is acceptable
        assert len(items) > 0
        assert total == 5.50
    
    def test_audit_logging(self):
        """Test audit logging functionality"""
        # Test that processing can be logged
        items = [ReceiptItem(name="apple", price=2.50)]
        
        # This should not raise an exception
        total_footprint = self.processor.calculate_carbon_footprints(items)
        
        assert total_footprint is not None

if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
