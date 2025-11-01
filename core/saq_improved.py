"""
SAQ Improved - Xử lý đúng theo bài báo nghiên cứu
Implement đầy đủ 2 nhiệm vụ chính:
1. Giải quyết co-reference (đại từ, tham chiếu)
2. Làm rõ sản phẩm (product disambiguation)

Công thức: q'(i) = SAQ(q(i), H(i-1))
"""

import re
from typing import List, Dict, Any, Optional, Tuple


class SAQImproved:
    """
    SAQ Implementation cải thiện theo đúng bài báo
    Xử lý đầy đủ các trường hợp từ Table 1
    """
    
    def __init__(self):
        self.product_patterns = [
            r'iphone\s+\d+',
            r'samsung\s+[\w\s]+',
            r'lg\s+[\w\s]+',
            r'dell\s+[\w\s]+',
            r'hp\s+[\w\s]+',
            r'asus\s+[\w\s]+',
            r'xiaomi\s+[\w\s]+',
            r'oneplus\s+[\w\s]+',
            r'whirlpool\s+[\w\s]+',
            r'apple\s+[\w\s]+',
            r'msi\s+[\w\s]+',
            r'alienware\s+[\w\s]+'
        ]
        
        # Co-reference patterns
        self.coreference_patterns = [
            (r'\bit\b', 'it'),
            (r'\bthis\b', 'this'),
            (r'\bthat\b', 'that'),
            (r'\bthe phone\b', 'the phone'),
            (r'\bthe product\b', 'the product'),
            (r'\bthe device\b', 'the device'),
            (r'\bthe laptop\b', 'the laptop'),
            (r'\bthe fridge\b', 'the fridge'),
            (r'\bthe refrigerator\b', 'the refrigerator'),
            (r'\bthe one\b', 'the one'),
            (r'\bthe (first|second|third|fourth)\s+one\b', 'ordinal one'),
            (r'\bthe\s+([A-Z]{2,})\s+one\b', 'brand one'),
            (r'\b([A-Z]{2,})\s+one\b', 'brand one short'),
        ]
    
    def generate_saq(self, history: List[Dict[str, str]], current_query: str) -> Dict[str, Any]:
        """
        Generate SAQ theo công thức: q'(i) = SAQ(q(i), H(i-1))
        
        Args:
            history: Lịch sử hội thoại H(i-1) = [(user1, bot1), (user2, bot2), ...]
            current_query: Câu hỏi hiện tại q(i)
        
        Returns:
            Dict với original_query, standalone_query, và metadata
        """
        if not history:
            return {
                "original_query": current_query,
                "standalone_query": current_query,
                "conversation_history": history,
                "method": "no_history",
                "improvements": []
            }
        
        # Bước 1: Extract context từ history
        context = self._extract_context(history)
        
        # Bước 2: Resolve co-references
        saq, coref_resolved = self._resolve_coreferences(current_query, context)
        
        # Bước 3: Disambiguate products
        saq, product_resolved = self._disambiguate_products(saq, context)
        
        # Bước 4: Complete query với topic từ history
        saq, topic_resolved = self._complete_query_with_topic(saq, context)
        
        # Bước 5: Format final SAQ
        saq = self._format_saq(saq)
        
        improvements = []
        if coref_resolved:
            improvements.append("co-reference")
        if product_resolved:
            improvements.append("product_disambiguation")
        if topic_resolved:
            improvements.append("topic_completion")
        
        return {
            "original_query": current_query,
            "standalone_query": saq,
            "conversation_history": history,
            "method": "improved_saq",
            "improvements": improvements,
            "context": context
        }
    
    def _extract_context(self, history: List[Dict[str, str]]) -> Dict[str, Any]:
        """Extract context từ conversation history"""
        context = {
            "products": [],
            "product_details": {},  # product -> full name
            "last_topic": None,
            "last_product": None,
            "product_list": [],  # Danh sách sản phẩm được liệt kê
            "all_mentions": []  # Tất cả products được mention
        }
        
        for turn in history:
            user_q = turn['user']
            bot_r = turn.get('bot', '')
            
            # Extract products từ user query
            products = self._extract_products(user_q)
            context["products"].extend(products)
            context["all_mentions"].extend(products)
            
            # Extract products từ bot response (có thể có list)
            bot_products = self._extract_products(bot_r)
            if bot_products:
                context["product_list"].extend(bot_products)
                context["all_mentions"].extend(bot_products)
            
            # Extract topic từ user query
            topic = self._extract_topic(user_q)
            if topic:
                context["last_topic"] = topic
                # Map topic với product
                if products:
                    context["last_product"] = products[-1]
                    if products[-1] not in context["product_details"]:
                        context["product_details"][products[-1]] = products[-1]
        
        # Store full product names từ bot response
        if history:
            last_bot = history[-1].get('bot', '')
            # Extract full product names (như "LG 242L Frost Free 2 Star")
            full_names = self._extract_full_product_names(last_bot)
            
            # Also check all bot responses
            for turn in history:
                bot_text = turn.get('bot', '')
                # Pattern: "LG 242L Frost Free 2 Star" or "LG 242L Frost Free, Samsung 300L"
                # Match full names with numbers and descriptions
                pattern = r'([A-Z]{2,}\s+\d+[A-Z]?\s+[^,\.\n]{5,30})'
                matches = re.finditer(pattern, bot_text, re.IGNORECASE)
                for match in matches:
                    full_name = match.group(1).strip()
                    if len(full_name) > 8:  # Filter short matches
                        # Map to any mentioned product with same brand
                        brand = full_name.split()[0]
                        for prod in context["all_mentions"]:
                            if brand.lower() in prod.lower() or prod.lower() in brand.lower():
                                context["product_details"][prod] = full_name
                                # Also map brand to full name
                                context["product_details"][brand] = full_name
                                break
            
            for full_name in full_names:
                for prod in context["all_mentions"]:
                    if prod.lower() in full_name.lower() or full_name.lower() in prod.lower():
                        context["product_details"][prod] = full_name
                        break
        
        # Remove duplicates
        context["products"] = list(set(context["products"]))
        context["all_mentions"] = list(set(context["all_mentions"]))
        
        return context
    
    def _extract_products(self, text: str) -> List[str]:
        """Extract product names từ text"""
        products = []
        text_lower = text.lower()
        
        for pattern in self.product_patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                product = match.group().strip()
                # Capitalize properly
                product = ' '.join(word.capitalize() for word in product.split())
                products.append(product)
        
        return products
    
    def _extract_full_product_names(self, text: str) -> List[str]:
        """Extract full product names (ví dụ: "LG 242L Frost Free 2 Star")"""
        # Pattern cho full names: Brand + Number + Description
        patterns = [
            r'([A-Z]{2,}\s+\d+[A-Z]?\s+[^,\n\.]+)',
            r'([A-Z][a-z]+\s+\d+[A-Z]?\s+[^,\n\.]+)',
        ]
        
        full_names = []
        for pattern in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                full_name = match.group(1).strip()
                if len(full_name) > 10:  # Filter out short matches
                    full_names.append(full_name)
        
        return full_names
    
    def _extract_topic(self, query: str) -> Optional[str]:
        """Extract topic từ query (ví dụ: "battery size", "display", "capacity")"""
        query_lower = query.lower()
        
        topic_map = {
            "battery": "battery size",
            "display": "display size",
            "screen": "display size",
            "capacity": "capacity",
            "storage": "storage capacity",
            "camera": "camera specification",
            "price": "price",
            "cost": "price",
            "ram": "RAM",
            "processor": "processor",
            "specification": "specification",
            "spec": "specification"
        }
        
        for keyword, topic in topic_map.items():
            if keyword in query_lower:
                return topic
        
        return None
    
    def _resolve_coreferences(self, query: str, context: Dict[str, Any]) -> Tuple[str, bool]:
        """
        Nhiệm vụ 1: Giải quyết co-reference
        Thay "it", "this", "that" bằng product cụ thể
        """
        saq = query
        resolved = False
        
        if not context["products"] and not context["last_product"]:
            return saq, False
        
        # Get last mentioned product
        last_product = context["last_product"] or (context["products"][-1] if context["products"] else None)
        
        if not last_product:
            return saq, False
        
        # Replace pronouns
        replacements = [
            (r'\bits\b', last_product + "'s"),  # "its" -> "iPhone 13's"
            (r'\bit\b', last_product),
            (r'\bthis\b', last_product),
            (r'\bthat\b', last_product),
            (r'\bthe phone\b', last_product),
            (r'\bthe product\b', last_product),
            (r'\bthe device\b', last_product),
            (r'\bthe laptop\b', last_product),
            (r'\bthe fridge\b', last_product),
            (r'\bthe refrigerator\b', last_product),
        ]
        
        for pattern, replacement in replacements:
            if re.search(pattern, saq, re.IGNORECASE):
                saq = re.sub(pattern, replacement, saq, flags=re.IGNORECASE)
                resolved = True
        
        # Replace "the one", "this one"
        if re.search(r'\bthe\s+one\b|\bthis\s+one\b', saq, re.IGNORECASE):
            saq = re.sub(r'\b(the|this)\s+one\b', last_product, saq, flags=re.IGNORECASE)
            resolved = True
        
        return saq, resolved
    
    def _disambiguate_products(self, query: str, context: Dict[str, Any]) -> Tuple[str, bool]:
        """
        Nhiệm vụ 2: Làm rõ sản phẩm
        Resolve "the second one", "the LG one", "LG fridge" thành tên chính xác
        """
        saq = query
        resolved = False
        
        # Case 1: "the first one", "the second one"
        ordinal_match = re.search(r'the\s+(first|second|third|fourth)\s+one', saq, re.IGNORECASE)
        if ordinal_match:
            ordinal = ordinal_match.group(1).lower()
            index_map = {"first": 0, "second": 1, "third": 2, "fourth": 3}
            idx = index_map.get(ordinal, 0)
            
            if context["product_list"] and idx < len(context["product_list"]):
                product = context["product_list"][idx]
                saq = re.sub(r'the\s+(first|second|third|fourth)\s+one', product, saq, flags=re.IGNORECASE)
                resolved = True
            elif context["all_mentions"] and idx < len(context["all_mentions"]):
                product = context["all_mentions"][idx]
                saq = re.sub(r'the\s+(first|second|third|fourth)\s+one', product, saq, flags=re.IGNORECASE)
                resolved = True
        
        # Case 2: "the LG one", "the Samsung one", "LG fridge"
        brand_match = re.search(r'(the\s+)?([A-Z]{2,})\s+(one|fridge|laptop|phone|product)', saq)
        if brand_match:
            brand = brand_match.group(2)
            # Find product với brand này
            for product in context["all_mentions"]:
                if brand.lower() in product.lower():
                    # Prefer full name nếu có
                    full_name = context["product_details"].get(product, product)
                    saq = re.sub(r'(the\s+)?([A-Z]{2,})\s+(one|fridge|laptop|phone|product)', full_name, saq, flags=re.IGNORECASE)
                    resolved = True
                    break
        
        # Case 3: "LG fridge" -> "LG 242L Frost Free 2 Star"
        brand_product_match = re.search(r'([A-Z]{2,})\s+(fridge|laptop|phone)', saq, re.IGNORECASE)
        if brand_product_match:
            brand = brand_product_match.group(1)
            # Find full name trong product_details
            best_match = None
            best_length = 0
            
            # First check direct brand match
            if brand in context["product_details"]:
                best_match = context["product_details"][brand]
                best_length = len(best_match)
            
            # Check all products with same brand
            for prod, full_name in context["product_details"].items():
                if brand.lower() in prod.lower() or brand.lower() in full_name.lower():
                    if len(full_name) > best_length:
                        best_match = full_name
                        best_length = len(full_name)
            
            if best_match:
                saq = re.sub(r'([A-Z]{2,})\s+(fridge|laptop|phone)', best_match, saq, flags=re.IGNORECASE)
                resolved = True
        
        return saq, resolved
    
    def _complete_query_with_topic(self, query: str, context: Dict[str, Any]) -> Tuple[str, bool]:
        """
        Complete query với topic từ history
        Ví dụ: "What about the display?" -> "What is the display size of iPhone 13?"
        """
        saq = query
        resolved = False
        
        # Pattern 1: "What about X?" -> "What is the X of [product]?"
        what_about_match = re.search(r'what\s+about\s+the?\s*([^?]+)\?', saq, re.IGNORECASE)
        if what_about_match:
            topic = what_about_match.group(1).strip()
            product = context["last_product"] or (context["products"][-1] if context["products"] else None)
            if product:
                # Normalize topic
                if not any(word in topic.lower() for word in ["size", "capacity", "specification"]):
                    if "display" in topic.lower() or "screen" in topic.lower():
                        topic = "display size"
                    elif "battery" in topic.lower():
                        topic = "battery size"
                    else:
                        topic = topic + " of"
                
                saq = f"What is the {topic} of {product}?"
                resolved = True
        
        # Pattern 2: "How about [new product]?" -> "What is [last topic] of [new product]?"
        how_about_match = re.search(r'how\s+about\s+([^?]+)\?', saq, re.IGNORECASE)
        if how_about_match:
            new_product_text = how_about_match.group(1).strip()
            # Extract product name
            new_products = self._extract_products(new_product_text)
            if new_products and context["last_topic"]:
                new_product = new_products[0]
                saq = f"What is the {context['last_topic']} of {new_product}?"
                resolved = True
        
        # Pattern 3: "Show me X for this Y" -> "Show me X for [product]"
        show_match = re.search(r'show\s+me\s+([^for]+)\s+for\s+(this|that|it|the)', saq, re.IGNORECASE)
        if show_match:
            item = show_match.group(1).strip()
            product = context["last_product"] or (context["products"][-1] if context["products"] else None)
            if product:
                saq = f"Show me {item} for {product}"
                resolved = True
        
        return saq, resolved
    
    def _format_saq(self, saq: str) -> str:
        """Format final SAQ cho đẹp"""
        # Remove extra spaces
        saq = re.sub(r'\s+', ' ', saq).strip()
        
        # Ensure proper punctuation
        if not saq.endswith(('?', '!', '.')):
            if any(word in saq.lower() for word in ['what', 'how', 'which', 'when', 'where', 'who', 'why']):
                saq += '?'
            else:
                saq += '.'
        
        return saq


# Convenience function
def generate_saq(history: List[Dict[str, str]], current_query: str) -> Dict[str, Any]:
    """Generate SAQ - convenience function"""
    saq_module = SAQImproved()
    return saq_module.generate_saq(history, current_query)
