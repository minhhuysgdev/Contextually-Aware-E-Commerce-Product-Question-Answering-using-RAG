"""
RAG Pipeline Demo với SAQ Integration
Dựa trên bài báo "Contextually Aware E-Commerce Product Question Answering using RAG"
"""

import sqlite3
import json
import pandas as pd
from typing import List, Dict, Any, Optional
from .saq_module import SAQModule
from fuzzywuzzy import fuzz, process
import re


class ProductCatalog:
    """
    Product Catalog Search Module
    Tìm kiếm sản phẩm trong catalog dựa trên SAQ
    """
    
    def __init__(self, db_path: str = "product_catalog.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize product database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT,
                brand TEXT,
                price REAL,
                specifications TEXT,
                description TEXT
            )
        ''')
        
        # Insert sample data
        sample_products = [
            (1, "iPhone 13", "Smartphone", "Apple", 699, 
             '{"display": "6.1 inch", "battery": "3227 mAh", "camera": "12MP", "storage": "128GB"}',
             "Latest iPhone with A15 Bionic chip"),
            (2, "iPhone 14", "Smartphone", "Apple", 799,
             '{"display": "6.1 inch", "battery": "3279 mAh", "camera": "12MP", "storage": "128GB"}',
             "iPhone 14 with improved camera system"),
            (3, "Samsung Galaxy S21", "Smartphone", "Samsung", 599,
             '{"display": "6.2 inch", "battery": "4000 mAh", "camera": "64MP", "storage": "128GB"}',
             "Samsung flagship with Exynos processor"),
            (4, "LG 242L Frost Free 2 Star", "Refrigerator", "LG", 450,
             '{"capacity": "242L", "doors": "2", "energy_rating": "2 Star", "type": "Frost Free"}',
             "Energy efficient 2-door refrigerator"),
            (5, "Dell Inspiron 15", "Laptop", "Dell", 899,
             '{"processor": "Intel i5", "ram": "8GB", "storage": "256GB SSD", "display": "15.6 inch"}',
             "Budget-friendly laptop for everyday use"),
            (6, "HP Pavilion", "Laptop", "HP", 999,
             '{"processor": "Intel i7", "ram": "16GB", "storage": "512GB SSD", "display": "15.6 inch"}',
             "High-performance laptop for professionals"),
            (7, "ASUS ROG Gaming Laptop", "Gaming Laptop", "ASUS", 1499,
             '{"processor": "Intel i7", "ram": "16GB", "storage": "1TB SSD", "gpu": "RTX 3070"}',
             "Gaming laptop with RTX graphics"),
            (8, "iPhone SE", "Smartphone", "Apple", 429,
             '{"display": "4.7 inch", "battery": "1821 mAh", "camera": "12MP", "storage": "64GB"}',
             "Compact iPhone with A15 Bionic chip")
        ]
        
        cursor.executemany('''
            INSERT OR REPLACE INTO products (id, name, category, brand, price, specifications, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_products)
        
        conn.commit()
        conn.close()
    
    def search_products(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search products based on query"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all products
        cursor.execute('SELECT * FROM products')
        products = cursor.fetchall()
        conn.close()
        
        # Convert to list of dicts
        product_list = []
        for product in products:
            product_list.append({
                "id": product[0],
                "name": product[1],
                "category": product[2],
                "brand": product[3],
                "price": product[4],
                "specifications": json.loads(product[5]),
                "description": product[6]
            })
        
        # Fuzzy matching
        matches = []
        for product in product_list:
            # Calculate similarity scores
            name_score = fuzz.partial_ratio(query.lower(), product["name"].lower())
            brand_score = fuzz.partial_ratio(query.lower(), product["brand"].lower())
            category_score = fuzz.partial_ratio(query.lower(), product["category"].lower())
            
            # Weighted score
            total_score = (name_score * 0.5 + brand_score * 0.3 + category_score * 0.2)
            
            if total_score > 30:  # Threshold
                matches.append((product, total_score))
        
        # Sort by score and return top matches
        matches.sort(key=lambda x: x[1], reverse=True)
        return [match[0] for match in matches[:limit]]


class IntentClassifier:
    """
    Intent Classification Module
    Phân loại intent của query (product_spec, offers, comparison, etc.)
    """
    
    def __init__(self):
        self.intent_keywords = {
            "product_spec": ["specification", "spec", "details", "features", "size", "capacity", "battery", "display", "camera", "storage", "ram", "processor"],
            "offers": ["price", "cost", "discount", "offer", "deal", "sale", "cheap", "expensive"],
            "comparison": ["compare", "vs", "versus", "better", "best", "difference", "which"],
            "availability": ["available", "stock", "inventory", "shipping", "delivery"],
            "reviews": ["review", "rating", "feedback", "opinion", "experience"],
            "support": ["help", "support", "warranty", "service", "repair"]
        }
    
    def classify_intent(self, query: str) -> Dict[str, Any]:
        """Classify query intent"""
        query_lower = query.lower()
        
        # Calculate scores for each intent
        intent_scores = {}
        for intent, keywords in self.intent_keywords.items():
            score = sum(1 for keyword in keywords if keyword in query_lower)
            intent_scores[intent] = score
        
        # Get top intent
        top_intent = max(intent_scores, key=intent_scores.get)
        confidence = intent_scores[top_intent] / len(query.split())
        
        return {
            "intent": top_intent,
            "confidence": confidence,
            "all_scores": intent_scores
        }


class DocumentRetriever:
    """
    Document Retrieval Module
    Tìm kiếm thông tin liên quan từ product database
    """
    
    def __init__(self, catalog: ProductCatalog):
        self.catalog = catalog
    
    def retrieve_documents(self, saq: str, intent: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Retrieve relevant documents based on SAQ and intent"""
        # Search products
        products = self.catalog.search_products(saq, limit)
        
        # Format documents
        documents = []
        for product in products:
            doc = {
                "product_id": product["id"],
                "product_name": product["name"],
                "category": product["category"],
                "brand": product["brand"],
                "price": product["price"],
                "specifications": product["specifications"],
                "description": product["description"],
                "relevance_score": self._calculate_relevance(saq, product, intent)
            }
            documents.append(doc)
        
        # Sort by relevance
        documents.sort(key=lambda x: x["relevance_score"], reverse=True)
        return documents
    
    def _calculate_relevance(self, query: str, product: Dict[str, Any], intent: str) -> float:
        """Calculate relevance score"""
        query_lower = query.lower()
        product_name = product["name"].lower()
        brand = product["brand"].lower()
        
        # Base relevance
        relevance = 0.0
        
        # Name matching
        if any(word in product_name for word in query_lower.split()):
            relevance += 0.4
        
        # Brand matching
        if any(word in brand for word in query_lower.split()):
            relevance += 0.3
        
        # Intent-specific relevance
        if intent == "product_spec":
            # Check if query asks for specific specs
            spec_terms = ["size", "capacity", "battery", "display", "camera", "storage", "ram"]
            if any(term in query_lower for term in spec_terms):
                relevance += 0.3
        
        return min(relevance, 1.0)


class ResponseGenerator:
    """
    Response Generation Module
    Tạo câu trả lời dựa trên retrieved documents
    """
    
    def __init__(self):
        self.response_templates = {
            "product_spec": "Based on the product information, {specification}",
            "offers": "The current price for {product_name} is ${price}",
            "comparison": "Here's a comparison of the products you're interested in",
            "availability": "The product {product_name} is currently available",
            "reviews": "Based on customer reviews, {product_name} has received positive feedback",
            "support": "For support regarding {product_name}, please contact our customer service"
        }
    
    def generate_response(self, saq: str, intent: str, documents: List[Dict[str, Any]]) -> str:
        """Generate response based on SAQ, intent, and documents"""
        if not documents:
            return "I couldn't find relevant information for your query. Please try rephrasing your question."
        
        # Get top document
        top_doc = documents[0]
        product_name = top_doc["product_name"]
        specifications = top_doc["specifications"]
        
        # Generate response based on intent
        if intent == "product_spec":
            # Extract specific specification from query
            spec_value = self._extract_specification(saq, specifications)
            if spec_value:
                return f"The {spec_value} of {product_name} is {spec_value}."
            else:
                return f"Here are the specifications for {product_name}: {json.dumps(specifications, indent=2)}"
        
        elif intent == "offers":
            return f"The current price for {product_name} is ${top_doc['price']}."
        
        elif intent == "comparison":
            if len(documents) > 1:
                comparison = f"Here's a comparison:\n"
                for doc in documents[:3]:
                    comparison += f"- {doc['product_name']}: ${doc['price']}\n"
                return comparison
            else:
                return f"Here's information about {product_name}: ${top_doc['price']}"
        
        else:
            return f"Based on your query about {product_name}, here's the information: {top_doc['description']}"
    
    def _extract_specification(self, query: str, specifications: Dict[str, Any]) -> Optional[str]:
        """Extract specific specification from query"""
        query_lower = query.lower()
        
        # Map query terms to spec keys
        spec_mapping = {
            "battery": "battery",
            "display": "display",
            "camera": "camera",
            "storage": "storage",
            "ram": "ram",
            "processor": "processor",
            "capacity": "capacity",
            "size": "display"
        }
        
        for term, spec_key in spec_mapping.items():
            if term in query_lower and spec_key in specifications:
                return f"{spec_key}: {specifications[spec_key]}"
        
        return None


class RAGPipeline:
    """
    Complete RAG Pipeline với SAQ Integration
    """
    
    def __init__(self, api_key: str = None):
        self.saq_module = SAQModule(api_key)
        self.catalog = ProductCatalog()
        self.intent_classifier = IntentClassifier()
        self.retriever = DocumentRetriever(self.catalog)
        self.generator = ResponseGenerator()
    
    def process_query(self, conversation_history: List[Dict[str, str]], current_query: str) -> Dict[str, Any]:
        """
        Main pipeline: SAQ → Catalog Search → Intent → Retrieval → Generation
        """
        # Step 1: SAQ Generation
        saq_result = self.saq_module.generate_saq(conversation_history, current_query)
        saq = saq_result["standalone_query"]
        
        # Step 2: Intent Classification
        intent_result = self.intent_classifier.classify_intent(saq)
        intent = intent_result["intent"]
        
        # Step 3: Document Retrieval
        documents = self.retriever.retrieve_documents(saq, intent)
        
        # Step 4: Response Generation
        response = self.generator.generate_response(saq, intent, documents)
        
        return {
            "original_query": current_query,
            "standalone_query": saq,
            "intent": intent,
            "intent_confidence": intent_result["confidence"],
            "retrieved_documents": documents,
            "response": response,
            "conversation_history": conversation_history
        }


def demo_rag_pipeline():
    """Demo RAG pipeline"""
    print("=== RAG Pipeline Demo ===\n")
    
    # Initialize pipeline
    pipeline = RAGPipeline()
    
    # Test cases
    test_cases = [
        {
            "history": [
                {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
            ],
            "query": "What about the display?",
            "expected_intent": "product_spec"
        },
        {
            "history": [
                {"user": "Show me laptops under $1000", "bot": "Here are some options: Dell Inspiron 15 ($899), HP Pavilion ($999)"},
                {"user": "Tell me about the Dell", "bot": "Dell Inspiron 15: Intel i5, 8GB RAM, 256GB SSD, $899"}
            ],
            "query": "What's the storage?",
            "expected_intent": "product_spec"
        },
        {
            "history": [
                {"user": "Compare iPhone 13 and Samsung Galaxy S21", "bot": "iPhone 13: $699, Samsung Galaxy S21: $599"}
            ],
            "query": "Which is cheaper?",
            "expected_intent": "offers"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"Test Case {i}:")
        print(f"History: {test_case['history']}")
        print(f"Query: {test_case['query']}")
        
        result = pipeline.process_query(test_case["history"], test_case["query"])
        
        print(f"SAQ: {result['standalone_query']}")
        print(f"Intent: {result['intent']} (confidence: {result['intent_confidence']:.2f})")
        print(f"Response: {result['response']}")
        print(f"Retrieved {len(result['retrieved_documents'])} documents")
        print("-" * 50)


if __name__ == "__main__":
    demo_rag_pipeline()
