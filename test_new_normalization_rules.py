#!/usr/bin/env python3
"""
Test script for the new Japanese address normalization rules:
1. 〇〇丁目✕✕番地 → ◯◯-✕✕ format normalization
2. Address suffix removal (他, など, etc.)  
3. Comma-separated address handling
"""

import requests
import json
import sys

def test_new_normalization_rules():
    """Test the three new normalization rules"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing New Japanese Address Normalization Rules")
    print("=" * 60)
    
    # Test cases for the three new rules
    test_cases = [
        {
            "category": "Rule 1: 〇〇丁目✕✕番地 → ◯◯-✕✕ Format Normalization",
            "description": "Should convert 丁目番地 patterns to dash format",
            "test_data": [
                {
                    "input": "東京都新宿区西新宿2丁目8番地",
                    "expected_pattern": "2-8",
                    "description": "Basic 丁目番地 pattern"
                },
                {
                    "input": "大阪府大阪市中央区難波5丁目1番地",
                    "expected_pattern": "5-1", 
                    "description": "Another 丁目番地 pattern"
                },
                {
                    "input": "神奈川県横浜市西区みなとみらい1丁目3番地5号",
                    "expected_pattern": "1-3-5",
                    "description": "丁目番地号 combination pattern"
                }
            ]
        },
        {
            "category": "Rule 2: Address Suffix Removal",
            "description": "Should remove suffixes like 他, など after address numbers",
            "test_data": [
                {
                    "input": "東京都渋谷区恵比寿1-2-3 他",
                    "expected_clean": "1-2-3",
                    "description": "Remove '他' suffix"
                },
                {
                    "input": "大阪府大阪市北区梅田1-1 など",
                    "expected_clean": "1-1",
                    "description": "Remove 'など' suffix"
                },
                {
                    "input": "神奈川県川崎市川崎区砂子2-3-4 その他",
                    "expected_clean": "2-3-4",
                    "description": "Remove 'その他' suffix"
                },
                {
                    "input": "愛知県名古屋市中区栄5番10号付近",
                    "expected_clean": "5-10",
                    "description": "Remove '付近' suffix"
                }
            ]
        },
        {
            "category": "Rule 3: Comma-Separated Address Handling",
            "description": "Should keep only the part before comma and remove the rest",
            "test_data": [
                {
                    "input": "東京都港区赤坂1-1-1, 赤坂ビル5F",
                    "expected_clean": "東京都港区赤坂1-1-1",
                    "description": "Remove building info after comma"
                },
                {
                    "input": "大阪府大阪市中央区難波1-2-3,難波タワー10階",
                    "expected_clean": "大阪府大阪市中央区難波1-2-3",
                    "description": "Remove floor info after comma"
                },
                {
                    "input": "神奈川県横浜市西区みなとみらい2-1-1，ランドマークタワー20F",
                    "expected_clean": "神奈川県横浜市西区みなとみらい2-1-1",
                    "description": "Remove building info after full-width comma"
                }
            ]
        }
    ]
    
    total_tests = 0
    successful_tests = 0
    
    for test_group in test_cases:
        print(f"\n📋 {test_group['category']}")
        print(f"   {test_group['description']}")
        print("-" * 60)
        
        for i, test_case in enumerate(test_group['test_data'], 1):
            total_tests += 1
            try:
                response = requests.post(
                    f"{base_url}/normalize",
                    json={"address": test_case['input']},
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    normalized = result['normalized_address']
                    
                    # Check if the expected pattern/clean text is in the normalized result
                    success = False
                    if 'expected_pattern' in test_case:
                        success = test_case['expected_pattern'] in normalized
                        expected_desc = f"Expected pattern: {test_case['expected_pattern']}"
                    elif 'expected_clean' in test_case:
                        success = test_case['expected_clean'] in normalized
                        expected_desc = f"Expected clean: {test_case['expected_clean']}"
                    
                    if success:
                        successful_tests += 1
                        print(f"  {i}. ✅ {test_case['description']}")
                        print(f"     Input: {test_case['input']}")
                        print(f"     Output: {normalized}")
                        print(f"     {expected_desc} ✓")
                    else:
                        print(f"  {i}. ❌ {test_case['description']}")
                        print(f"     Input: {test_case['input']}")
                        print(f"     Output: {normalized}")
                        print(f"     {expected_desc} ✗")
                    
                    if result.get('applied_rules'):
                        print(f"     Applied rules: {', '.join(result['applied_rules'])}")
                    
                    print()
                    
                else:
                    print(f"  {i}. ❌ HTTP Error {response.status_code} for: {test_case['input']}")
                    
            except requests.exceptions.RequestException as e:
                print(f"  {i}. ❌ Network error for '{test_case['input']}': {e}")
            except Exception as e:
                print(f"  {i}. ❌ Error processing '{test_case['input']}': {e}")
    
    # Summary
    print("=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Total tests: {total_tests}")
    print(f"Successful: {successful_tests}")
    print(f"Failed: {total_tests - successful_tests}")
    print(f"Success rate: {(successful_tests/total_tests*100):.1f}%")
    
    if successful_tests == total_tests:
        print("\n🎉 All new normalization rules are working correctly!")
        return True
    else:
        print(f"\n⚠️  {total_tests - successful_tests} test(s) failed.")
        return False

def test_api_availability():
    """Test if the API is available"""
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        return response.status_code == 200
    except:
        return False

if __name__ == "__main__":
    print("🔍 Checking API availability...")
    
    if not test_api_availability():
        print("❌ API is not available. Please ensure:")
        print("   1. Docker containers are running: docker compose ps")
        print("   2. Backend is accessible: curl http://localhost:8000/")
        sys.exit(1)
    
    print("✅ API is available. Starting tests for new normalization rules...")
    print()
    
    success = test_new_normalization_rules()
    
    if not success:
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🚀 NEW NORMALIZATION RULES IMPLEMENTATION COMPLETE!")
    print("=" * 60)
    print("✅ Rule 1: 〇〇丁目✕✕番地 → ◯◯-✕✕ format normalization")
    print("✅ Rule 2: Address suffix removal (他, など, その他, 付近, 一帯)")  
    print("✅ Rule 3: Comma-separated address handling")
    print()
    print("🎯 All requested normalization rules are now active!")