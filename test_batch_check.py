#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试批量质控功能
验证超时问题是否解决
"""

import requests
import json
import time

BASE_URL = "http://localhost:4101"

def test_batch_check_year():
    """测试按年批量质控"""
    print("\n" + "="*60)
    print("测试1: 按年批量质控 (2020年)")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/check/batch"
    payload = {
        "periodType": "year",
        "year": 2020
    }
    
    print(f"请求URL: {url}")
    print(f"请求参数: {json.dumps(payload, ensure_ascii=False)}")
    print("开始请求，请等待...")
    
    start_time = time.time()
    
    try:
        response = requests.post(url, json=payload, timeout=300)
        elapsed = time.time() - start_time
        
        print(f"\n耗时: {elapsed:.2f}秒")
        print(f"状态码: {response.status_code}")
        
        data = response.json()
        print(f"返回代码: {data.get('code')}")
        print(f"返回消息: {data.get('message')}")
        
        if data.get('data'):
            result = data['data']
            print(f"\n批量质控结果:")
            print(f"  时间范围: {result.get('year')}年")
            print(f"  病案数量: {result.get('caseCount')}")
            print(f"  总缺陷数: {result.get('totalDefectCount')}")
            print(f"  平均缺陷: {result.get('avgDefect'):.2f}")
            print(f"  平均得分: {result.get('avgScore'):.2f}")
            print(f"  状态: {result.get('status')}")
            
            return result
        else:
            print("未返回数据")
            return None
            
    except requests.exceptions.Timeout:
        elapsed = time.time() - start_time
        print(f"\n请求超时！耗时: {elapsed:.2f}秒")
        print("建议: 增加超时时间或缩小时间范围")
        return None
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n请求失败！耗时: {elapsed:.2f}秒")
        print(f"错误: {e}")
        return None

def test_batch_check_month():
    """测试按月批量质控"""
    print("\n" + "="*60)
    print("测试2: 按月批量质控 (2020年1月)")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/check/batch"
    payload = {
        "periodType": "month",
        "year": 2020,
        "month": 1
    }
    
    print(f"请求URL: {url}")
    print(f"请求参数: {json.dumps(payload, ensure_ascii=False)}")
    print("开始请求，请等待...")
    
    start_time = time.time()
    
    try:
        response = requests.post(url, json=payload, timeout=300)
        elapsed = time.time() - start_time
        
        print(f"\n耗时: {elapsed:.2f}秒")
        print(f"状态码: {response.status_code}")
        
        data = response.json()
        print(f"返回代码: {data.get('code')}")
        
        if data.get('data'):
            result = data['data']
            print(f"\n批量质控结果:")
            print(f"  时间范围: {result.get('year')}年{result.get('month')}月")
            print(f"  病案数量: {result.get('caseCount')}")
            print(f"  总缺陷数: {result.get('totalDefectCount')}")
            print(f"  平均缺陷: {result.get('avgDefect'):.2f}")
            print(f"  平均得分: {result.get('avgScore'):.2f}")
            
            return result
        else:
            print("未返回数据")
            return None
            
    except requests.exceptions.Timeout:
        elapsed = time.time() - start_time
        print(f"\n请求超时！耗时: {elapsed:.2f}秒")
        return None
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n请求失败！耗时: {elapsed:.2f}秒")
        print(f"错误: {e}")
        return None

def test_get_batch_cases():
    """测试获取批量明细"""
    print("\n" + "="*60)
    print("测试3: 获取批量明细 (2020年1月)")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/result/batch/cases"
    payload = {
        "periodType": "month",
        "year": 2020,
        "month": 1
    }
    
    print(f"请求URL: {url}")
    print(f"请求参数: {json.dumps(payload, ensure_ascii=False)}")
    print("开始请求，请等待...")
    
    start_time = time.time()
    
    try:
        response = requests.post(url, json=payload, timeout=120)
        elapsed = time.time() - start_time
        
        print(f"\n耗时: {elapsed:.2f}秒")
        print(f"状态码: {response.status_code}")
        
        data = response.json()
        print(f"返回代码: {data.get('code')}")
        
        if data.get('data'):
            cases = data['data']
            print(f"\n病案明细:")
            print(f"  病案数量: {len(cases)}")
            
            if len(cases) > 0:
                print(f"\n前3份病案:")
                for i, case in enumerate(cases[:3], 1):
                    print(f"  {i}. {case.get('mrKey')} - 得分: {case.get('finalScore')}, 缺陷: {case.get('defectCount')}")
            
            return cases
        else:
            print("未返回数据")
            return None
            
    except requests.exceptions.Timeout:
        elapsed = time.time() - start_time
        print(f"\n请求超时！耗时: {elapsed:.2f}秒")
        return None
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n请求失败！耗时: {elapsed:.2f}秒")
        print(f"错误: {e}")
        return None

def test_batch_check_2023():
    """测试2023年批量质控"""
    print("\n" + "="*60)
    print("测试4: 按年批量质控 (2023年)")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/check/batch"
    payload = {
        "periodType": "year",
        "year": 2023
    }
    
    print(f"请求URL: {url}")
    print(f"请求参数: {json.dumps(payload, ensure_ascii=False)}")
    print("开始请求，请等待...")
    
    start_time = time.time()
    
    try:
        response = requests.post(url, json=payload, timeout=300)
        elapsed = time.time() - start_time
        
        print(f"\n耗时: {elapsed:.2f}秒")
        print(f"状态码: {response.status_code}")
        
        data = response.json()
        print(f"返回代码: {data.get('code')}")
        
        if data.get('data'):
            result = data['data']
            print(f"\n批量质控结果:")
            print(f"  时间范围: {result.get('year')}年")
            print(f"  病案数量: {result.get('caseCount')}")
            print(f"  总缺陷数: {result.get('totalDefectCount')}")
            print(f"  平均缺陷: {result.get('avgDefect'):.2f}")
            print(f"  平均得分: {result.get('avgScore'):.2f}")
            
            return result
        else:
            print("未返回数据")
            return None
            
    except requests.exceptions.Timeout:
        elapsed = time.time() - start_time
        print(f"\n请求超时！耗时: {elapsed:.2f}秒")
        return None
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"\n请求失败！耗时: {elapsed:.2f}秒")
        print(f"错误: {e}")
        return None

def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("批量质控功能测试")
    print("="*60)
    print(f"后端地址: {BASE_URL}")
    print("超时设置: 300秒（5分钟）")
    
    try:
        # 测试后端连接
        response = requests.get(f"{BASE_URL}/api/qc/rules", timeout=5)
        print("✓ 后端连接成功")
    except Exception as e:
        print(f"✗ 后端连接失败: {e}")
        print("请确保后端服务运行在 http://localhost:4101")
        return
    
    # 运行测试
    results = []
    
    # 测试1: 2020年（较小数据量）
    result1 = test_batch_check_month()
    if result1:
        results.append(("2020年1月", result1))
    
    # 测试2: 获取明细
    test_get_batch_cases()
    
    # 测试3: 2020年全年
    result2 = test_batch_check_year()
    if result2:
        results.append(("2020年", result2))
    
    # 测试4: 2023年
    result3 = test_batch_check_2023()
    if result3:
        results.append(("2023年", result3))
    
    # 汇总结果
    print("\n" + "="*60)
    print("测试汇总")
    print("="*60)
    
    if results:
        print(f"\n成功完成 {len(results)} 个测试:")
        for period, result in results:
            print(f"\n{period}:")
            print(f"  病案数: {result.get('caseCount')}")
            print(f"  缺陷数: {result.get('totalDefectCount')}")
            print(f"  平均得分: {result.get('avgScore'):.2f}")
    else:
        print("\n所有测试都失败了")
    
    print("\n" + "="*60)
    print("前端验证要点:")
    print("="*60)
    print("1. 打开浏览器访问: http://localhost:4103")
    print("2. 进入批量质控页面")
    print("3. 选择2020年1月，点击'开始批量质控'")
    print("4. 观察进度条和等待提示")
    print("5. 质控完成后，点击'查看结果'")
    print("6. 验证病案明细列表显示正确")
    print("7. 点击任意病案的'详情'按钮")
    print("8. 验证缺陷详情显示正确")
    print("\n注意事项:")
    print("- 批量质控可能需要1-5分钟，请耐心等待")
    print("- 如果超时，请尝试缩小时间范围（如按月而不是按年）")
    print("- 前端已增加超时时间到5分钟")

if __name__ == "__main__":
    main()
