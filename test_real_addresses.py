#!/usr/bin/env python3
"""
Test script for real Japanese addresses from CSV data
Tests the three new normalization rules against 500 real addresses
"""

import csv
import requests
import json
import sys
import re
from datetime import datetime

def test_real_addresses():
    """Test normalization rules against 500 real addresses from CSV"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing New Normalization Rules on 500 Real Addresses")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Read CSV data
    addresses = []
    with open('test_data_500.csv', 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for i, row in enumerate(reader):
            if i >= 500:  # Only process first 500 records
                break
            addresses.append({
                'id': i + 1,
                'original': row['Parking Address'],
                'parking_name': row.get('Parking Name', ''),
                'company': row.get('Company', '')
            })
    
    print(f"📋 Loaded {len(addresses)} addresses from CSV")
    
    # Track statistics
    stats = {
        'total': 0,
        'processed': 0,
        'errors': 0,
        'rule_matches': {
            'chomei_banchi': 0,      # Rule 1: 〇〇丁目✕✕番地
            'suffix_removal': 0,     # Rule 2: suffix removal (他, など)
            'comma_handling': 0,     # Rule 3: comma handling
            'other_changes': 0       # Other normalization changes
        }
    }
    
    # Examples of each rule application
    examples = {
        'chomei_banchi': [],
        'suffix_removal': [],
        'comma_handling': [],
        'other_changes': []
    }
    
    print("\n🔄 Processing addresses...")
    print("-" * 80)
    
    for addr_data in addresses:
        stats['total'] += 1
        original_addr = addr_data['original']
        
        try:
            response = requests.post(
                f"{base_url}/normalize",
                json={"address": original_addr},
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                normalized_addr = result['normalized_address']
                applied_rules = result.get('applied_rules', [])
                stats['processed'] += 1
                
                # Check if address changed
                if original_addr != normalized_addr:
                    # Analyze which of our new rules were applied
                    rule_applied = False
                    
                    # Rule 1: Check for 丁目番地 pattern normalization
                    if re.search(r'\d+-\d+', normalized_addr) and ('丁目' in original_addr and '番地' in original_addr):
                        if any('address_format' in rule for rule in applied_rules):
                            stats['rule_matches']['chomei_banchi'] += 1
                            if len(examples['chomei_banchi']) < 5:
                                examples['chomei_banchi'].append({
                                    'id': addr_data['id'],
                                    'original': original_addr,
                                    'normalized': normalized_addr,
                                    'rules': applied_rules
                                })
                            rule_applied = True
                    
                    # Rule 2: Check for suffix removal (他, など, etc.)
                    if any(suffix in original_addr for suffix in ['他', 'など', 'その他', '付近', '一帯']):
                        if any('suffix_removal' in rule for rule in applied_rules):
                            stats['rule_matches']['suffix_removal'] += 1
                            if len(examples['suffix_removal']) < 5:
                                examples['suffix_removal'].append({
                                    'id': addr_data['id'],
                                    'original': original_addr,
                                    'normalized': normalized_addr,
                                    'rules': applied_rules
                                })
                            rule_applied = True
                    
                    # Rule 3: Check for comma handling
                    if ',' in original_addr or '，' in original_addr:
                        if any('comma_handling' in rule for rule in applied_rules):
                            stats['rule_matches']['comma_handling'] += 1
                            if len(examples['comma_handling']) < 5:
                                examples['comma_handling'].append({
                                    'id': addr_data['id'],
                                    'original': original_addr,
                                    'normalized': normalized_addr,
                                    'rules': applied_rules
                                })
                            rule_applied = True
                    
                    # Other normalization changes
                    if not rule_applied and applied_rules:
                        stats['rule_matches']['other_changes'] += 1
                        if len(examples['other_changes']) < 5:
                            examples['other_changes'].append({
                                'id': addr_data['id'],
                                'original': original_addr,
                                'normalized': normalized_addr,
                                'rules': applied_rules
                            })
                
                # Progress indicator
                if stats['total'] % 50 == 0:
                    print(f"  Processed {stats['total']}/500 addresses...")
                    
            else:
                stats['errors'] += 1
                
        except Exception as e:
            stats['errors'] += 1
            if stats['errors'] <= 5:  # Only show first 5 errors
                print(f"  ❌ Error processing address {addr_data['id']}: {str(e)[:100]}...")
    
    print("\n" + "=" * 80)
    print("📊 PROCESSING RESULTS")
    print("=" * 80)
    print(f"Total addresses: {stats['total']}")
    print(f"Successfully processed: {stats['processed']}")
    print(f"Errors: {stats['errors']}")
    print(f"Success rate: {(stats['processed']/stats['total']*100):.1f}%")
    
    print("\n🎯 NEW NORMALIZATION RULES ANALYSIS")
    print("=" * 80)
    
    for rule_name, count in stats['rule_matches'].items():
        if count > 0:
            percentage = (count / stats['processed']) * 100 if stats['processed'] > 0 else 0
            rule_display_names = {
                'chomei_banchi': 'Rule 1: 〇〇丁目✕✕番地 → ◯◯-✕✕',
                'suffix_removal': 'Rule 2: Address suffix removal',
                'comma_handling': 'Rule 3: Comma-separated handling',
                'other_changes': 'Other normalization rules'
            }
            print(f"{rule_display_names.get(rule_name, rule_name)}: {count} matches ({percentage:.1f}%)")
    
    # Show examples of each rule application
    print("\n📝 EXAMPLES OF RULE APPLICATIONS")
    print("=" * 80)
    
    for rule_name, rule_examples in examples.items():
        if rule_examples:
            rule_display_names = {
                'chomei_banchi': '🔥 Rule 1: 丁目番地 Format Normalization',
                'suffix_removal': '🔥 Rule 2: Suffix Removal',
                'comma_handling': '🔥 Rule 3: Comma Handling',
                'other_changes': '✨ Other Normalizations'
            }
            print(f"\n{rule_display_names.get(rule_name, rule_name)}:")
            print("-" * 50)
            
            for i, example in enumerate(rule_examples[:3], 1):  # Show top 3 examples
                print(f"  {i}. ID #{example['id']}")
                print(f"     Original:   {example['original']}")
                print(f"     Normalized: {example['normalized']}")
                print(f"     Rules applied: {', '.join(example['rules'])}")
                print()
    
    print("=" * 80)
    print("🎉 REAL ADDRESS TESTING COMPLETE!")
    print("=" * 80)
    
    # Summary insights
    total_rule_matches = sum(stats['rule_matches'].values())
    if total_rule_matches > 0:
        print(f"✅ Found {total_rule_matches} total rule applications across {stats['processed']} addresses")
        print("✅ New normalization rules are working on real-world data!")
    else:
        print("ℹ️  No specific matches for new rules found in this sample")
    
    return stats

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
    
    print("✅ API is available. Starting real address testing...")
    print()
    
    try:
        stats = test_real_addresses()
        
        if stats['errors'] > stats['processed'] / 2:
            print(f"\n⚠️  High error rate ({stats['errors']} errors). Please check the API status.")
            sys.exit(1)
            
    except FileNotFoundError:
        print("❌ CSV file not found. Please ensure test_data_500.csv exists in the current directory.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)
    
    print("\n🚀 Real address testing completed successfully!")