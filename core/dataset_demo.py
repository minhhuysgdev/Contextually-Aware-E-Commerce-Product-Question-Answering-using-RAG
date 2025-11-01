"""
Dataset Demo cho SAQ
Dựa trên các ví dụ từ Table 1 trong bài báo nghiên cứu
"""

import json
import pandas as pd
from typing import List, Dict, Any


class SAQDataset:
    """
    Dataset demo cho SAQ với các test cases từ bài báo
    """
    
    def __init__(self):
        self.test_cases = self._load_test_cases()
        self.evaluation_metrics = {
            "overall_accuracy": 0.0,
            "turn_1_accuracy": 0.0,
            "turn_gt1_accuracy": 0.0,
            "hallucination_rate": 0.0
        }
    
    def _load_test_cases(self) -> List[Dict[str, Any]]:
        """Load test cases từ Table 1 trong bài báo"""
        return [
            {
                "id": 1,
                "scenario": "Follow-up on same product",
                "conversation_history": [
                    {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
                ],
                "current_query": "What about the display?",
                "expected_saq": "What is the display size of iPhone 13?",
                "turn_number": 2,
                "product_context": "iPhone 13"
            },
            {
                "id": 2,
                "scenario": "Switch to a new product",
                "conversation_history": [
                    {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
                ],
                "current_query": "How about iPhone 14?",
                "expected_saq": "What is the battery size of iPhone 14?",
                "turn_number": 2,
                "product_context": "iPhone 14"
            },
            {
                "id": 3,
                "scenario": "Product → Accessory search",
                "conversation_history": [
                    {"user": "Battery size of iPhone 13?", "bot": "3227 mAh"}
                ],
                "current_query": "Show me cases for this phone",
                "expected_saq": "Show me cases for iPhone 13",
                "turn_number": 2,
                "product_context": "iPhone 13"
            },
            {
                "id": 4,
                "scenario": "Browsing → Specific product",
                "conversation_history": [
                    {"user": "Show 2 door refrigerators", "bot": "Here are some options: LG 242L Frost Free, Samsung 300L, Whirlpool 250L"},
                    {"user": "Tell me about the LG one", "bot": "LG 242L Frost Free 2 Star is a 2-door refrigerator with 242L capacity"}
                ],
                "current_query": "Capacity of LG fridge?",
                "expected_saq": "What is the capacity of LG 242L Frost Free 2 Star?",
                "turn_number": 3,
                "product_context": "LG 242L Frost Free 2 Star"
            },
            {
                "id": 5,
                "scenario": "Multi-product comparison",
                "conversation_history": [
                    {"user": "Compare iPhone 13 and Samsung Galaxy S21", "bot": "iPhone 13: 6.1 inch display, 3227 mAh battery. Samsung Galaxy S21: 6.2 inch display, 4000 mAh battery"},
                    {"user": "Which has better battery?", "bot": "Samsung Galaxy S21 has better battery life with 4000 mAh vs 3227 mAh"}
                ],
                "current_query": "What about the first one's camera?",
                "expected_saq": "What is the camera specification of iPhone 13?",
                "turn_number": 3,
                "product_context": "iPhone 13"
            },
            {
                "id": 6,
                "scenario": "Ambiguous reference resolution",
                "conversation_history": [
                    {"user": "Show me laptops under $1000", "bot": "Here are some options: Dell Inspiron 15, HP Pavilion, Lenovo IdeaPad"},
                    {"user": "Tell me about the Dell", "bot": "Dell Inspiron 15: Intel i5, 8GB RAM, 256GB SSD, $899"},
                    {"user": "How about the HP?", "bot": "HP Pavilion: Intel i7, 16GB RAM, 512GB SSD, $999"}
                ],
                "current_query": "What's the storage of the second one?",
                "expected_saq": "What is the storage capacity of HP Pavilion?",
                "turn_number": 4,
                "product_context": "HP Pavilion"
            },
            {
                "id": 7,
                "scenario": "Cross-category reference",
                "conversation_history": [
                    {"user": "Show me gaming laptops", "bot": "Here are gaming laptops: ASUS ROG, MSI Gaming, Alienware"},
                    {"user": "What about the ASUS?", "bot": "ASUS ROG: RTX 3070, Intel i7, 16GB RAM, $1499"},
                    {"user": "Show me gaming mice", "bot": "Here are gaming mice: Razer DeathAdder, Logitech G Pro, SteelSeries Rival"}
                ],
                "current_query": "Is it wireless?",
                "expected_saq": "Is the ASUS ROG wireless?",
                "turn_number": 4,
                "product_context": "ASUS ROG"
            },
            {
                "id": 8,
                "scenario": "Complex pronoun resolution",
                "conversation_history": [
                    {"user": "I'm looking for a smartphone", "bot": "What's your budget?"},
                    {"user": "Around $500", "bot": "Here are some options: iPhone SE, Samsung Galaxy A52, OnePlus Nord"},
                    {"user": "Tell me about the iPhone", "bot": "iPhone SE: A15 Bionic chip, 4.7 inch display, 1821 mAh battery, $429"},
                    {"user": "How about the Samsung?", "bot": "Samsung Galaxy A52: Snapdragon 720G, 6.5 inch display, 4500 mAh battery, $399"}
                ],
                "current_query": "Does it have wireless charging?",
                "expected_saq": "Does Samsung Galaxy A52 have wireless charging?",
                "turn_number": 5,
                "product_context": "Samsung Galaxy A52"
            }
        ]
    
    def get_test_case(self, case_id: int) -> Dict[str, Any]:
        """Get specific test case by ID"""
        for case in self.test_cases:
            if case["id"] == case_id:
                return case
        raise ValueError(f"Test case {case_id} not found")
    
    def get_all_test_cases(self) -> List[Dict[str, Any]]:
        """Get all test cases"""
        return self.test_cases
    
    def get_cases_by_turn(self, turn_number: int) -> List[Dict[str, Any]]:
        """Get test cases by turn number"""
        return [case for case in self.test_cases if case["turn_number"] == turn_number]
    
    def get_cases_by_scenario(self, scenario: str) -> List[Dict[str, Any]]:
        """Get test cases by scenario type"""
        return [case for case in self.test_cases if scenario.lower() in case["scenario"].lower()]
    
    def evaluate_saq(self, predicted_saq: str, expected_saq: str) -> Dict[str, Any]:
        """
        Đánh giá SAQ prediction
        Returns metrics: exact_match, semantic_similarity, etc.
        """
        # Exact match
        exact_match = predicted_saq.lower().strip() == expected_saq.lower().strip()
        
        # Semantic similarity (simplified)
        predicted_words = set(predicted_saq.lower().split())
        expected_words = set(expected_saq.lower().split())
        
        if len(expected_words) == 0:
            semantic_similarity = 1.0 if len(predicted_words) == 0 else 0.0
        else:
            intersection = predicted_words.intersection(expected_words)
            semantic_similarity = len(intersection) / len(expected_words)
        
        # Check for hallucination (thêm thông tin không có trong context)
        hallucination_indicators = [
            "specifically", "exactly", "precisely", "definitely",
            "confirmed", "verified", "guaranteed"
        ]
        hallucination = any(indicator in predicted_saq.lower() for indicator in hallucination_indicators)
        
        return {
            "exact_match": exact_match,
            "semantic_similarity": semantic_similarity,
            "hallucination": hallucination,
            "predicted": predicted_saq,
            "expected": expected_saq
        }
    
    def batch_evaluate(self, predictions: List[Dict[str, str]]) -> Dict[str, float]:
        """
        Batch evaluation cho tất cả test cases
        predictions: List of {"id": int, "predicted_saq": str}
        """
        results = []
        
        for pred in predictions:
            case_id = pred["id"]
            predicted_saq = pred["predicted_saq"]
            
            # Find corresponding test case
            test_case = self.get_test_case(case_id)
            expected_saq = test_case["expected_saq"]
            
            # Evaluate
            evaluation = self.evaluate_saq(predicted_saq, expected_saq)
            evaluation["case_id"] = case_id
            evaluation["turn_number"] = test_case["turn_number"]
            evaluation["scenario"] = test_case["scenario"]
            
            results.append(evaluation)
        
        # Calculate metrics
        total_cases = len(results)
        exact_matches = sum(1 for r in results if r["exact_match"])
        hallucinations = sum(1 for r in results if r["hallucination"])
        avg_semantic_similarity = sum(r["semantic_similarity"] for r in results) / total_cases
        
        # Turn-based metrics
        turn_1_cases = [r for r in results if r["turn_number"] == 1]
        turn_gt1_cases = [r for r in results if r["turn_number"] > 1]
        
        turn_1_accuracy = sum(1 for r in turn_1_cases if r["exact_match"]) / len(turn_1_cases) if turn_1_cases else 0
        turn_gt1_accuracy = sum(1 for r in turn_gt1_cases if r["exact_match"]) / len(turn_gt1_cases) if turn_gt1_cases else 0
        
        metrics = {
            "overall_accuracy": exact_matches / total_cases,
            "turn_1_accuracy": turn_1_accuracy,
            "turn_gt1_accuracy": turn_gt1_accuracy,
            "hallucination_rate": hallucinations / total_cases,
            "avg_semantic_similarity": avg_semantic_similarity,
            "total_cases": total_cases,
            "exact_matches": exact_matches,
            "hallucinations": hallucinations
        }
        
        return metrics
    
    def export_to_csv(self, filename: str = "saq_dataset.csv"):
        """Export dataset to CSV"""
        df_data = []
        for case in self.test_cases:
            df_data.append({
                "id": case["id"],
                "scenario": case["scenario"],
                "turn_number": case["turn_number"],
                "product_context": case["product_context"],
                "current_query": case["current_query"],
                "expected_saq": case["expected_saq"],
                "conversation_history": json.dumps(case["conversation_history"])
            })
        
        df = pd.DataFrame(df_data)
        df.to_csv(filename, index=False)
        print(f"Dataset exported to {filename}")
    
    def export_to_json(self, filename: str = "saq_dataset.json"):
        """Export dataset to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.test_cases, f, indent=2, ensure_ascii=False)
        print(f"Dataset exported to {filename}")


def demo_dataset():
    """Demo function để test dataset"""
    dataset = SAQDataset()
    
    print("=== SAQ Dataset Demo ===\n")
    
    # Show all test cases
    print(f"Total test cases: {len(dataset.get_all_test_cases())}")
    
    # Show by scenario
    scenarios = ["Follow-up", "Switch", "Accessory", "Browsing", "Multi-product", "Ambiguous", "Cross-category", "Complex"]
    for scenario in scenarios:
        cases = dataset.get_cases_by_scenario(scenario)
        print(f"{scenario} cases: {len(cases)}")
    
    # Show by turn number
    for turn in [1, 2, 3, 4, 5]:
        cases = dataset.get_cases_by_turn(turn)
        if cases:
            print(f"Turn {turn} cases: {len(cases)}")
    
    # Show sample test case
    print("\n=== Sample Test Case ===")
    sample_case = dataset.get_test_case(1)
    print(f"Scenario: {sample_case['scenario']}")
    print(f"History: {sample_case['conversation_history']}")
    print(f"Current Query: {sample_case['current_query']}")
    print(f"Expected SAQ: {sample_case['expected_saq']}")
    
    # Export dataset
    dataset.export_to_json("saq_dataset.json")
    dataset.export_to_csv("saq_dataset.csv")


if __name__ == "__main__":
    demo_dataset()
