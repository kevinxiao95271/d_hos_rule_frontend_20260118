#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试异步批量质控功能
"""

import requests
import time
import json

BASE_URL = "http://localhost:4101"

def test_async_batch_check():
    """测试异步批量质控"""
    print("\n" + "="*60)
    print("测试异步批量质控 (2020年1月)")
    print("="*60)
    
    # 1. 启动批量质控任务
    print("\n步骤1: 启动批量质控任务...")
    url = f"{BASE_URL}/api/qc/check/batch"
    payload = {
        "periodType": "month",
        "year": 2020,
        "month": 1
    }
    
    start_time = time.time()
    response = requests.post(url, json=payload, timeout=30)
    elapsed = time.time() - start_time
    
    print(f"启动耗时: {elapsed:.2f}秒")
    print(f"状态码: {response.status_code}")
    
    data = response.json()
    print(f"返回代码: {data.get('code')}")
    
    if data.get('code') != 200:
        print(f"启动失败: {data.get('message')}")
        return
    
    result = data['data']
    batch_key = result.get('batchKey')
    
    print(f"\n任务已启动:")
    print(f"  批次键: {batch_key}")
    print(f"  状态: {result.get('status')}")
    print(f"  进度: {result.get('progress')}%")
    print(f"  病案数: {result.get('caseCount')}")
    
    # 2. 轮询查询进度
    print(f"\n步骤2: 轮询查询进度...")
    print("每2秒查询一次，直到完成...\n")
    
    poll_count = 0
    max_polls = 300  # 最多轮询5分钟
    
    while poll_count < max_polls:
        poll_count += 1
        time.sleep(2)
        
        # 查询状态
        status_url = f"{BASE_URL}/api/qc/batch/status/{batch_key}"
        status_response = requests.get(status_url, timeout=10)
        status_data = status_response.json()
        
        if status_data.get('code') != 200:
            print(f"查询失败: {status_data.get('message')}")
            break
        
        status = status_data['data']
        
        # 显示进度
        print(f"[{poll_count:3d}] 进度: {status.get('progress'):3d}% | "
              f"已完成: {status.get('caseCount'):4d} | "
              f"缺陷: {status.get('totalDefectCount'):4d} | "
              f"耗时: {status.get('elapsedSeconds'):3d}秒 | "
              f"状态: {status.get('status')}")
        
        # 检查是否完成
        if status.get('status') == 'completed':
            print(f"\n✓ 批量质控完成！")
            print(f"\n最终结果:")
            print(f"  时间范围: {status.get('year')}年{status.get('month')}月")
            print(f"  病案总数: {status.get('caseCount')}")
            print(f"  总缺陷数: {status.get('totalDefectCount')}")
            print(f"  平均缺陷: {status.get('avgDefect'):.2f}")
            print(f"  平均得分: {status.get('avgScore'):.2f}")
            print(f"  总耗时: {status.get('elapsedSeconds')}秒")
            print(f"  开始时间: {status.get('startTime')}")
            print(f"  结束时间: {status.get('endTime')}")
            return status
        
        elif status.get('status') == 'failed':
            print(f"\n✗ 批量质控失败！")
            return None
    
    print(f"\n✗ 超时：轮询超过{max_polls}次")
    return None

def test_multiple_periods():
    """测试多个时间段"""
    print("\n" + "="*60)
    print("测试多个时间段")
    print("="*60)
    
    test_cases = [
        {"periodType": "month", "year": 2020, "month": 1, "name": "2020年1月"},
        {"periodType": "month", "year": 2023, "month": 1, "name": "2023年1月"},
    ]
    
    results = []
    
    for test_case in test_cases:
        print(f"\n{'='*60}")
        print(f"测试: {test_case['name']}")
        print(f"{'='*60}")
        
        # 启动任务
        url = f"{BASE_URL}/api/qc/check/batch"
        payload = {k: v for k, v in test_case.items() if k != 'name'}
        
        response = requests.post(url, json=payload, timeout=30)
        data = response.json()
        
        if data.get('code') != 200:
            print(f"✗ 启动失败: {data.get('message')}")
            continue
        
        batch_key = data['data'].get('batchKey')
        print(f"✓ 任务已启动: {batch_key}")
        
        # 简单轮询（最多30次，1分钟）
        for i in range(30):
            time.sleep(2)
            
            status_url = f"{BASE_URL}/api/qc/batch/status/{batch_key}"
            status_response = requests.get(status_url, timeout=10)
            status_data = status_response.json()
            
            if status_data.get('code') == 200:
                status = status_data['data']
                print(f"  [{i+1}] {status.get('progress')}% - {status.get('status')}")
                
                if status.get('status') == 'completed':
                    print(f"✓ 完成: {status.get('caseCount')}份病案, {status.get('totalDefectCount')}个缺陷")
                    results.append({
                        'name': test_case['name'],
                        'success': True,
                        'data': status
                    })
                    break
                elif status.get('status') == 'failed':
                    print(f"✗ 失败")
                    results.append({
                        'name': test_case['name'],
                        'success': False
                    })
                    break
        
        time.sleep(1)  # 间隔1秒再测试下一个
    
    # 汇总结果
    print(f"\n{'='*60}")
    print("测试汇总")
    print(f"{'='*60}")
    
    for result in results:
        if result['success']:
            data = result['data']
            print(f"\n{result['name']}:")
            print(f"  病案数: {data.get('caseCount')}")
            print(f"  缺陷数: {data.get('totalDefectCount')}")
            print(f"  平均得分: {data.get('avgScore'):.2f}")
            print(f"  耗时: {data.get('elapsedSeconds')}秒")
        else:
            print(f"\n{result['name']}: 失败")

def main():
    """运行测试"""
    print("\n" + "="*60)
    print("异步批量质控功能测试")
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
    
    # 测试1: 单个批量质控
    test_async_batch_check()
    
    # 测试2: 多个时间段
    # test_multiple_periods()
    
    print("\n" + "="*60)
    print("前端验证要点:")
    print("="*60)
    print("1. 打开浏览器访问: http://localhost:4103")
    print("2. 进入批量质控页面")
    print("3. 选择2020年1月，点击'开始批量质控'")
    print("4. 观察任务立即启动（不等待完成）")
    print("5. 观察进度条自动更新（每2秒）")
    print("6. 观察实时统计数据更新")
    print("7. 等待任务完成")
    print("8. 点击'查看结果'查看病案明细")
    print("\n特点:")
    print("- 启动立即返回（< 1秒）")
    print("- 自动轮询进度（每2秒）")
    print("- 实时显示统计数据")
    print("- 完成后自动停止轮询")

if __name__ == "__main__":
    main()
