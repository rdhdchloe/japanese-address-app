#!/usr/bin/env python3
"""
Script to update normalized_parking_results.csv with 500 records
from the real address data, showing normalization results
"""

import csv
import requests
import json
import sys
from datetime import datetime

def normalize_parking_addresses():
    """Process 500 addresses and create updated normalized parking CSV"""
    base_url = "http://localhost:8000"
    
    print("🔄 Processing 500 Parking Addresses for Normalization")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Read input CSV data
    input_addresses = []
    with open('test_data_500.csv', 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for i, row in enumerate(reader):
            if i >= 500:  # Only process first 500 records
                break
            input_addresses.append(row)
    
    print(f"📋 Loaded {len(input_addresses)} parking addresses from CSV")
    
    # Prepare output data
    normalized_results = []
    stats = {
        'total': 0,
        'processed': 0,
        'errors': 0,
        'normalized_count': 0,
        'unchanged_count': 0,
        'rule_applications': {
            'chomei_banchi': 0,
            'suffix_removal': 0, 
            'comma_handling': 0,
            'other_rules': 0
        }
    }
    
    print("🔄 Processing addresses and generating normalization results...")
    print("-" * 80)
    
    for i, row in enumerate(input_addresses):
        stats['total'] += 1
        original_address = row['Parking Address']
        
        try:
            # Call normalization API
            response = requests.post(
                f"{base_url}/normalize",
                json={"address": original_address},
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                normalized_address = result['normalized_address']
                applied_rules = result.get('applied_rules', [])
                confidence_score = result.get('confidence_score', 0)
                components = result.get('components', {})
                
                stats['processed'] += 1
                
                # Track if address changed
                address_changed = (original_address != normalized_address)
                if address_changed:
                    stats['normalized_count'] += 1
                else:
                    stats['unchanged_count'] += 1
                
                # Analyze which rules were applied
                rule_summary = []
                if any('address_format' in rule for rule in applied_rules):
                    if '丁目' in original_address and '番地' in original_address:
                        stats['rule_applications']['chomei_banchi'] += 1
                        rule_summary.append('丁目番地→dash')
                    else:
                        stats['rule_applications']['other_rules'] += 1
                        rule_summary.append('address_format')
                
                if any('suffix_removal' in rule for rule in applied_rules):
                    stats['rule_applications']['suffix_removal'] += 1
                    rule_summary.append('suffix_removal')
                
                if any('comma_handling' in rule for rule in applied_rules):
                    stats['rule_applications']['comma_handling'] += 1
                    rule_summary.append('comma_handling')
                
                if applied_rules and not rule_summary:
                    stats['rule_applications']['other_rules'] += 1
                    rule_summary.append('other_normalization')
                
                # Create normalized result record
                normalized_result = {
                    'ID': i + 1,
                    'Original_URL': row.get('URL', ''),
                    'Prefecture': row.get('Address1', ''),
                    'City': row.get('Address2', ''),
                    'Parking_Name': row.get('Parking Name', ''),
                    'Original_Address': original_address,
                    'Normalized_Address': normalized_address,
                    'Address_Changed': 'Yes' if address_changed else 'No',
                    'Applied_Rules': ', '.join(applied_rules) if applied_rules else 'None',
                    'Rule_Summary': ', '.join(rule_summary) if rule_summary else 'No changes',
                    'Confidence_Score': confidence_score,
                    'Extracted_Prefecture': components.get('prefecture', ''),
                    'Extracted_City': components.get('city', ''),
                    'Extracted_Building_Number': components.get('building_number', ''),
                    'Fee': row.get('Fee', ''),
                    'Company': row.get('Company', ''),
                    'Company_Tel': row.get('Company Tel', ''),
                    'Latitude': row.get('Latitude', ''),
                    'Longitude': row.get('Longitude', ''),
                    'Processing_Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                normalized_results.append(normalized_result)
                
            else:
                stats['errors'] += 1
                print(f"  ❌ Error processing address {i+1}: HTTP {response.status_code}")
                
        except Exception as e:
            stats['errors'] += 1
            print(f"  ❌ Error processing address {i+1}: {str(e)[:100]}...")
        
        # Progress indicator
        if (i + 1) % 50 == 0:
            print(f"  Processed {i+1}/500 addresses...")
    
    # Write normalized results to CSV
    output_filename = 'normalized_parking_results_updated.csv'
    
    if normalized_results:
        fieldnames = [
            'ID', 'Original_URL', 'Prefecture', 'City', 'Parking_Name',
            'Original_Address', 'Normalized_Address', 'Address_Changed',
            'Applied_Rules', 'Rule_Summary', 'Confidence_Score',
            'Extracted_Prefecture', 'Extracted_City', 'Extracted_Building_Number',
            'Fee', 'Company', 'Company_Tel', 'Latitude', 'Longitude', 'Processing_Date'
        ]
        
        with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(normalized_results)
        
        print(f"\n✅ Successfully created {output_filename}")
        
        # Also backup the original file and replace it
        import shutil
        import os
        
        original_file = 'normalized_parking_results.csv'
        if os.path.exists(original_file):
            backup_file = f'normalized_parking_results_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            shutil.copy2(original_file, backup_file)
            print(f"📦 Backed up original file as {backup_file}")
        
        # Replace the original file
        shutil.copy2(output_filename, original_file)
        print(f"🔄 Updated {original_file} with new normalized results")
    
    # Display statistics
    print("\n" + "=" * 80)
    print("📊 NORMALIZATION RESULTS SUMMARY")
    print("=" * 80)
    print(f"Total addresses processed: {stats['processed']}")
    print(f"Addresses normalized (changed): {stats['normalized_count']}")
    print(f"Addresses unchanged: {stats['unchanged_count']}")
    print(f"Errors: {stats['errors']}")
    print(f"Success rate: {(stats['processed']/stats['total']*100):.1f}%")
    
    if stats['processed'] > 0:
        print(f"Normalization rate: {(stats['normalized_count']/stats['processed']*100):.1f}%")
    
    print("\n🎯 NEW NORMALIZATION RULES APPLIED:")
    print("-" * 50)
    for rule_name, count in stats['rule_applications'].items():
        if count > 0:
            rule_display_names = {
                'chomei_banchi': 'Rule 1: 丁目番地 → dash format',
                'suffix_removal': 'Rule 2: Suffix removal (他, など)',
                'comma_handling': 'Rule 3: Comma handling',
                'other_rules': 'Other normalization rules'
            }
            percentage = (count / stats['processed']) * 100
            print(f"  {rule_display_names.get(rule_name, rule_name)}: {count} ({percentage:.1f}%)")
    
    print("\n" + "=" * 80)
    print("🎉 NORMALIZED PARKING RESULTS CSV UPDATE COMPLETE!")
    print("=" * 80)
    print(f"📁 Output files:")
    print(f"  • {output_filename} (new results)")
    print(f"  • {original_file} (updated main file)")
    if os.path.exists(f'normalized_parking_results_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'):
        print(f"  • normalized_parking_results_backup_*.csv (backup)")
    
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
    
    print("✅ API is available. Starting CSV processing...")
    print()
    
    try:
        stats = normalize_parking_addresses()
        
        if stats['errors'] > stats['processed'] / 2:
            print(f"\n⚠️  High error rate ({stats['errors']} errors). Please check the API status.")
            sys.exit(1)
            
    except FileNotFoundError:
        print("❌ Input CSV file not found. Please ensure test_data_500.csv exists in the current directory.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)
    
    print("\n🚀 CSV processing completed successfully!")