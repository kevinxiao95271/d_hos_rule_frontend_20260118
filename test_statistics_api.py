import requests
import json

BASE_URL = "http://localhost:4101"

# 测试获取批量汇总
url = f"{BASE_URL}/api/qc/result/batch/summary"
payload = {
    "periodType": "month",
    "year": 2020,
    "month": 1
}

print("测试批量汇总API...")
print(f"URL: {url}")
print(f"Payload: {json.dumps(payload, ensure_ascii=False)}\n")

try:
    response = requests.post(url, json=payload, timeout=30)
    print(f"状态码: {response.status_code}")
    
    data = response.json()
    print(f"\n完整响应:")
    print(json.dumps(data, indent=2, ensure_ascii=False))
    
    if data.get('data'):
        result = data['data']
        print(f"\n关键字段:")
        for key in result.keys():
            print(f"  - {key}: {type(result[key]).__name__}")
        
        # 检查是否有按字段分组的缺陷统计
        if 'defectsByField' in result:
            print(f"\n✓ 找到 defectsByField 字段")
            print(f"字段数量: {len(result['defectsByField'])}")
        else:
            print(f"\n✗ 未找到 defectsByField 字段")
            
        if 'defectsByRule' in result:
            print(f"\n✓ 找到 defectsByRule 字段")
        else:
            print(f"\n✗ 未找到 defectsByRule 字段")
            
except Exception as e:
    print(f"错误: {e}")
