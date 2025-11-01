"""
Final SAQ Demo - Kết hợp Hugging Face models với rule-based approach
Dựa trên bài báo "Contextually Aware E-Commerce Product Question Answering using RAG"
"""

import torch
from transformers import pipeline
import time
import re
import os
from typing import List, Dict, Any


class FinalSAQ:
    """
    Final SAQ implementation kết hợp Hugging Face models với rule-based approach
    """
    
    def __init__(self, model_name: str = "Qwen3-1.7B", use_hf: bool = True):
        self.model_name = model_name
        self.use_hf = use_hf
        self.generator = None
        
        if use_hf:
            self._load_hf_model()
    
    def _load_hf_model(self):
        """Load Hugging Face model với token support"""
        try:
            print(f"Loading {self.model_name}...")
            
            # Check for Hugging Face token
            hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_HUB_TOKEN")
            if hf_token:
                print("✅ Using Hugging Face token")
                # Set token for transformers
                from huggingface_hub import login
                login(token=hf_token)
            
            self.generator = pipeline(
                "text-generation",
                model=self.model_name,
                max_new_tokens=15,
                temperature=0.1,
                do_sample=True,
                pad_token_id=50256,
                token=hf_token  # Pass token to pipeline
            )
            print(f"✅ {self.model_name} loaded!")
        except Exception as e:
            print(f"❌ Error loading {self.model_name}: {e}")
            self.generator = None
    
    def generate_saq(self, history: List[Dict[str, str]], current_query: str) -> Dict[str, Any]:
        """
        Generate SAQ với hybrid approach:
        1. Rule-based approach cho cases đơn giản
        2. Hugging Face model cho cases phức tạp
        """
        
        # Step 1: Rule-based analysis
        rule_result = self._rule_based_saq(history, current_query)
        
        # Step 2: Nếu rule-based không đủ tốt, dùng HF model
        if self._needs_hf_model(rule_result, current_query) and self.generator:
            hf_result = self._hf_based_saq(history, current_query)
            if hf_result and len(hf_result) > len(rule_result):
                return {
                    "original_query": current_query,
                    "standalone_query": hf_result,
                    "conversation_history": history,
                    "method": "hybrid_hf",
                    "model": self.model_name
                }
        
        return {
            "original_query": current_query,
            "standalone_query": rule_result,
            "conversation_history": history,
            "method": "rule_based",
            "model": self.model_name
        }
    
    def _rule_based_saq(self, history: List[Dict[str, str]], current_query: str) -> str:
        """Rule-based SAQ generation"""
        if not history:
            return current_query
        
        saq = current_query
        
        # Extract products from history
        products = self._extract_products_from_history(history)
        
        # Handle pronouns với word boundaries để tránh thay nhầm
        if products:
            last_product = products[-1]
            
            # Replace pronouns với word boundaries (case-insensitive)
            saq = re.sub(r'\bit\b', last_product, saq, flags=re.IGNORECASE)
            saq = re.sub(r'\bthis\b', last_product, saq, flags=re.IGNORECASE)
            saq = re.sub(r'\bthat\b', last_product, saq, flags=re.IGNORECASE)
            saq = re.sub(r'\bthe\s+phone\b', last_product, saq, flags=re.IGNORECASE)
            saq = re.sub(r'\bthe\s+product\b', last_product, saq, flags=re.IGNORECASE)
            saq = re.sub(r'\bthe\s+laptop\b', last_product, saq, flags=re.IGNORECASE)
            
            # Handle "the first one", "the second one"
            if "first one" in saq.lower() and len(products) >= 1:
                saq = saq.replace("first one", products[0])
            elif "second one" in saq.lower() and len(products) >= 2:
                saq = saq.replace("second one", products[1])
            elif "second one" in saq.lower() and len(products) >= 1:
                saq = saq.replace("second one", products[0])
        
        # Handle specific patterns
        saq = self._handle_specific_patterns(saq, history)
        
        return saq
    
    def _extract_products_from_history(self, history: List[Dict[str, str]]) -> List[str]:
        """Extract products from conversation history"""
        products = []
        
        for turn in history:
            user_query = turn['user'].lower()
            
            # Product patterns - Cải thiện để match nhiều products hơn
            patterns = [
                r'iphone\s+\d+',
                r'samsung\s+[\w\s]+',
                r'lg\s+[\w\s]+',
                r'dell\s+[\w\s]+',
                r'hp\s+[\w\s]+',
                r'asus\s+[\w\s]+',
                r'xiaomi\s+[\w\s]+',
                r'oneplus\s+[\w\s]+',
                r'macbook\s+[\w\s]+',  # MacBook patterns
                r'macbook\s+\w+\s+\w+\s+\w+',  # MacBook Pro M3
                r'macbook\s+pro\s+[\w\s]+',  # MacBook Pro
                r'macbook\s+air\s+[\w\s]+',  # MacBook Air
                r'apple\s+[\w\s]+',  # Apple products
            ]
            
            for pattern in patterns:
                matches = re.finditer(pattern, user_query, re.IGNORECASE)
                for match in matches:
                    product = match.group().strip()
                    # Proper capitalization for MacBook
                    if 'macbook' in product.lower():
                        # Keep original case but fix MacBook
                        product = re.sub(r'macbook', 'MacBook', product, flags=re.IGNORECASE)
                        # Fix M1/M2/M3 Pro/Air patterns
                        product = re.sub(r'\b(m1|m2|m3)\b', lambda m: m.group(1).upper(), product, flags=re.IGNORECASE)
                        product = re.sub(r'\b(pro|air|max)\b', lambda m: m.group(1).capitalize(), product, flags=re.IGNORECASE)
                    else:
                        # Title case for other products
                        product = product.title()
                    products.append(product)
        
        # Remove duplicates, keep longest match (most specific)
        unique_products = []
        for prod in products:
            if not any(prod.lower() in existing.lower() or existing.lower() in prod.lower() 
                      for existing in unique_products if prod.lower() != existing.lower()):
                unique_products.append(prod)
        
        return unique_products if unique_products else products[:1] if products else []
    
    def _handle_specific_patterns(self, saq: str, history: List[Dict[str, str]]) -> str:
        """Handle specific conversation patterns"""
        
        # Pattern: "What about X?" -> "What is X of [product]?"
        if saq.startswith("What about"):
            products = self._extract_products_from_history(history)
            if products:
                last_product = products[-1]
                # Extract the topic
                topic = saq.replace("What about", "").strip().rstrip("?")
                saq = f"What is the {topic} of {last_product}?"
        
        # Pattern: "How about X?" -> "What is [previous question topic] of X?"
        elif saq.startswith("How about"):
            products = self._extract_products_from_history(history)
            if products:
                # Get the topic from previous question
                prev_topic = self._extract_topic_from_history(history)
                new_product = saq.replace("How about", "").strip().rstrip("?")
                saq = f"What is the {prev_topic} of {new_product}?"
        
        # Pattern: "Show me X for this Y" -> "Show me X for [product]"
        elif "for this" in saq.lower():
            products = self._extract_products_from_history(history)
            if products:
                last_product = products[-1]
                saq = saq.replace("for this", f"for {last_product}")
        
        return saq
    
    def _extract_topic_from_history(self, history: List[Dict[str, str]]) -> str:
        """Extract topic from previous questions"""
        if not history:
            return "specification"
        
        last_user_query = history[-1]['user'].lower()
        
        # Common topics
        if 'battery' in last_user_query:
            return 'battery size'
        elif 'display' in last_user_query or 'screen' in last_user_query:
            return 'display size'
        elif 'camera' in last_user_query:
            return 'camera specification'
        elif 'storage' in last_user_query:
            return 'storage capacity'
        elif 'price' in last_user_query or 'cost' in last_user_query:
            return 'price'
        else:
            return 'specification'
    
    def _needs_hf_model(self, rule_result: str, current_query: str) -> bool:
        """Determine if we need HF model for better results"""
        # Use HF model if rule-based result is too similar to original
        if rule_result == current_query:
            return True
        
        # Use HF model for complex cases
        complex_indicators = [
            "the second one", "the first one", "that one", "this one",
            "the other", "the previous", "the next"
        ]
        
        if any(indicator in current_query.lower() for indicator in complex_indicators):
            return True
        
        return False
    
    def _hf_based_saq(self, history: List[Dict[str, str]], current_query: str) -> str:
        """Use Hugging Face model for complex cases"""
        if not self.generator:
            return None
        
        try:
            # Build simple prompt
            history_str = ""
            for turn in history:
                history_str += f"U: {turn['user']}\nB: {turn['bot']}\n"
            
            prompt = f"""Rewrite the query to be standalone using conversation history. Output ONLY the rewritten query, nothing else.

History:
{history_str.strip()}
Query: {current_query}
Standalone Query:"""
            
            # Generate
            result = self.generator(
                prompt,
                max_new_tokens=30,
                temperature=0.1,
                do_sample=True
            )
            
            generated = result[0]['generated_text']
            
            # Extract rewritten part - Improved extraction
            saq = None
            
            # Method 1: Tìm "Standalone Query:" và lấy phần sau
            if "Standalone Query:" in generated:
                saq = generated.split("Standalone Query:")[-1].strip()
            # Method 2: Fallback - tìm "Rewritten:" (old format)
            elif "Rewritten:" in generated:
                saq = generated.split("Rewritten:")[-1].strip()
            # Method 3: Nếu không có markers, lấy phần sau prompt
            else:
                saq = generated[len(prompt):].strip()
            
            # Clean up: Loại bỏ history nếu model generate lại
            if saq:
                # Remove lines starting with history markers
                lines = saq.split('\n')
                cleaned_lines = []
                for line in lines:
                    line_stripped = line.strip()
                    # Skip history markers
                    if line_stripped.startswith(('History:', 'U:', 'B:', 'Query:')):
                        continue
                    # Skip nếu là empty hoặc chỉ là markers
                    if line_stripped and not re.match(r'^(History|U|B|Query):\s*$', line_stripped):
                        cleaned_lines.append(line_stripped)
                
                saq = ' '.join(cleaned_lines).strip()
            
            # Final validation: đảm bảo SAQ không chứa history
            if saq:
                # Remove repetition patterns: "Output: ... Output: ..."
                if 'Output:' in saq:
                    # Lấy phần sau "Output:" cuối cùng
                    parts = saq.split('Output:')
                    saq = parts[-1].strip() if parts else None
                
                # Nếu SAQ vẫn chứa history markers, loại bỏ phần đó
                if saq and ('History:' in saq or 'U:' in saq or 'B:' in saq):
                    # Chỉ lấy phần sau markers cuối cùng
                    parts = re.split(r'(?:History:|U:|B:|Query:)\s*', saq)
                    # Lấy phần cuối cùng (phần clean nhất)
                    saq = parts[-1].strip() if parts else None
                
                # Remove repetition: "How much Ram does it have? How much Ram does it have?"
                if saq and '?' in saq:
                    # Chỉ lấy phần đầu tiên đến dấu ? đầu tiên
                    parts = saq.split('?')
                    if len(parts) > 1:
                        saq = parts[0].strip() + '?'
                
                # Remove extra whitespace
                saq = re.sub(r'\s+', ' ', saq).strip() if saq else None
                
                # Validation: SAQ phải là một câu hỏi, không phải history
                if saq and len(saq) > 5:
                    # Check nếu SAQ giống với history format
                    if not re.match(r'^(History|U|B|Output):', saq):
                        return saq
            
            # Nếu không extract được SAQ hợp lệ, return None để dùng rule-based
            return None
            
        except Exception as e:
            print(f"HF generation error: {e}")
            return None


