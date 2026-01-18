import requests

r = requests.get('http://localhost:4101/api/qc/rules', timeout=30)
data = r.json()

print(f'Total rules: {len(data.get("data", []))}')

# Check first 10 rules
print('\nFirst 10 rules:')
for i, rule in enumerate(data['data'][:10], 1):
    has_source = rule.get('sourceTables') and rule['sourceTables'].strip()
    has_dict = rule.get('dictTypes') and rule['dictTypes'].strip()
    
    if has_source and has_dict:
        status_icon = '✓'
    elif has_dict:
        status_icon = '◐'
    else:
        status_icon = '✗'
    
    print(f'{i}. {status_icon} {rule.get("fieldCode")} - {rule.get("fieldName")[:20]}...')
    print(f'   Source: {rule.get("sourceTables", "None")}')
    print(f'   Dict: {rule.get("dictTypes", "None")}')
    print(f'   Status: {rule.get("status")}')
    print()

# Find rules with dictTypes
print('\nRules with dictTypes (first 5):')
count = 0
for rule in data['data']:
    if rule.get('dictTypes') and rule['dictTypes'].strip():
        count += 1
        if count <= 5:
            print(f'{count}. {rule.get("fieldCode")} - {rule.get("fieldName")[:30]}')
            print(f'   Source: {rule.get("sourceTables", "None")}')
            print(f'   Dict: {rule.get("dictTypes")}')
            print()

print(f'Total rules with dictTypes: {count}')
