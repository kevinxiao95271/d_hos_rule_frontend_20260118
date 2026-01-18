#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗病案质控系统 - 前端API测试脚本
测试前端调用的所有后端API接口
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:4101/api/qc"

def print_section(title):
    """打印分节标题"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_get_rules():
    """测试1: 获取所有规则"""
    print_section("测试1: 获取所有规则")
    try:
        response = requests.get(f"{BASE_URL}/rules")
        result = response.json()
        
        if result['code'] == 200:
            rules = result['data']
            print(f"✓ 成功获取规则列表")
            print(f"  规则数量: {len(rules)}")
            if rules:
                print(f"  示例规则:")
                rule = rules[0]
                print(f"    - 字段编码: {rule['fieldCode']}")
                print(f"    - 字段名称: {rule['fieldName']}")
                print(f"    - 规则类型: {rule['ruleType']}")
                print(f"    - 扣分: {rule['deductScore']}")
            return True
        else:
            print(f"✗ 失败: {result['message']}")
            return False
    except Exception as e:
        print(f"✗ 异常: {e}")
        return False

def test_search_rules():
    """测试2: 搜索规则"""
    print_section("测试2: 搜索规则")
    
    # 测试按字段编码搜索
    print("\n2.1 按字段编码搜索 (A18x01)")
    try:
        response = requests.get(f"{BASE_URL}/rules/search", params={"fieldCode": "A18x01"})
        result = response.json()
        
        if result['code'] == 200:
            rules = result['data']
            print(f"✓ 搜索成功，找到 {len(rules)} 条规则")
        else:
            print(f"✗ 失败: {result['message']}")
    except Exception as e:
        print(f"✗ 异常: {e}")
    
    # 测试按关键词搜索
    print("\n2.2 按关键词搜索 (新生儿)")
    try:
        response = requests.get(f"{BASE_URL}/rules/search", params={"keyword": "新生儿"})
        result = response.json()
        
        if result['code'] == 200:
            rules = result['data']
            print(f"✓ 搜索成功，找到 {len(rules)} 条规则")
            return True
        else:
            print(f"✗ 失败: {result['message']}")
            return False
    except Exception as e:
        print(f"✗ 异常: {e}")
        return False

def test_single_check():
    """测试3: 单个病案质控"""
    print_section("测试3: 单个病案质控")
    
    test_cases = [
        {"a48": "19079841", "a49": "1"},
        {"a48": "20004836", "a49": "1"}
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n3.{i} 测试病案: A48={case['a48']}, A49={case['a49']}")
        try:
            response = requests.post(f"{BASE_URL}/check/single", params=case)
            result = response.json()
            
            if result['code'] == 200:
                data = result['data']
                print(f"✓ 质控完成")
                print(f"  病案标识: {data['mrKey']}")
                print(f"  最终得分: {data['finalScore']}")
                print(f"  缺陷数量: {data['defectCount']}")
                print(f"  总扣分: {data['totalDeduct']}")
                
                if data.get('defectsByField'):
                    print(f"  缺陷字段数: {len(data['defectsByField'])}")
                    for field, defects in list(data['defectsByField'].items())[:2]:
                        print(f"    - {field}: {len(defects)}个缺陷")
            else:
                print(f"✗ 失败: {result['message']}")
        except Exception as e:
            print(f"✗ 异常: {e}")
    
    return True

def test_batch_check():
    """测试4: 批量质控"""
    print_section("测试4: 批量质控")
    
    test_cases = [
        {"periodType": "year", "year": 2020, "desc": "2020年"},
        {"periodType": "quarter", "year": 2020, "quarter": 1, "desc": "2020年第1季度"},
        {"periodType": "month", "year": 2020, "month": 1, "desc": "2020年1月"}
    ]
    
    for i, case in enumerate(test_cases, 1):
        desc = case.pop('desc')
        print(f"\n4.{i} 批量质控: {desc}")
        try:
            response = requests.post(f"{BASE_URL}/check/batch", json=case)
            result = response.json()
            
            if result['code'] == 200:
                data = result['data']
                print(f"✓ 批量质控完成")
                print(f"  病案数量: {data['caseCount']}")
                print(f"  总缺陷数: {data['totalDefectCount']}")
                print(f"  平均缺陷: {data['avgDefect']:.2f}")
                print(f"  平均得分: {data['avgScore']:.2f}")
                print(f"  状态: {data['status']}")
            else:
                print(f"✗ 失败: {result['message']}")
        except Exception as e:
            print(f"✗ 异常: {e}")
    
    return True

def test_get_case_result():
    """测试5: 获取单个病案结果"""
    print_section("测试5: 获取单个病案结果")
    
    case = {"a48": "19079841", "a49": "1"}
    print(f"查询病案: A48={case['a48']}, A49={case['a49']}")
    
    try:
        response = requests.get(f"{BASE_URL}/result/case", params=case)
        result = response.json()
        
        if result['code'] == 200:
            data = result['data']
            print(f"✓ 获取结果成功")
            print(f"  病案标识: {data['mrKey']}")
            print(f"  最终得分: {data['finalScore']}")
            print(f"  缺陷数量: {data['defectCount']}")
            return True
        else:
            print(f"✗ 失败: {result['message']}")
            return False
    except Exception as e:
        print(f"✗ 异常: {e}")
        return False

def test_batch_summary():
    """测试6: 获取批量汇总"""
    print_section("测试6: 获取批量汇总")
    
    test_cases = [
        {"periodType": "year", "year": 2020, "desc": "2020年"},
        {"periodType": "year", "year": 2023, "desc": "2023年"}
    ]
    
    for i, case in enumerate(test_cases, 1):
        desc = case.pop('desc')
        print(f"\n6.{i} 获取汇总: {desc}")
        try:
            response = requests.post(f"{BASE_URL}/result/batch/summary", json=case)
            result = response.json()
            
            if result['code'] == 200:
                data = result['data']
                print(f"✓ 获取汇总成功")
                print(f"  病案数量: {data['caseCount']}")
                print(f"  总缺陷数: {data['totalDefectCount']}")
                print(f"  平均缺陷: {data['avgDefect']:.2f}")
                print(f"  平均得分: {data['avgScore']:.2f}")
            else:
                print(f"✗ 失败: {result['message']}")
        except Exception as e:
            print(f"✗ 异常: {e}")
    
    return True

def test_batch_cases():
    """测试7: 获取批量明细"""
    print_section("测试7: 获取批量明细")
    
    case = {"periodType": "month", "year": 2020, "month": 1}
    print(f"查询明细: 2020年1月")
    
    try:
        response = requests.post(f"{BASE_URL}/result/batch/cases", json=case)
        result = response.json()
        
        if result['code'] == 200:
            cases = result['data']
            print(f"✓ 获取明细成功")
            print(f"  病案数量: {len(cases)}")
            
            if cases:
                print(f"\n  前3个病案:")
                for i, case_data in enumerate(cases[:3], 1):
                    print(f"    {i}. {case_data['mrKey']} - 得分:{case_data['finalScore']} - 缺陷:{case_data['defectCount']}")
            return True
        else:
            print(f"✗ 失败: {result['message']}")
            return False
    except Exception as e:
        print(f"✗ 异常: {e}")
        return False

def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("  医疗病案质控系统 - 前端API测试")
    print("  测试时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*60)
    
    # 检查后端服务
    print("\n检查后端服务...")
    try:
        response = requests.get(f"{BASE_URL}/rules", timeout=3)
        print("✓ 后端服务正常运行")
    except Exception as e:
        print(f"✗ 后端服务未启动或无法连接: {e}")
        print("\n请先启动后端服务（端口4101）")
        return
    
    # 执行测试
    results = []
    
    results.append(("获取所有规则", test_get_rules()))
    results.append(("搜索规则", test_search_rules()))
    results.append(("单个病案质控", test_single_check()))
    results.append(("批量质控", test_batch_check()))
    results.append(("获取单个病案结果", test_get_case_result()))
    results.append(("获取批量汇总", test_batch_summary()))
    results.append(("获取批量明细", test_batch_cases()))
    
    # 测试总结
    print_section("测试总结")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\n测试结果: {passed}/{total} 通过")
    print("\n详细结果:")
    for i, (name, result) in enumerate(results, 1):
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {i}. {name}: {status}")
    
    if passed == total:
        print("\n🎉 所有测试通过！前端API调用正常！")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败，请检查后端服务")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    main()