def demo_final_saq():
    """Demo final SAQ implementation"""
    print("🚀 Final SAQ Demo - Hybrid Approach")
    print("Based on: Contextually Aware E-Commerce Product Question Answering using RAG")
    print("=" * 80)
    
    # Test cases từ bài báo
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
        },
        {
            "name": "Complex reference",
            "history": [
                {"user": "Show me laptops", "bot": "Here are Dell Inspiron, HP Pavilion"},
                {"user": "Tell me about the Dell", "bot": "Dell Inspiron: Intel i5, 8GB RAM, $899"}
            ],
            "query": "What's the storage?",
            "expected": "storage of Dell Inspiron"
        },
        {
            "name": "Ambiguous reference",
            "history": [
                {"user": "Show me smartphones", "bot": "Here are iPhone 13, Samsung Galaxy S21, OnePlus 9"},
                {"user": "Tell me about the Samsung", "bot": "Samsung Galaxy S21: 6.2 inch, 4000 mAh, $599"}
            ],
            "query": "What about the second one?",
            "expected": "specification of Samsung Galaxy S21"
        }
    ]
    
    # Test với different configurations
    configurations = [
        ("gpt2", True, "GPT-2 + Rule-based"),
        ("gpt2", False, "Rule-based only"),
        ("gpt2-medium", True, "GPT-2 Medium + Rule-based")
    ]
    
    for model_name, use_hf, config_name in configurations:
        print(f"\n🤖 Testing with {config_name}")
        print("-" * 50)
        
        saq_module = FinalSAQ(model_name, use_hf)
        total_success = 0
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\nTest {i}: {test_case['name']}")
            print(f"Query: {test_case['query']}")
            print(f"Expected: {test_case['expected']}")
            
            start_time = time.time()
            result = saq_module.generate_saq(test_case["history"], test_case["query"])
            end_time = time.time()
            
            print(f"Generated: {result['standalone_query']}")
            print(f"Method: {result['method']}")
            print(f"Time: {end_time - start_time:.2f}s")
            
            # Check success
            success = test_case['expected'].lower() in result['standalone_query'].lower()
            if success:
                total_success += 1
                print("✅ Success!")
            else:
                print("❌ No match")
        
        print(f"\n{config_name} Summary:")
        print(f"Success: {total_success}/{len(test_cases)} ({total_success/len(test_cases):.1%})")


