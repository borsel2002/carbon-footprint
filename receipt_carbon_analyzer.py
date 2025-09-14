#!/usr/bin/env python3
"""
Receipt Carbon Footprint Analyzer - Complete Project Setup
Analyze shopping receipts to calculate carbon footprint of purchased items
"""

import os
import cv2
import pytesseract
import re
import json
import numpy as np
from PIL import Image, ImageEnhance
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict, Tuple
from pathlib import Path
import spacy
from difflib import get_close_matches

@dataclass
class ReceiptItem:
    """Data class for individual receipt items"""
    name: str
    price: float
    quantity: Optional[float] = None
    unit: Optional[str] = None
    carbon_footprint: Optional[float] = None
    category: Optional[str] = None

@dataclass
class Receipt:
    """Data class for complete receipt analysis"""
    store_name: str
    date: Optional[str]
    items: List[ReceiptItem]
    total_amount: float
    total_carbon_footprint: float = 0.0
    impact_rating: str = ""

class CarbonFootprintDatabase:
    """Database of carbon footprint data for grocery items"""
    
    def __init__(self):
        # Carbon footprint data (kg CO2 per kg of product)
        # Extended database for grocery store items
        self.footprint_data = {
            # Fresh Produce
            'apple': 0.4, 'apples': 0.4, 'banana': 0.7, 'bananas': 0.7,
            'orange': 0.3, 'oranges': 0.3, 'lemon': 0.5, 'lemons': 0.5,
            'grapes': 1.8, 'strawberry': 1.4, 'strawberries': 1.4,
            'blueberry': 1.7, 'blueberries': 1.7, 'avocado': 0.9, 'avocados': 0.9,
            'tomato': 2.1, 'tomatoes': 2.1, 'potato': 0.3, 'potatoes': 0.3,
            'onion': 0.3, 'onions': 0.3, 'carrot': 0.3, 'carrots': 0.3,
            'broccoli': 2.0, 'spinach': 2.0, 'lettuce': 1.3, 'cucumber': 1.1,
            'bell_pepper': 1.3, 'peppers': 1.3, 'mushroom': 3.3, 'mushrooms': 3.3,
            
            # Meat & Poultry
            'beef': 27.0, 'ground_beef': 27.0, 'steak': 27.0, 'hamburger': 27.0,
            'pork': 7.6, 'bacon': 7.6, 'ham': 7.6, 'sausage': 7.6,
            'chicken': 5.7, 'chicken_breast': 5.7, 'chicken_thigh': 5.7,
            'turkey': 5.8, 'turkey_breast': 5.8, 'deli_turkey': 5.8,
            'fish': 3.0, 'salmon': 6.0, 'tuna': 6.1, 'cod': 3.0,
            'shrimp': 18.0, 'crab': 22.0, 'lobster': 22.0,
            
            # Dairy & Eggs
            'milk': 1.9, 'whole_milk': 1.9, 'skim_milk': 1.9, '2%_milk': 1.9,
            'cheese': 13.5, 'cheddar': 13.5, 'mozzarella': 13.5, 'swiss': 13.5,
            'yogurt': 2.2, 'greek_yogurt': 2.2, 'butter': 23.8, 'cream': 4.3,
            'eggs': 4.2, 'egg': 4.2, 'ice_cream': 4.0,
            
            # Grains & Bakery
            'bread': 1.6, 'white_bread': 1.6, 'wheat_bread': 1.6, 'bagel': 1.6,
            'rice': 2.7, 'white_rice': 2.7, 'brown_rice': 2.7, 'pasta': 2.2,
            'cereal': 2.5, 'oats': 2.5, 'oatmeal': 2.5, 'quinoa': 5.0,
            'flour': 1.1, 'crackers': 2.0,
            
            # Pantry Items
            'oil': 3.5, 'olive_oil': 5.4, 'vegetable_oil': 3.2, 'coconut_oil': 6.4,
            'sugar': 1.8, 'brown_sugar': 1.8, 'honey': 2.9, 'salt': 0.9,
            'black_pepper': 7.0, 'garlic': 0.3, 'ginger': 2.8,
            
            # Legumes & Nuts
            'beans': 2.0, 'black_beans': 2.0, 'kidney_beans': 2.0,
            'lentils': 0.9, 'chickpeas': 1.2, 'peas': 0.8,
            'almonds': 8.8, 'walnuts': 3.5, 'cashews': 7.9, 'peanuts': 3.2,
            'peanut_butter': 3.2, 'almond_butter': 8.8,
            
            # Beverages
            'coffee': 16.9, 'coffee_beans': 16.9, 'ground_coffee': 16.9,
            'tea': 5.8, 'green_tea': 5.8, 'juice': 0.7, 'orange_juice': 0.7,
            'apple_juice': 0.8, 'soda': 0.7, 'beer': 1.3, 'wine': 2.4,
            
            # Processed Foods
            'chocolate': 18.7, 'dark_chocolate': 18.7, 'candy': 5.0,
            'chips': 3.5, 'cookies': 3.0, 'crackers': 2.0,
            'frozen_pizza': 3.8, 'canned_soup': 1.5, 'pasta_sauce': 1.8,
            
            # Frozen Foods
            'frozen_vegetables': 1.5, 'frozen_fruit': 1.2, 'frozen_chicken': 5.7,
            'frozen_fish': 3.0, 'ice_cream': 4.0,
            
            # Cleaning & Household (minimal footprint for calculation)
            'detergent': 2.0, 'dish_soap': 2.0, 'shampoo': 3.0,
            'toothpaste': 2.5, 'toilet_paper': 1.8, 'paper_towels': 2.0,
        }
        
        # Store-specific item mappings (common receipt abbreviations)
        self.receipt_mappings = {
            # Common grocery store abbreviations
            'grnd_beef': 'ground_beef', 'grd_beef': 'ground_beef',
            'chkn_brst': 'chicken_breast', 'chick_breast': 'chicken_breast',
            'org_banana': 'banana', 'org_apple': 'apple',
            'whl_milk': 'whole_milk', 'skim_mlk': 'skim_milk',
            'wht_bread': 'white_bread', 'wht_rice': 'white_rice',
            'grk_yogurt': 'greek_yogurt', 'org_eggs': 'eggs',
            'frzn_pizza': 'frozen_pizza', 'fzn_veg': 'frozen_vegetables',
            
            # Brand-specific common items
            'coca_cola': 'soda', 'pepsi': 'soda', 'sprite': 'soda',
            'lays_chips': 'chips', 'doritos': 'chips', 'cheetos': 'chips',
            'oreos': 'cookies', 'ritz': 'crackers',
            
            # Produce section abbreviations
            'org_spinach': 'spinach', 'org_broccoli': 'broccoli',
            'red_pepper': 'bell_pepper', 'green_pepper': 'bell_pepper',
            'yellow_onion': 'onion', 'white_onion': 'onion', 'red_onion': 'onion',
        }
        
        # Category mappings for better analysis
        self.categories = {
            'produce': ['apple', 'banana', 'orange', 'tomato', 'potato', 'onion', 'carrot', 'broccoli', 'spinach', 'lettuce'],
            'meat': ['beef', 'pork', 'chicken', 'turkey', 'fish', 'salmon', 'tuna'],
            'dairy': ['milk', 'cheese', 'yogurt', 'butter', 'eggs'],
            'pantry': ['bread', 'rice', 'pasta', 'flour', 'oil', 'sugar'],
            'beverages': ['coffee', 'tea', 'juice', 'soda', 'beer', 'wine'],
            'processed': ['chips', 'cookies', 'candy', 'frozen_pizza']
        }
    
    def get_carbon_footprint(self, item_name: str) -> Optional[float]:
        """Get carbon footprint for a grocery item with enhanced matching"""
        if not item_name:
            return None
        
        # Clean item name
        clean_name = self._clean_item_name(item_name)
        
        # Direct match
        if clean_name in self.footprint_data:
            return self.footprint_data[clean_name]
        
        # Check receipt mappings
        if clean_name in self.receipt_mappings:
            mapped_name = self.receipt_mappings[clean_name]
            if mapped_name in self.footprint_data:
                return self.footprint_data[mapped_name]
        
        # Fuzzy matching
        all_items = list(self.footprint_data.keys()) + list(self.receipt_mappings.keys())
        matches = get_close_matches(clean_name, all_items, n=1, cutoff=0.6)
        
        if matches:
            match = matches[0]
            if match in self.footprint_data:
                return self.footprint_data[match]
            elif match in self.receipt_mappings:
                return self.footprint_data[self.receipt_mappings[match]]
        
        return None
    
    def _clean_item_name(self, name: str) -> str:
        """Clean item name for better matching"""
        clean = name.lower().strip()
        # Preserve certain special characters like % for percentages
        clean = re.sub(r'[^\w\s%]', '_', clean)  # Replace punctuation with underscore, keep %
        # Replace multiple spaces with multiple underscores (preserve count)
        clean = re.sub(r'(\s+)', lambda m: '_' * len(m.group(1)), clean)
        # Don't collapse multiple underscores - keep them as is
        # Don't strip underscores from the end
        return clean
    
    def get_category(self, item_name: str) -> Optional[str]:
        """Get category for an item"""
        clean_name = self._clean_item_name(item_name)
        
        for category, items in self.categories.items():
            if any(item in clean_name for item in items):
                return category
        return 'other'

