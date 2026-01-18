import requests
import json

try:
    r = requests.get('http://localhost:4101/api/qc/rules', timeout=30)
    print(f'Status: {r.status_code}')
    data = r.json()
    print(f'Code: {data.get("code")}')
    print(f'Total rules: {len(data.get("data", []))}')
    
    # Count completeness
    complete = 0
    partial = 0
    incomplete = 0
    
    for rule in data.get('data', []):
        has_source = rule.get('sourceTables') and rule['sourceTables'].strip()
        has_dict = rule.get('dictTypes') and rule['dictTypes'].strip()
        
        if has_source and has_dict:
            complete += 1
        elif has_dict:
            partial += 1
        else:
            incomplete += 1
    
    print(f'Complete: {complete}')
    print(f'Partial: {partial}')
    print(f'Incomplete: {incomplete}')
    
    # Show first rule
    if data.get('data'):
        rule = data['data'][0]
        print(f'\nFirst rule:')
        print(f'  Field: {rule.get("fieldCode")} - {rule.get("fieldName")}')
        print(f'  Source Tables: {rule.get("sourceTables", "-")}')
        print(f'  Dict Types: {rule.get("dictTypes", "-")}')
        print(f'  Status: {rule.get("status")}')
        
except Exception as e:
    print(f'Error: {e}')
