"""
Test SAQ Improved với các test cases từ Table 1 trong bài báo
"""

import sys
import os
import re

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from core.saq_improved import SAQImproved

def test_table1_cases():
    """Test các cases từ Table 1 trong bài báo"""
    
    saq = SAQImproved()
    
    # Test cases từ Table 1
    test_cases = [
        {
            "name": "Follow-up on same product",
            "history": [
                {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
            ],
            "query": "What about the display?",
            "expected": "What is the display size of iPhone 13?",
            "table": "Table 1, Case 1"
        },
        {
            "name": "Switch to a new product",
            "history": [
                {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
            ],
            "query": "How about iPhone 14?",
            "expected": "What is the battery size of iPhone 14?",
            "table": "Table 1, Case 2"
        },
        {
            "name": "Product → Accessory search",
            "history": [
                {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
            ],
            "query": "Show me cases for this phone",
            "expected": "Show me cases for iPhone 13",
            "table": "Table 1, Case 3"
        },
        {
            "name": "Browsing → Specific product",
            "history": [
                {"user": "Show 2 door refrigerators", "bot": "Here are some options: LG 242L Frost Free, Samsung 300L, Whirlpool 250L"},
                {"user": "Tell me about the LG one", "bot": "LG 242L Frost Free 2 Star is a 2-door refrigerator with 242L capacity"}
            ],
            "query": "Capacity of LG fridge?",
            "expected": "What is the capacity of LG 242L Frost Free 2 Star?",
            "table": "Table 1, Case 4"
        }
    ]
    
    print("=" * 80)
    print("🧪 Testing SAQ Improved với Table 1 Cases")
    print("=" * 80)
    print()
    
    total_tests = len(test_cases)
    passed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test {i}: {test_case['name']}")
        print(f"📍 {test_case['table']}")
        print(f"History: {test_case['history']}")
        print(f"Query: {test_case['query']}")
        print(f"Expected: {test_case['expected']}")
        
        result = saq.generate_saq(test_case["history"], test_case["query"])
        
        print(f"Generated: {result['standalone_query']}")
        print(f"Improvements: {', '.join(result['improvements']) if result['improvements'] else 'None'}")
        
        # Check if expected is in generated (flexible matching)
        generated_lower = result['standalone_query'].lower()
        expected_lower = test_case['expected'].lower()
        
        # Extract product from expected
        expected_products = saq._extract_products(test_case['expected'])
        generated_products = result.get('context', {}).get('products', [])
        
        # Check product name match
        product_match = False
        if expected_products:
            expected_prod = expected_products[0].lower()
            # Check if expected product appears in generated
            product_match = expected_prod in generated_lower
            # Or check if any product from context matches
            if not product_match:
                for prod in generated_products:
                    if expected_prod in prod.lower() or prod.lower() in expected_prod:
                        product_match = True
                        break
        
        # Check topic match
        topic_keywords = ['display', 'battery', 'capacity', 'cases', 'size']
        topic_match = any(
            keyword in generated_lower and keyword in expected_lower
            for keyword in topic_keywords
        )
        
        # More lenient check: if both have similar structure and key words
        key_words_expected = set(re.findall(r'\b\w+\b', expected_lower))
        key_words_generated = set(re.findall(r'\b\w+\b', generated_lower))
        
        # Check overlap
        overlap = len(key_words_expected.intersection(key_words_generated))
        overlap_ratio = overlap / max(len(key_words_expected), 1)
        
        # Final check: product match + (topic match OR high overlap)
        if product_match and (topic_match or overlap_ratio > 0.5):
            print("✅ PASS")
            passed += 1
        else:
            print("❌ FAIL")
            print(f"   Product match: {product_match}")
            print(f"   Topic match: {topic_match}")
            print(f"   Overlap: {overlap_ratio:.2f}")
        
        print("-" * 80)
        print()
    
    print("=" * 80)
    print(f"📊 Results: {passed}/{total_tests} passed ({passed/total_tests*100:.1f}%)")
    print("=" * 80)
    
    return passed, total_tests


def test_co_reference():
    """Test co-reference resolution"""
    print("\n" + "=" * 80)
    print("🧪 Testing Co-reference Resolution")
    print("=" * 80)
    print()
    
    saq = SAQImproved()
    
    test_cases = [
        {
            "history": [{"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}],
            "query": "What about its display?",
            "should_contain": "iPhone 13"
        },
        {
            "history": [{"user": "Tell me about Samsung Galaxy S21", "bot": "Samsung Galaxy S21: 6.2 inch, 4000 mAh"}],
            "query": "Is it waterproof?",
            "should_contain": "Samsung Galaxy S21"
        },
        {
            "history": [{"user": "Show me laptops", "bot": "Here are Dell Inspiron, HP Pavilion"}],
            "query": "What's the price of the first one?",
            "should_contain": "Dell Inspiron"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test {i}: {test_case['query']}")
        result = saq.generate_saq(test_case["history"], test_case["query"])
        print(f"Generated: {result['standalone_query']}")
        
        if test_case['should_contain'].lower() in result['standalone_query'].lower():
            print("✅ PASS - Product resolved")
        else:
            print(f"❌ FAIL - Expected '{test_case['should_contain']}'")
        print()


def test_product_disambiguation():
    """Test product disambiguation"""
    print("\n" + "=" * 80)
    print("🧪 Testing Product Disambiguation")
    print("=" * 80)
    print()
    
    saq = SAQImproved()
    
    test_cases = [
        {
            "history": [
                {"user": "Show me laptops", "bot": "Here are Dell Inspiron, HP Pavilion, Lenovo IdeaPad"},
                {"user": "Tell me about the Dell", "bot": "Dell Inspiron: Intel i5, 8GB RAM, $899"}
            ],
            "query": "What about the second one?",
            "should_contain": "HP Pavilion"
        },
        {
            "history": [
                {"user": "Show 2 door refrigerators", "bot": "Here are: LG 242L Frost Free, Samsung 300L"},
                {"user": "Tell me about the LG one", "bot": "LG 242L Frost Free 2 Star: 242L capacity"}
            ],
            "query": "Capacity of LG fridge?",
            "should_contain": "LG 242L Frost Free 2 Star"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test {i}: {test_case['query']}")
        result = saq.generate_saq(test_case["history"], test_case["query"])
        print(f"Generated: {result['standalone_query']}")
        print(f"Context products: {result.get('context', {}).get('product_list', [])}")
        
        if test_case['should_contain'].lower() in result['standalone_query'].lower():
            print("✅ PASS - Product disambiguated")
        else:
            print(f"❌ FAIL - Expected '{test_case['should_contain']}'")
        print()


if __name__ == "__main__":
    # Test Table 1 cases
    passed, total = test_table1_cases()
    
    # Test co-reference
    test_co_reference()
    
    # Test disambiguation
    test_product_disambiguation()
    
    print("\n" + "=" * 80)
    print("🎯 Summary")
    print("=" * 80)
    print(f"✅ SAQ Improved implements 2 main tasks from paper:")
    print("   1. Co-reference resolution (đại từ, tham chiếu)")
    print("   2. Product disambiguation (làm rõ sản phẩm)")
    print(f"\n📊 Table 1 Test Results: {passed}/{total} passed")
    print("=" * 80)