class ReceiptProcessor:
    """Main class for processing receipt images"""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.carbon_db = CarbonFootprintDatabase()
        
        # Try to load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
            if self.verbose:
                print("✓ SpaCy model loaded")
        except OSError:
            print("Warning: SpaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
    
    def preprocess_image(self, image_path: str) -> Image.Image:
        """Preprocess receipt image for better OCR"""
        if self.verbose:
            print(f"Preprocessing image: {image_path}")
        
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Enhance contrast for receipts (often low contrast)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        
        # Remove noise
        denoised = cv2.medianBlur(enhanced, 3)
        
        # Apply threshold
        _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Convert to PIL
        pil_image = Image.fromarray(thresh)
        
        # Enhance contrast further
        enhancer = ImageEnhance.Contrast(pil_image)
        final_image = enhancer.enhance(1.5)
        
        return final_image
    
    def extract_text_from_receipt(self, image_path: str) -> str:
        """Extract text from receipt image using OCR optimized for receipts"""
        try:
            if self.verbose:
                print("Extracting text from receipt...")
            
            processed_img = self.preprocess_image(image_path)
            
            # Receipt-optimized Tesseract config
            config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz .,/$%-'
            text = pytesseract.image_to_string(processed_img, config=config)
            
            if self.verbose:
                print(f"Extracted {len(text)} characters")
            
            return text.strip()
        
        except Exception as e:
            raise Exception(f"Error extracting text from receipt: {e}")
    
    def parse_receipt_items(self, text: str) -> Tuple[List[ReceiptItem], str, Optional[str], float]:
        """Parse receipt text to extract items, store, date, and total"""
        if self.verbose:
            print("Parsing receipt items...")
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        items = []
        store_name = "Unknown Store"
        date = None
        total_amount = 0.0
        
        # Extract store name (usually first few lines)
        for line in lines[:5]:
            if len(line) > 5 and not re.search(r'\d+[.,]\d+', line):
                store_name = line[:50]
                break
        
        # Extract date (common patterns)
        date_patterns = [
            r'(\d{1,2}/\d{1,2}/\d{2,4})',
            r'(\d{1,2}-\d{1,2}-\d{2,4})',
            r'(\d{4}-\d{1,2}-\d{1,2})',
        ]
        
        for line in lines:
            for pattern in date_patterns:
                match = re.search(pattern, line)
                if match:
                    date = match.group(1)
                    break
            if date:
                break
        
        # Parse items and prices
        item_patterns = [
            # Item name followed by price (2 groups)
            (r'^([A-Za-z][A-Za-z0-9\s\-\/]+)\s+(\d+[.,]\d{2})$', 2),
            # Item with quantity and price (3 groups)
            (r'^([A-Za-z][A-Za-z0-9\s\-\/]+)\s+(\d+)\s*@\s*\d+[.,]\d{2}\s+(\d+[.,]\d{2})$', 3),
            # More flexible pattern (2 groups)
            (r'([A-Za-z][A-Za-z0-9\s\-\/]{2,30})\s+(\d+[.,]\d{2})(?:\s*$|\s+[A-Z])', 2),
        ]
        
        total_patterns = [
            r'TOTAL\s*[:\$]?\s*(\d+[.,]\d{2})',
            r'AMOUNT\s*[:\$]?\s*(\d+[.,]\d{2})',
            r'BALANCE\s*[:\$]?\s*(\d+[.,]\d{2})',
        ]
        
        for line in lines:
            # Skip header/footer lines
            if any(skip in line.upper() for skip in [
                'THANK', 'WELCOME', 'ADDRESS', 'PHONE', 'TAX', 'CHANGE', 'CASH', 'CARD'
            ]):
                continue
            
            # Check for total
            total_found = False
            for pattern in total_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    total_str = match.group(1).replace(',', '.')
                    total_amount = float(total_str)
                    total_found = True
                    break
            
            if total_found:
                continue
            
            # Parse items
            for pattern, group_count in item_patterns:
                match = re.search(pattern, line)
                if match:
                    item_name = match.group(1).strip()
                    # Get price from the last group
                    price_str = match.group(group_count).replace(',', '.')
                    
                    try:
                        price = float(price_str)
                        
                        # Skip if price is too high (likely not a food item)
                        if price > 100:
                            continue
                        
                        # Clean item name
                        clean_name = self._clean_receipt_item_name(item_name)
                        
                        if len(clean_name) > 2:
                            item = ReceiptItem(
                                name=clean_name,
                                price=price,
                                category=self.carbon_db.get_category(clean_name)
                            )
                            items.append(item)
                            
                            if self.verbose:
                                print(f"  Found: {clean_name} - ${price:.2f}")
                    
                    except ValueError:
                        continue
                    break
        
        if self.verbose:
            print(f"Parsed {len(items)} items, total: ${total_amount:.2f}")
        
        return items, store_name, date, total_amount
    
    def _clean_receipt_item_name(self, name: str) -> str:
        """Clean receipt item names"""
        # Remove common receipt prefixes/suffixes
        clean = name.strip()
        # Remove leading numbers only if not followed by @ (quantity notation)
        clean = re.sub(r'^\d+\s+(?!@)', '', clean)  # Remove leading numbers not followed by @
        clean = re.sub(r'\s+', ' ', clean)  # Multiple spaces to single
        clean = re.sub(r'[*#]+', '', clean)  # Remove some special chars but keep @
        clean = clean.strip()
        return clean
    
    def calculate_carbon_footprints(self, items: List[ReceiptItem]) -> float:
        """Calculate carbon footprints for all items"""
        if self.verbose:
            print("Calculating carbon footprints...")
        
        total_footprint = 0.0
        found_count = 0
        
        for item in items:
            footprint = self.carbon_db.get_carbon_footprint(item.name)
            if footprint:
                item.carbon_footprint = footprint
                # Assign category if not already set
                if item.category is None:
                    item.category = self.carbon_db.get_category(item.name)
                found_count += 1
                
                # Estimate weight from price (rough approximation)
                # Average grocery price is ~$3-5 per kg for many items
                estimated_kg = item.price / 4.0  # Rough estimate
                item_footprint = footprint * estimated_kg
                total_footprint += item_footprint
                
                if self.verbose:
                    print(f"  {item.name}: {item_footprint:.3f} kg CO2 (est. {estimated_kg:.2f}kg)")
        
        if self.verbose:
            print(f"Carbon footprint calculated for {found_count}/{len(items)} items")
        
        return total_footprint
    
    def process_receipt_image(self, image_path: str) -> Receipt:
        """Main method to process receipt image"""
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"Processing receipt: {image_path}")
            print(f"{'='*60}")
        
        try:
            # Extract text
            text = self.extract_text_from_receipt(image_path)
            if not text:
                raise ValueError("No text extracted from receipt")
            
            if self.verbose:
                print(f"\nExtracted text preview:")
                print("-" * 40)
                print(text[:400] + "..." if len(text) > 400 else text)
                print("-" * 40)
            
            # Parse receipt
            items, store_name, date, total_amount = self.parse_receipt_items(text)
            
            # Calculate carbon footprints
            total_footprint = self.calculate_carbon_footprints(items)
            
            # Create receipt object
            receipt = Receipt(
                store_name=store_name,
                date=date,
                items=items,
                total_amount=total_amount,
                total_carbon_footprint=total_footprint,
                impact_rating=self._get_impact_rating(total_footprint)
            )
            
            return receipt
        
        except Exception as e:
            if self.verbose:
                import traceback
                traceback.print_exc()
            raise Exception(f"Failed to process receipt: {e}")
    
    def _get_impact_rating(self, footprint: float) -> str:
        """Get impact rating for shopping trip"""
        if footprint < 5.0:
            return "🟢 LOW IMPACT"
        elif footprint < 15.0:
            return "🟡 MODERATE IMPACT"
        elif footprint < 30.0:
            return "🟠 HIGH IMPACT"
        else:
            return "🔴 VERY HIGH IMPACT"
    
    def print_analysis(self, receipt: Receipt):
        """Print detailed receipt analysis"""
        print("\n" + "="*70)
        print(f"🧾  SHOPPING RECEIPT CARBON FOOTPRINT ANALYSIS")
        print("="*70)
        print(f"Store: {receipt.store_name}")
        if receipt.date:
            print(f"Date: {receipt.date}")
        print(f"Total Spent: ${receipt.total_amount:.2f}")
        print(f"Environmental Impact: {receipt.impact_rating}")
        print(f"Total Carbon Footprint: {receipt.total_carbon_footprint:.2f} kg CO2")
        print("="*70)
        
        if not receipt.items:
            print("❌ No items could be identified")
            return
        
        print("\n🛒 PURCHASED ITEMS & ENVIRONMENTAL IMPACT:")
        print("-" * 70)
        
        # Sort by carbon footprint
        sorted_items = sorted(receipt.items, 
                            key=lambda x: x.carbon_footprint or 0, reverse=True)
        
        categories = {}
        for item in sorted_items:
            category = item.category or 'other'
            if category not in categories:
                categories[category] = {'items': [], 'footprint': 0.0, 'spent': 0.0}
            categories[category]['items'].append(item)
            categories[category]['footprint'] += item.carbon_footprint or 0
            categories[category]['spent'] += item.price
        
        # Print by category
        for category, data in categories.items():
            print(f"\n📦 {category.upper()}:")
            for item in data['items'][:10]:  # Limit to top 10 per category
                footprint_str = f"{item.carbon_footprint:.2f}" if item.carbon_footprint else "Unknown"
                print(f"  • {item.name:<30} ${item.price:>6.2f}   {footprint_str:>8} kg CO2/kg")
        
        # Summary recommendations
        self._print_recommendations(receipt)
    
    def _print_recommendations(self, receipt: Receipt):
        """Print sustainability recommendations"""
        print("\n🌱 SUSTAINABILITY RECOMMENDATIONS:")
        print("-" * 50)
        
        high_impact_items = [item for item in receipt.items 
                           if item.carbon_footprint and item.carbon_footprint > 10.0]
        
        if high_impact_items:
            print("🔸 High-impact items found:")
            for item in high_impact_items[:5]:
                print(f"  - Consider reducing: {item.name}")
        
        categories = {}
        for item in receipt.items:
            cat = item.category or 'other'
            categories[cat] = categories.get(cat, 0) + (item.carbon_footprint or 0)
        
        if categories.get('meat', 0) > 10.0:
            print("🔸 Try plant-based protein alternatives")
        if categories.get('dairy', 0) > 5.0:
            print("🔸 Consider reducing dairy consumption")
        if categories.get('processed', 0) > 5.0:
            print("🔸 Choose more fresh, unprocessed foods")
        
        print("🔸 General tips:")
        print("  - Buy local and seasonal produce")
        print("  - Choose items with minimal packaging")
        print("  - Plan meals to reduce food waste")
    
    def save_results(self, receipt: Receipt, output_path: str):
        """Save analysis results to JSON"""
        receipt_dict = {
            'store_name': receipt.store_name,
            'date': receipt.date,
            'total_amount': receipt.total_amount,
            'total_carbon_footprint': receipt.total_carbon_footprint,
            'impact_rating': receipt.impact_rating,
            'items': [asdict(item) for item in receipt.items]
        }
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(receipt_dict, f, indent=2)
        
        if self.verbose:
            print(f"Results saved to: {output_path}")

def main():
    """CLI interface for receipt analysis"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Analyze shopping receipt for carbon footprint")
    parser.add_argument("receipt_image", help="Path to receipt image")
    parser.add_argument("--output", "-o", help="Output JSON file path")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if not Path(args.receipt_image).exists():
        print(f"Error: Receipt image '{args.receipt_image}' not found")
        return
    
    try:
        processor = ReceiptProcessor(verbose=args.verbose)
        receipt = processor.process_receipt_image(args.receipt_image)
        processor.print_analysis(receipt)
        
        if args.output:
            processor.save_results(receipt, args.output)
    
    except Exception as e:
        print(f"Error processing receipt: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    # Setup instructions
    print("RECEIPT CARBON FOOTPRINT ANALYZER")
    print("=" * 50)
    print("Required packages:")
    print("pip install opencv-python pillow pytesseract spacy")
    print("python -m spacy download en_core_web_sm")
    print("Also install Tesseract OCR")
    print("\nUsage: python receipt_analyzer.py receipt_image.jpg")
    print("=" * 50)
    
    main()
