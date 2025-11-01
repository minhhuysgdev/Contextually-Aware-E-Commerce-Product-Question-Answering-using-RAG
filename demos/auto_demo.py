"""
Auto Demo cho SAQ - Tự động chạy không cần input
"""

import sys
import os

# Add parent directory to path để import từ core
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from core.final_saq_demo import FinalSAQ
from core.dataset_demo import SAQDataset

def print_header():
    print("🚀 SAQ Demo - Auto Version")
    print("Based on: Contextually Aware E-Commerce Product Question Answering using RAG")
    print("=" * 80)

def demo_sample_data():
    """Demo với sample data"""
    print("\n📊 Sample Data Demo")
    print("-" * 40)
    
    # Load dataset
    dataset = SAQDataset()
    test_cases = dataset.get_all_test_cases()[:3]  # First 3 cases
    
    # Initialize SAQ module
    print("Loading SAQ module...")
    saq_module = FinalSAQ("gpt2", use_hf=True)
    print("✅ SAQ module loaded!")
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i} ---")
        print(f"Scenario: {case['scenario']}")
        print(f"History: {case['conversation_history']}")
        print(f"Query: {case['current_query']}")
        print(f"Expected: {case['expected_saq']}")
        
        # Generate SAQ
        result = saq_module.generate_saq(
            case['conversation_history'],
            case['current_query']
        )
        
        print(f"Generated: {result['standalone_query']}")
        print(f"Method: {result['method']}")
        
        # Simple success check
        success = case['expected_saq'].lower() in result['standalone_query'].lower()
        print(f"Success: {'✅' if success else '❌'}")

def demo_performance():
    """Demo performance comparison"""
    print("\n📈 Performance Comparison")
    print("-" * 40)
    
    # Test cases
    test_cases = [
        {
            "name": "Follow-up on same product",
            "history": [{"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}],
            "query": "What about the display?",
            "expected": "display size of iPhone 13"
        },
        {
            "name": "Switch to new product",
            "history": [{"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}],
            "query": "How about iPhone 14?",
            "expected": "battery size of iPhone 14"
        },
        {
            "name": "Accessory search",
            "history": [{"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}],
            "query": "Show me cases for this phone",
            "expected": "cases for iPhone 13"
        }
    ]
    
    # Test different configurations
    configurations = [
        ("Rule-based only", FinalSAQ("gpt2", use_hf=False)),
        ("GPT-2 + Rule-based", FinalSAQ("gpt2", use_hf=True))
    ]
    
    for config_name, saq_module in configurations:
        print(f"\n🤖 Testing {config_name}")
        print("-" * 30)
        
        total_success = 0
        
        for test_case in test_cases:
            print(f"\nTest: {test_case['name']}")
            print(f"Query: {test_case['query']}")
            
            result = saq_module.generate_saq(
                test_case["history"], 
                test_case["query"]
            )
            
            print(f"Generated: {result['standalone_query']}")
            print(f"Method: {result['method']}")
            
            # Check success
            success = test_case['expected'].lower() in result['standalone_query'].lower()
            if success:
                total_success += 1
                print("✅ Success!")
            else:
                print("❌ No match")
        
        accuracy = total_success / len(test_cases)
        print(f"\n{config_name} Summary:")
        print(f"Success: {total_success}/{len(test_cases)} ({accuracy:.1%})")

def demo_interactive_examples():
    """Demo với interactive examples"""
    print("\n🎯 Interactive Examples")
    print("-" * 40)
    
    # Initialize SAQ module
    saq_module = FinalSAQ("gpt2", use_hf=True)
    
    # Example conversations
    examples = [
        {
            "name": "iPhone conversation",
            "history": [
                {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"},
                {"user": "What about the camera?", "bot": "12MP dual camera system"}
            ],
            "queries": [
                "What about the display?",
                "How about iPhone 14?",
                "Show me cases for this phone"
            ]
        },
        {
            "name": "Laptop conversation", 
            "history": [
                {"user": "Show me gaming laptops", "bot": "Here are ASUS ROG, MSI Gaming, Alienware"},
                {"user": "Tell me about the ASUS", "bot": "ASUS ROG: RTX 3070, Intel i7, 16GB RAM, $1499"}
            ],
            "queries": [
                "What's the storage?",
                "How about the MSI?",
                "Is it wireless?"
            ]
        }
    ]
    
    for example in examples:
        print(f"\n--- {example['name']} ---")
        print("Conversation History:")
        for i, turn in enumerate(example['history']):
            print(f"  Turn {i+1}: {turn['user']} → {turn['bot']}")
        
        print("\nTesting queries:")
        for query in example['queries']:
            print(f"\nQuery: {query}")
            result = saq_module.generate_saq(example['history'], query)
            print(f"SAQ: {result['standalone_query']}")
            print(f"Method: {result['method']}")

def main():
    """Main demo function"""
    print_header()
    
    # Run all demos
    demo_sample_data()
    demo_performance()
    demo_interactive_examples()
    
    print("\n" + "=" * 80)
    print("🎉 Demo completed!")
    print("=" * 80)
    print("\nTo run web interface:")
    print("streamlit run simple_streamlit_demo.py")
    print("\nTo run interactive demo:")
    print("python quick_demo.py")

if __name__ == "__main__":
    main()
