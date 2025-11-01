"""
Standalone Query (SAQ) Module
Dựa trên bài báo "Contextually Aware E-Commerce Product Question Answering using RAG"
"""

import json
import requests
from typing import List, Dict, Optional
import re


class SAQModule:
    """
    Module SAQ để biến đổi truy vấn hiện tại thành standalone query
    bằng cách tích hợp lịch sử hội thoại
    """
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key
        self.model = model
        self.few_shot_examples = self._load_few_shot_examples()
    
    def _load_few_shot_examples(self) -> str:
        """Load few-shot examples từ Table 1 trong bài báo"""
        return """
Example 1:
Conversation history: On iPhone 13 product page
U: Battery size?
B: 3227 mAh
Current query: Display size?
Output: What is the display size of iPhone 13?

Example 2:
Conversation history: On iPhone 13 product page
U: Battery size?
B: 3227 mAh
Current query: How about iPhone 14?
Output: What is the battery size of iPhone 14?

Example 3:
Conversation history: On iPhone 13 product page
U: Battery size?
B: 3227 mAh
Current query: Show me cases for this phone
Output: Show me cases for iPhone 13

Example 4:
Conversation history: On Browse page
U: Show 2 door refrigerators
B: <shows multiple fridges including LG 242 L Frost Free 2 Star>
Current query: Capacity of LG fridge?
Output: What is the capacity of LG 242 L Frost Free 2 Star?
"""
    
    def _format_conversation_history(self, history: List[Dict[str, str]]) -> str:
        """Format lịch sử hội thoại thành string"""
        if not history:
            return "No conversation history"
        
        formatted = []
        for turn in history:
            formatted.append(f"U: {turn['user']}")
            formatted.append(f"B: {turn['bot']}")
        
        return "\n".join(formatted)
    
    def _build_prompt(self, history: List[Dict[str, str]], current_query: str) -> str:
        """Xây dựng prompt cho LLM"""
        history_str = self._format_conversation_history(history)
        
        prompt = f"""You are a query rewriter for an e-commerce QA system. Your task is to rewrite the current user query into a standalone, self-contained query by incorporating the conversational history. 

Key requirements:
1. Resolve pronouns (e.g., "it", "this", "that") to specific product names from history
2. Disambiguate references like "the second one", "that phone" to specific products
3. Maintain the original intent of the query
4. Output should be a single, complete query that can be processed independently
5. Do not speculate or add information not present in the conversation

{self.few_shot_examples}

Now, rewrite this:
Conversation history: {history_str}
Current query: {current_query}
Output:"""
        
        return prompt
    
    def generate_saq_with_api(self, history: List[Dict[str, str]], current_query: str) -> str:
        """Generate SAQ sử dụng API (OpenAI hoặc tương tự)"""
        if not self.api_key:
            return self._fallback_saq(history, current_query)
        
        prompt = self._build_prompt(history, current_query)
        
        try:
            # Sử dụng OpenAI API
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 150,
                "temperature": 0.1
            }
            
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                saq = result['choices'][0]['message']['content'].strip()
                return saq
            else:
                print(f"API Error: {response.status_code}")
                return self._fallback_saq(history, current_query)
                
        except Exception as e:
            print(f"API call failed: {e}")
            return self._fallback_saq(history, current_query)
    
    def _fallback_saq(self, history: List[Dict[str, str]], current_query: str) -> str:
        """
        Fallback SAQ sử dụng rule-based approach khi không có API
        """
        if not history:
            return current_query
        
        # Tìm sản phẩm được đề cập gần nhất trong lịch sử
        last_mentioned_product = self._extract_last_product(history)
        
        # Xử lý các trường hợp phổ biến
        saq = current_query
        
        # Thay thế pronouns
        if last_mentioned_product:
            saq = saq.replace("it", last_mentioned_product)
            saq = saq.replace("this", last_mentioned_product)
            saq = saq.replace("that", last_mentioned_product)
            saq = saq.replace("the phone", last_mentioned_product)
            saq = saq.replace("the product", last_mentioned_product)
        
        # Xử lý "the second one", "the first one"
        if "second one" in saq.lower() or "first one" in saq.lower():
            products = self._extract_all_products(history)
            if len(products) >= 2:
                if "second one" in saq.lower():
                    saq = saq.replace("second one", products[1])
                elif "first one" in saq.lower():
                    saq = saq.replace("first one", products[0])
        
        return saq
    
    def _extract_last_product(self, history: List[Dict[str, str]]) -> Optional[str]:
        """Extract sản phẩm được đề cập gần nhất"""
        # Tìm trong user queries gần nhất
        for turn in reversed(history):
            user_query = turn['user'].lower()
            # Tìm iPhone, Samsung, LG, etc.
            product_patterns = [
                r'iphone\s+\d+',
                r'samsung\s+\w+',
                r'lg\s+\w+',
                r'xiaomi\s+\w+',
                r'oneplus\s+\w+'
            ]
            
            for pattern in product_patterns:
                match = re.search(pattern, user_query)
                if match:
                    return match.group().title()
        
        return None
    
    def _extract_all_products(self, history: List[Dict[str, str]]) -> List[str]:
        """Extract tất cả sản phẩm được đề cập"""
        products = []
        for turn in history:
            user_query = turn['user'].lower()
            product_patterns = [
                r'iphone\s+\d+',
                r'samsung\s+\w+',
                r'lg\s+\w+',
                r'xiaomi\s+\w+',
                r'oneplus\s+\w+'
            ]
            
            for pattern in product_patterns:
                matches = re.findall(pattern, user_query)
                products.extend([match.title() for match in matches])
        
        return list(set(products))  # Remove duplicates
    
    def generate_saq(self, history: List[Dict[str, str]], current_query: str) -> Dict[str, str]:
        """
        Main method để generate SAQ
        Returns: Dict với original query, SAQ, và metadata
        """
        saq = self.generate_saq_with_api(history, current_query)
        
        return {
            "original_query": current_query,
            "standalone_query": saq,
            "conversation_history": history,
            "method": "api" if self.api_key else "fallback"
        }


def demo_saq():
    """Demo function để test SAQ module"""
    from core.saq_improved import SAQImproved
    
    # Khởi tạo SAQ module (không cần API key cho demo)
    saq_module = SAQImproved()
    
    # Test cases từ bài báo
    test_cases = [
        {
            "history": [
                {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
            ],
            "current_query": "What about the display?",
            "expected": "What is the display size of iPhone 13?"
        },
        {
            "history": [
                {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
            ],
            "current_query": "How about iPhone 14?",
            "expected": "What is the battery size of iPhone 14?"
        },
        {
            "history": [
                {"user": "Show me 2 door refrigerators", "bot": "Here are some options: LG 242L, Samsung 300L, Whirlpool 250L"},
                {"user": "Tell me about the LG one", "bot": "LG 242L is a 2-door refrigerator..."}
            ],
            "current_query": "What's the capacity?",
            "expected": "What is the capacity of LG 242L?"
        }
    ]
    
    print("=== SAQ Demo Results ===\n")
    
    for i, test_case in enumerate(test_cases, 1):
        result = saq_module.generate_saq(
            test_case["history"], 
            test_case["current_query"]
        )
        
        print(f"Test Case {i}:")
        print(f"History: {test_case['history']}")
        print(f"Current Query: {test_case['current_query']}")
        print(f"Generated SAQ: {result['standalone_query']}")
        print(f"Expected: {test_case['expected']}")
        print(f"Method: {result['method']}")
        print("-" * 50)


if __name__ == "__main__":
    demo_saq()
