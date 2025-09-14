#!/usr/bin/env python3
"""
Test suite for CarbonFootprintDatabase class
EU-Compliant Environmental Impact Assessment Tool
"""

import pytest
import sys
from pathlib import Path

# Import the module under test
sys.path.insert(0, str(Path(__file__).parent.parent))
from receipt_carbon_analyzer import CarbonFootprintDatabase

class TestCarbonFootprintDatabase:
    """Comprehensive test cases for CarbonFootprintDatabase class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.db = CarbonFootprintDatabase()
    
    def test_database_initialization(self):
        """Test database initialization and structure"""
        assert self.db is not None
        assert hasattr(self.db, 'footprint_data')
        assert hasattr(self.db, 'receipt_mappings')
        assert hasattr(self.db, 'categories')
        
        # Verify database has substantial data
        assert len(self.db.footprint_data) > 100
        assert len(self.db.receipt_mappings) > 20
        assert len(self.db.categories) > 5
    
    def test_footprint_data_structure(self):
        """Test footprint data structure and content"""
        # Test that all values are positive numbers
        for item, footprint in self.db.footprint_data.items():
            assert isinstance(item, str)
            assert isinstance(footprint, (int, float))
            assert footprint > 0
            assert footprint < 1000  # Reasonable upper bound
    
    def test_receipt_mappings_structure(self):
        """Test receipt mappings structure"""
        for key, value in self.db.receipt_mappings.items():
            assert isinstance(key, str)
            assert isinstance(value, str)
            assert len(key) > 0
            assert len(value) > 0
            # Mapped value should exist in footprint_data
            assert value in self.db.footprint_data
    
    def test_categories_structure(self):
        """Test categories structure"""
        for category, items in self.db.categories.items():
            assert isinstance(category, str)
            assert isinstance(items, list)
            assert len(items) > 0
            # All items in category should exist in footprint_data
            for item in items:
                assert item in self.db.footprint_data
    
    def test_get_carbon_footprint_direct_matches(self):
        """Test direct carbon footprint lookups"""
        test_cases = [
            ("apple", 0.4),
            ("beef", 27.0),
            ("milk", 1.9),
            ("bread", 1.6),
            ("rice", 2.7),
            ("chicken", 5.7),
            ("cheese", 13.5),
            ("eggs", 4.2),
            ("coffee", 16.9),
            ("chocolate", 18.7)
        ]
        
        for item, expected_footprint in test_cases:
            result = self.db.get_carbon_footprint(item)
            assert result == expected_footprint, f"Failed for {item}: expected {expected_footprint}, got {result}"
    
    def test_get_carbon_footprint_case_insensitive(self):
        """Test case insensitive lookups"""
        test_cases = [
            ("Apple", 0.4),
            ("BEEF", 27.0),
            ("MiLk", 1.9),
            ("Bread", 1.6),
            ("RICE", 2.7)
        ]
        
        for item, expected_footprint in test_cases:
            result = self.db.get_carbon_footprint(item)
            assert result == expected_footprint, f"Failed for {item}: expected {expected_footprint}, got {result}"
    
    def test_get_carbon_footprint_receipt_mappings(self):
        """Test carbon footprint lookups using receipt mappings"""
        test_cases = [
            ("grnd_beef", 27.0),
            ("grd_beef", 27.0),
            ("chkn_brst", 5.7),
            ("whl_milk", 1.9),
            ("wht_bread", 1.6),
            ("org_banana", 0.7),
            ("org_apple", 0.4),
            ("frzn_pizza", 3.8),
            ("coca_cola", 0.7),
            ("lays_chips", 3.5)
        ]
        
        for item, expected_footprint in test_cases:
            result = self.db.get_carbon_footprint(item)
            assert result == expected_footprint, f"Failed for {item}: expected {expected_footprint}, got {result}"
    
    def test_get_carbon_footprint_fuzzy_matches(self):
        """Test fuzzy matching for carbon footprint"""
        test_cases = [
            ("apples", 0.4),  # Plural form
            ("ground_beef", 27.0),  # Underscore form
            ("whole_milk", 1.9),  # Full form
            ("white_bread", 1.6),  # Full form
            ("brown_rice", 2.7),  # Full form
            ("chicken_breast", 5.7),  # Full form
            ("cheddar_cheese", 13.5),  # Full form
            ("coffee_beans", 16.9),  # Full form
            ("dark_chocolate", 18.7)  # Full form
        ]
        
        for item, expected_footprint in test_cases:
            result = self.db.get_carbon_footprint(item)
            assert result == expected_footprint, f"Failed for {item}: expected {expected_footprint}, got {result}"
    
    def test_get_carbon_footprint_unknown_items(self):
        """Test handling of unknown items"""
        unknown_items = [
            "unknown_item",
            "nonexistent_product",
            "xyz123",
            "",
            None,
            "   ",
            "a",  # Too short
            "very_long_item_name_that_does_not_exist_in_database"
        ]
        
        for item in unknown_items:
            result = self.db.get_carbon_footprint(item)
            assert result is None, f"Expected None for {item}, got {result}"
    
    def test_clean_item_name(self):
        """Test item name cleaning functionality"""
        test_cases = [
            ("Apple", "apple"),
            ("Ground Beef", "ground_beef"),
            ("Whole Milk 2%", "whole_milk_2%"),
            ("Organic Banana", "organic_banana"),
            ("Coca-Cola", "coca_cola"),
            ("Lay's Chips", "lay_s_chips"),
            ("", ""),
            ("   ", ""),
            ("Multiple   Spaces", "multiple___spaces"),
            ("Special@Chars#", "special_chars_"),
            ("UPPERCASE", "uppercase"),
            ("Mixed_Case", "mixed_case")
        ]
        
        for input_name, expected_output in test_cases:
            result = self.db._clean_item_name(input_name)
            assert result == expected_output, f"Failed for '{input_name}': expected '{expected_output}', got '{result}'"
    
    def test_get_category(self):
        """Test category assignment functionality"""
        test_cases = [
            ("apple", "produce"),
            ("banana", "produce"),
            ("tomato", "produce"),
            ("beef", "meat"),
            ("chicken", "meat"),
            ("fish", "meat"),
            ("milk", "dairy"),
            ("cheese", "dairy"),
            ("eggs", "dairy"),
            ("bread", "pantry"),
            ("rice", "pantry"),
            ("pasta", "pantry"),
            ("coffee", "beverages"),
            ("tea", "beverages"),
            ("soda", "beverages"),
            ("chips", "processed"),
            ("cookies", "processed"),
            ("candy", "processed"),
            ("unknown_item", "other"),
            ("", "other")
        ]
        
        for item, expected_category in test_cases:
            result = self.db.get_category(item)
            assert result == expected_category, f"Failed for {item}: expected {expected_category}, got {result}"
    
    def test_category_items_coverage(self):
        """Test that category items have proper coverage"""
        # Test that all items in categories exist in footprint_data
        for category, items in self.db.categories.items():
            for item in items:
                assert item in self.db.footprint_data, f"Item {item} in category {category} not found in footprint_data"
        
        # Test that categories cover a reasonable portion of footprint_data
        total_items = len(self.db.footprint_data)
        categorized_items = sum(len(items) for items in self.db.categories.values())
        
        # At least 50% of items should be categorized
        coverage_ratio = categorized_items / total_items
        assert coverage_ratio > 0.5, f"Category coverage too low: {coverage_ratio:.2%}"
    
    def test_footprint_data_consistency(self):
        """Test consistency of footprint data"""
        # Test that similar items have similar footprints
        meat_items = ["beef", "pork", "chicken", "turkey"]
        meat_footprints = [self.db.footprint_data[item] for item in meat_items if item in self.db.footprint_data]
        
        if len(meat_footprints) > 1:
            # Meat items should have high footprints (> 5)
            for footprint in meat_footprints:
                assert footprint > 5, f"Meat item footprint too low: {footprint}"
        
        # Test that produce items have lower footprints
        produce_items = ["apple", "banana", "potato", "carrot"]
        produce_footprints = [self.db.footprint_data[item] for item in produce_items if item in self.db.footprint_data]
        
        if len(produce_footprints) > 1:
            # Produce items should have lower footprints (< 5)
            for footprint in produce_footprints:
                assert footprint < 5, f"Produce item footprint too high: {footprint}"
    
    def test_receipt_mappings_consistency(self):
        """Test consistency of receipt mappings"""
        # Test that all mapped values exist in footprint_data
        for key, value in self.db.receipt_mappings.items():
            assert value in self.db.footprint_data, f"Mapped value {value} for key {key} not found in footprint_data"
        
        # Test that mappings are not circular
        for key, value in self.db.receipt_mappings.items():
            assert key != value, f"Circular mapping detected: {key} -> {value}"
        
        # Test that mappings are not redundant
        mapped_values = set(self.db.receipt_mappings.values())
        direct_keys = set(self.db.footprint_data.keys())
        
        # Mapped values should not duplicate direct keys
        redundant_mappings = mapped_values.intersection(direct_keys)
        assert len(redundant_mappings) == 0, f"Redundant mappings found: {redundant_mappings}"
    
    def test_database_performance(self):
        """Test database lookup performance"""
        import time
        
        # Test direct lookup performance
        start_time = time.time()
        for _ in range(1000):
            self.db.get_carbon_footprint("apple")
        direct_time = time.time() - start_time
        
        # Test fuzzy lookup performance
        start_time = time.time()
        for _ in range(1000):
            self.db.get_carbon_footprint("apples")
        fuzzy_time = time.time() - start_time
        
        # Test mapping lookup performance
        start_time = time.time()
        for _ in range(1000):
            self.db.get_carbon_footprint("grnd_beef")
        mapping_time = time.time() - start_time
        
        # All lookups should be fast (< 0.1 seconds for 1000 lookups)
        assert direct_time < 0.1, f"Direct lookup too slow: {direct_time:.3f}s"
        assert fuzzy_time < 0.1, f"Fuzzy lookup too slow: {fuzzy_time:.3f}s"
        assert mapping_time < 0.1, f"Mapping lookup too slow: {mapping_time:.3f}s"
    
    def test_database_memory_usage(self):
        """Test database memory usage"""
        import sys
        
        # Get memory usage of database
        memory_usage = sys.getsizeof(self.db.footprint_data) + sys.getsizeof(self.db.receipt_mappings) + sys.getsizeof(self.db.categories)
        
        # Database should not use excessive memory (< 1MB)
        assert memory_usage < 1024 * 1024, f"Database memory usage too high: {memory_usage / 1024:.1f}KB"
    
    def test_database_thread_safety(self):
        """Test database thread safety"""
        import threading
        import time
        
        results = []
        errors = []
        
        def lookup_items():
            try:
                for i in range(100):
                    item = f"item_{i % 10}"
                    result = self.db.get_carbon_footprint(item)
                    results.append(result)
            except Exception as e:
                errors.append(e)
        
        # Create multiple threads
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=lookup_items)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # Should not have any errors
        assert len(errors) == 0, f"Thread safety errors: {errors}"
        
        # Should have expected number of results
        assert len(results) == 1000, f"Expected 1000 results, got {len(results)}"

class TestDatabaseEdgeCases:
    """Test edge cases and error conditions"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.db = CarbonFootprintDatabase()
    
    def test_unicode_handling(self):
        """Test handling of unicode characters"""
        unicode_items = [
            "café",
            "naïve",
            "résumé",
            "café_latte",
            "crème_brûlée"
        ]
        
        for item in unicode_items:
            result = self.db.get_carbon_footprint(item)
            # Should not crash, result can be None
            assert result is None or isinstance(result, (int, float))
    
    def test_special_characters(self):
        """Test handling of special characters"""
        special_items = [
            "item@123",
            "item#456",
            "item$789",
            "item%000",
            "item&111",
            "item*222",
            "item+333",
            "item-444",
            "item=555",
            "item|666"
        ]
        
        for item in special_items:
            result = self.db.get_carbon_footprint(item)
            # Should not crash, result can be None
            assert result is None or isinstance(result, (int, float))
    
    def test_very_long_strings(self):
        """Test handling of very long strings"""
        long_item = "a" * 1000
        result = self.db.get_carbon_footprint(long_item)
        assert result is None
    
    def test_none_and_empty_values(self):
        """Test handling of None and empty values"""
        test_values = [None, "", "   ", "\t", "\n", "\r\n"]
        
        for value in test_values:
            result = self.db.get_carbon_footprint(value)
            assert result is None
    
    def test_numeric_strings(self):
        """Test handling of numeric strings"""
        numeric_items = ["123", "456.789", "0", "0.0", "-1", "1e10"]
        
        for item in numeric_items:
            result = self.db.get_carbon_footprint(item)
            # Should not crash, result can be None
            assert result is None or isinstance(result, (int, float))

if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v"])
