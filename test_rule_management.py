#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试规则管理功能
验证前端展示的完整性指标、源数据表、值域数据集等功能
"""

import requests
import json

BASE_URL = "http://localhost:4101"

def test_get_all_rules():
    """测试获取所有规则"""
    print("\n" + "="*60)
    print("测试1: 获取所有规则")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/rules"
    response = requests.get(url)
    
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"返回代码: {data.get('code')}")
    print(f"规则总数: {len(data.get('data', []))}")
    
    if data.get('data'):
        # 统计完整性
        complete = 0
        partial = 0
        incomplete = 0
        
        for rule in data['data']:
            has_source = rule.get('sourceTables') and rule['sourceTables'].strip()
            has_dict = rule.get('dictTypes') and rule['dictTypes'].strip()
            
            if has_source and has_dict:
                complete += 1
            elif has_dict:
                partial += 1
            else:
                incomplete += 1
        
        print(f"\n完整性统计:")
        print(f"  ✓ 完整 (有源表+值域): {complete}")
        print(f"  ◐ 部分 (仅有值域): {partial}")
        print(f"  ✗ 不完整 (都没有): {incomplete}")
        
        # 显示前3条规则示例
        print(f"\n前3条规则示例:")
        for i, rule in enumerate(data['data'][:3], 1):
            print(f"\n规则 {i}:")
            print(f"  字段编码: {rule.get('fieldCode')}")
            print(f"  字段名称: {rule.get('fieldName')}")
            print(f"  源数据表: {rule.get('sourceTables', '-')}")
            print(f"  值域数据集: {rule.get('dictTypes', '-')}")
            print(f"  状态: {rule.get('status')}")
            
            # 判断完整性
            has_source = rule.get('sourceTables') and rule['sourceTables'].strip()
            has_dict = rule.get('dictTypes') and rule['dictTypes'].strip()
            if has_source and has_dict:
                print(f"  完整性: ✓ 完整")
            elif has_dict:
                print(f"  完整性: ◐ 部分")
            else:
                print(f"  完整性: ✗ 不完整")
    
    return data

def test_get_active_rules():
    """测试获取已完善规则"""
    print("\n" + "="*60)
    print("测试2: 获取已完善规则")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/rules/status/active"
    response = requests.get(url)
    
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"返回代码: {data.get('code')}")
    print(f"已完善规则数: {len(data.get('data', []))}")
    
    if data.get('data'):
        # 统计完整性
        complete = sum(1 for r in data['data'] 
                      if r.get('sourceTables') and r.get('sourceTables').strip() 
                      and r.get('dictTypes') and r.get('dictTypes').strip())
        print(f"其中完整的规则数: {complete}")
        print(f"完整率: {complete/len(data['data'])*100:.1f}%")
    
    return data

def test_get_draft_rules():
    """测试获取未完善规则"""
    print("\n" + "="*60)
    print("测试3: 获取未完善规则")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/rules/status/draft"
    response = requests.get(url)
    
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"返回代码: {data.get('code')}")
    print(f"未完善规则数: {len(data.get('data', []))}")
    
    if data.get('data'):
        # 统计完整性
        complete = sum(1 for r in data['data'] 
                      if r.get('sourceTables') and r.get('sourceTables').strip() 
                      and r.get('dictTypes') and r.get('dictTypes').strip())
        print(f"其中完整的规则数: {complete}")
        print(f"完整率: {complete/len(data['data'])*100:.1f}%")
    
    return data

def test_get_dict_by_type():
    """测试获取值域数据"""
    print("\n" + "="*60)
    print("测试4: 获取值域数据 (RC013 - 麻醉方式)")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/dict/type/RC013"
    response = requests.get(url)
    
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"返回代码: {data.get('code')}")
    print(f"值域数据条数: {len(data.get('data', []))}")
    
    if data.get('data'):
        print(f"\n前5条值域数据:")
        for i, item in enumerate(data['data'][:5], 1):
            print(f"  {i}. {item.get('dictCode')} - {item.get('dictName')}")
    
    return data

def test_search_field():
    """测试字段搜索"""
    print("\n" + "="*60)
    print("测试5: 字段搜索 (C43x03C)")
    print("="*60)
    
    url = f"{BASE_URL}/api/qc/field/search"
    payload = {"fieldName": "C43x03C"}
    response = requests.post(url, json=payload)
    
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"返回代码: {data.get('code')}")
    
    if data.get('data'):
        result = data['data']
        print(f"字段名称: {result.get('fieldName')}")
        print(f"找到表数量: {len(result.get('foundInTables', []))}")
        
        if result.get('foundInTables'):
            print(f"\n找到的表:")
            for table in result['foundInTables']:
                print(f"  - {table.get('tableName')}.{table.get('columnName')} ({table.get('dataType')})")
    
    return data

def test_dict_type_distribution():
    """测试值域类型分布"""
    print("\n" + "="*60)
    print("测试6: 值域类型分布统计")
    print("="*60)
    
    # 获取所有规则
    url = f"{BASE_URL}/api/qc/rules"
    response = requests.get(url)
    data = response.json()
    
    if data.get('data'):
        # 统计值域类型
        dict_types = {}
        for rule in data['data']:
            if rule.get('dictTypes'):
                types = [t.strip() for t in rule['dictTypes'].split(',')]
                for t in types:
                    dict_types[t] = dict_types.get(t, 0) + 1
        
        print(f"值域类型分布:")
        for dict_type, count in sorted(dict_types.items(), key=lambda x: x[1], reverse=True):
            print(f"  {dict_type}: {count}条")
    
    return dict_types

def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("规则管理功能测试")
    print("="*60)
    print(f"后端地址: {BASE_URL}")
    
    try:
        # 测试后端连接
        response = requests.get(f"{BASE_URL}/api/qc/rules", timeout=5)
        print("✓ 后端连接成功")
    except Exception as e:
        print(f"✗ 后端连接失败: {e}")
        print("请确保后端服务运行在 http://localhost:4101")
        return
    
    # 运行测试
    test_get_all_rules()
    test_get_active_rules()
    test_get_draft_rules()
    test_get_dict_by_type()
    test_search_field()
    test_dict_type_distribution()
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)
    print("\n前端验证要点:")
    print("1. 打开浏览器访问: http://localhost:4103")
    print("2. 进入规则管理页面")
    print("3. 验证完整性指标显示 (✓ ◐ ✗)")
    print("4. 验证源数据表显示为蓝色标签")
    print("5. 验证值域数据集显示为绿色标签，带眼睛图标")
    print("6. 点击值域标签，查看值域数据弹窗")
    print("7. 使用完整性筛选器，测试筛选功能")
    print("8. 查看统计数据是否正确")

if __name__ == "__main__":
    main()