def performance_analysis():
    """Phân tích performance chi tiết"""
    print("\n" + "=" * 80)
    print("📊 Performance Analysis")
    print("=" * 80)
    
    # Test với rule-based only
    print("🔍 Rule-based only performance:")
    saq_rule = FinalSAQ("gpt2", False)
    
    test_cases = [
        {"history": [{"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}], "query": "What about the display?"},
        {"history": [{"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}], "query": "How about iPhone 14?"},
        {"history": [{"user": "Show me laptops", "bot": "Dell, HP"}], "query": "What's the price of the first one?"}
    ]
    
    rule_success = 0
    for test_case in test_cases:
        result = saq_rule.generate_saq(test_case["history"], test_case["query"])
        print(f"Query: {test_case['query']}")
        print(f"Result: {result['standalone_query']}")
        print(f"Method: {result['method']}")
        
        # Simple success check
        if result['standalone_query'] != test_case['query']:
            rule_success += 1
            print("✅ Improved")
        else:
            print("❌ No change")
        print()
    
    print(f"Rule-based success: {rule_success}/{len(test_cases)} ({rule_success/len(test_cases):.1%})")


def main():
    """Main demo function"""
    print(f"PyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    print()
    
    # Run demos
    demo_final_saq()
    performance_analysis()


if __name__ == "__main__":
    main()
