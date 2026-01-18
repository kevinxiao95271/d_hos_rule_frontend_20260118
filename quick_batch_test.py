import requests
import time

url = "http://localhost:4101/api/qc/check/batch"
payload = {"periodType": "month", "year": 2020, "month": 1}

print("开始批量质控测试 (2020年1月)...")
print("请等待...")

start = time.time()

try:
    r = requests.post(url, json=payload, timeout=300)
    elapsed = time.time() - start
    
    print(f"\n耗时: {elapsed:.2f}秒")
    print(f"状态: {r.status_code}")
    
    data = r.json()
    print(f"代码: {data.get('code')}")
    
    if data.get('data'):
        result = data['data']
        print(f"\n结果:")
        print(f"  病案数: {result.get('caseCount')}")
        print(f"  缺陷数: {result.get('totalDefectCount')}")
        print(f"  平均得分: {result.get('avgScore'):.2f}")
        print("\n✓ 批量质控成功！")
    else:
        print("\n✗ 未返回数据")
        
except requests.exceptions.Timeout:
    elapsed = time.time() - start
    print(f"\n✗ 超时！耗时: {elapsed:.2f}秒")
    print("建议: 后端处理时间过长，可能需要优化")
    
except Exception as e:
    elapsed = time.time() - start
    print(f"\n✗ 失败！耗时: {elapsed:.2f}秒")
    print(f"错误: {e}")
