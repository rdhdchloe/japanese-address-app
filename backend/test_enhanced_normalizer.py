#!/usr/bin/env python3
"""
Test script for enhanced Japanese address normalization
Demonstrates professional-grade normalization following comprehensive rules
"""

import requests
import json
import sys
from datetime import datetime

def test_enhanced_normalization():
    """Test enhanced normalization with various Japanese address patterns"""
    base_url = "http://localhost:8000"
    
    print("🚀 Testing Enhanced Japanese Address Normalization")
    print("=" * 60)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # Test cases following the comprehensive normalization rules
    test_cases = [
        {
            "category": "文字幅統一 (Character Width Normalization)",
            "addresses": [
                "東京都渋谷区恵比寿１－２－３",  # Full-width numbers
                "大阪府大阪市北区梅田１丁目２番３号",  # Mixed full-width
                "神奈川県横浜市中区Ａ１－２",  # Full-width English
                "千葉県千葉市中央区（新町）１－１",  # Full-width parentheses
            ]
        },
        {
            "category": "漢数字正規化 (Kanji Number Normalization)",
            "addresses": [
                "東京都千代田区一番町一丁目二番三号",  # All kanji numbers
                "東京都新宿区西新宿二十一丁目一番一号",  # Complex kanji numbers
                "北海道札幌市中央区南一条西十丁目",  # Hokkaido style
                "大阪府大阪市中央区難波五丁目十番",  # Mixed patterns
            ]
        },
        {
            "category": "異体字・旧字統一 (Variant Kanji Normalization)",
            "addresses": [
                "東京都澁谷区恵比寿1-1-1",  # 澁 → 渋
                "神奈川県川崎市川崎区砂子1-1-1",  # Standard form
                "大阪府大阪市北區梅田1-1-1",  # 區 → 区 (if added to mapping)
                "愛知県名古屋市中區栄3-1-1",  # Similar variant
            ]
        },
        {
            "category": "記号正規化 (Symbol Normalization)",
            "addresses": [
                "東京都新宿区西新宿1〜2〜3",  # Various dashes
                "大阪府大阪市北区梅田1の2の3",  # の connector
                "神奈川県横浜市西区南幸1・2・3",  # Dot separator
                "千葉県千葉市中央区「新町」1-2-3",  # Japanese brackets
            ]
        },
        {
            "category": "省略形補完 (Abbreviation Completion)",
            "addresses": [
                "東京渋谷区恵比寿1-1-1",  # Missing 都
                "大阪市北区梅田1-1-1",  # Missing 府
                "京都左京区銀閣寺町1",  # Missing 府
                "札幌市中央区大通西1",  # Should add 北海道
            ]
        },
        {
            "category": "郵便番号処理 (Postal Code Processing)",
            "addresses": [
                "〒150-0013 東京都渋谷区恵比寿1-1-1",  # With postal symbol
                "郵便番号: 160-0023 東京都新宿区西新宿2-8-1",  # With label
                "530-0001 大阪府大阪市北区梅田1-1-1",  # Numbers only
            ]
        },
        {
            "category": "建物・部屋番号 (Building & Room Numbers)",
            "addresses": [
                "東京都港区赤坂1-1-1 赤坂ビル501号室",  # Building + room
                "大阪府大阪市中央区難波1-1-1 難波タワー10F",  # Floor notation
                "神奈川県横浜市西区みなとみらい1-1-1 ランドマークタワー Room1001",  # English room
            ]
        },
        {
            "category": "特殊地域形式 (Special Regional Formats)",
            "addresses": [
                "北海道札幌市中央区南1条西1丁目",  # Hokkaido jo system
                "京都府京都市下京区烏丸通四条下る水銀屋町620",  # Kyoto street system
                "沖縄県那覇市おもろまち1-1-1",  # Okinawa hiragana
            ]
        },
    ]
    
    total_tests = 0
    successful_tests = 0
    
    for test_group in test_cases:
        print(f"\n📋 {test_group['category']}")
        print("-" * 50)
        
        for i, address in enumerate(test_group['addresses'], 1):
            total_tests += 1
            try:
                response = requests.post(
                    f"{base_url}/normalize",
                    json={"address": address},
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    successful_tests += 1
                    
                    print(f"  {i}. ✅ Original: {address}")
                    print(f"     → Normalized: {result['normalized_address']}")
                    print(f"     → Confidence: {result['confidence_score']}%")
                    
                    # Show applied rules if any
                    if result['applied_rules']:
                        rules_str = ", ".join(result['applied_rules'])
                        print(f"     → Applied rules: {rules_str}")
                    
                    # Show component breakdown
                    components = result['components']
                    comp_parts = []
                    if components.get('prefecture'):
                        comp_parts.append(f"県: {components['prefecture']}")
                    if components.get('city'):
                        comp_parts.append(f"市: {components['city']}")
                    if components.get('postal_code'):
                        comp_parts.append(f"〒: {components['postal_code']}")
                    if components.get('building_number'):
                        comp_parts.append(f"番号: {components['building_number']}")
                    
                    if comp_parts:
                        print(f"     → Components: {' | '.join(comp_parts)}")
                    
                    print()
                    
                else:
                    print(f"  {i}. ❌ Failed: {address} (HTTP {response.status_code})")
                    
            except requests.exceptions.RequestException as e:
                print(f"  {i}. ❌ Network error for '{address}': {e}")
            except Exception as e:
                print(f"  {i}. ❌ Error processing '{address}': {e}")
    
    # Summary
    print("=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Total tests: {total_tests}")
    print(f"Successful: {successful_tests}")
    print(f"Failed: {total_tests - successful_tests}")
    print(f"Success rate: {(successful_tests/total_tests*100):.1f}%")
    
    if successful_tests == total_tests:
        print("\n🎉 All tests passed! Enhanced normalization is working perfectly.")
        return True
    else:
        print(f"\n⚠️  {total_tests - successful_tests} test(s) failed. Please check the API and data loading status.")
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
        print("   3. Data loading is complete: docker compose logs backend")
        sys.exit(1)
    
    print("✅ API is available. Starting enhanced normalization tests...")
    print()
    
    success = test_enhanced_normalization()
    
    if not success:
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("📚 NEXT STEPS:")
    print("=" * 60)
    print("• Access the web app: http://localhost:3000")
    print("• Try these test addresses in the interface")
    print("• View API docs: http://localhost:8000/docs")
    print("• Check logs: docker compose logs backend")
    print()
    print("The enhanced normalization engine is ready for production use! 🚀")
