#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据文件分析脚本
分析 kimi_data/conversation_20251001_095305.json 文件的完整性和质量
"""

import json
import re
from pathlib import Path

def analyze_json_file(file_path):
    """分析 JSON 数据文件"""
    
    print("=" * 80)
    print("Kimi 自动化程序 - 数据文件分析报告")
    print("=" * 80)
    print()
    
    # 1. 读取文件
    print("📁 文件信息")
    print("-" * 80)
    file_path = Path(file_path)
    file_size = file_path.stat().st_size
    print(f"文件路径: {file_path}")
    print(f"文件大小: {file_size:,} 字节 ({file_size / 1024:.2f} KB)")
    print()
    
    # 2. 解析 JSON
    print("📊 JSON 结构验证")
    print("-" * 80)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        print("✅ JSON 格式正确，解析成功")
    except json.JSONDecodeError as e:
        print(f"❌ JSON 格式错误: {e}")
        return
    print()
    
    # 3. 验证顶层结构
    print("🔍 数据完整性验证")
    print("-" * 80)
    
    required_fields = ['timestamp', 'prompt', 'packets_count', 'packets']
    for field in required_fields:
        if field in data:
            print(f"✅ {field}: 存在")
        else:
            print(f"❌ {field}: 缺失")
    
    print()
    print(f"时间戳: {data.get('timestamp', 'N/A')}")
    print(f"Prompt: {data.get('prompt', 'N/A')}")
    print(f"数据包数量: {data.get('packets_count', 0)}")
    print()
    
    # 4. 分析 packets 数组
    if 'packets' not in data or not data['packets']:
        print("❌ packets 数组为空或不存在")
        return
    
    packets = data['packets']
    print(f"📦 数据包分析 (共 {len(packets)} 个)")
    print("-" * 80)
    
    for i, packet in enumerate(packets, 1):
        print(f"\n数据包 #{i}:")
        print(f"  URL: {packet.get('url', 'N/A')}")
        print(f"  方法: {packet.get('method', 'N/A')}")
        print(f"  时间戳: {packet.get('timestamp', 'N/A')}")
        
        # 检查请求头
        if 'request_headers' in packet:
            print(f"  ✅ 请求头: {len(packet['request_headers'])} 个字段")
        else:
            print(f"  ❌ 请求头: 缺失")
        
        # 检查响应头
        if 'response_headers' in packet:
            print(f"  ✅ 响应头: {len(packet['response_headers'])} 个字段")
        else:
            print(f"  ❌ 响应头: 缺失")
        
        # 分析响应体
        if 'response_body' in packet:
            response_body = packet['response_body']
            print(f"  ✅ 响应体: {len(response_body):,} 字符")
            
            # 分析流式数据
            analyze_streaming_data(response_body)
        else:
            print(f"  ❌ 响应体: 缺失")
    
    print()
    print("=" * 80)
    print("分析完成")
    print("=" * 80)


def analyze_streaming_data(response_body):
    """分析流式响应数据"""
    
    print()
    print("  🌊 流式数据分析")
    print("  " + "-" * 76)
    
    # 1. 检测数据格式
    if '{"op":' in response_body or '{"eventOffset":' in response_body:
        print("  ✅ 数据格式: gRPC-Web / JSON 流式格式")
    else:
        print("  ⚠️  数据格式: 未知格式")
    
    # 2. 统计事件数量
    event_pattern = r'"eventOffset":(\d+)'
    events = re.findall(event_pattern, response_body)
    if events:
        event_offsets = [int(e) for e in events]
        print(f"  ✅ 事件数量: {len(event_offsets)} 个")
        print(f"  ✅ 事件范围: eventOffset {min(event_offsets)} - {max(event_offsets)}")
        
        # 检查事件连续性
        missing_events = []
        for i in range(min(event_offsets), max(event_offsets) + 1):
            if i not in event_offsets:
                missing_events.append(i)
        
        if missing_events:
            print(f"  ⚠️  缺失事件: {missing_events[:10]}{'...' if len(missing_events) > 10 else ''}")
        else:
            print(f"  ✅ 事件连续性: 完整（无缺失）")
    else:
        print("  ❌ 未找到 eventOffset 字段")
    
    # 3. 统计心跳包
    heartbeat_count = response_body.count('"heartbeat":{}')
    print(f"  ✅ 心跳包数量: {heartbeat_count} 个")
    
    # 4. 检查操作类型
    op_set_count = response_body.count('"op":"set"')
    op_append_count = response_body.count('"op":"append"')
    print(f"  ✅ 操作类型:")
    print(f"     - set: {op_set_count} 次")
    print(f"     - append: {op_append_count} 次")
    
    # 5. 检查消息状态
    if 'MESSAGE_STATUS_GENERATING' in response_body:
        print(f"  ✅ 消息状态: 包含 MESSAGE_STATUS_GENERATING")
    
    if 'MESSAGE_STATUS_COMPLETED' in response_body:
        print(f"  ✅ 消息状态: 包含 MESSAGE_STATUS_COMPLETED")
    
    # 6. 提取文本内容样本
    content_pattern = r'"content":"([^"]+)"'
    contents = re.findall(content_pattern, response_body)
    if contents:
        # 拼接前 20 个内容片段
        sample_text = ''.join(contents[:20])
        print(f"  ✅ 文本内容样本: {sample_text[:100]}...")
        print(f"  ✅ 内容片段数量: {len(contents)} 个")
    
    # 7. 检查结束标记
    has_finish = False
    if 'finish_reason' in response_body:
        print(f"  ✅ 结束标记: 包含 finish_reason")
        has_finish = True
    
    if '[DONE]' in response_body:
        print(f"  ✅ 结束标记: 包含 [DONE]")
        has_finish = True
    
    if not has_finish:
        print(f"  ⚠️  结束标记: 未找到明确的结束标记")
    
    # 8. 数据完整性评估
    print()
    print("  📋 数据质量评估")
    print("  " + "-" * 76)
    
    score = 0
    max_score = 7
    
    if events:
        score += 1
        print("  ✅ [1/7] 包含事件序列")
    else:
        print("  ❌ [1/7] 缺少事件序列")
    
    if heartbeat_count > 0:
        score += 1
        print("  ✅ [2/7] 包含心跳包")
    else:
        print("  ❌ [2/7] 缺少心跳包")
    
    if op_append_count > 0:
        score += 1
        print("  ✅ [3/7] 包含增量更新")
    else:
        print("  ❌ [3/7] 缺少增量更新")
    
    if contents:
        score += 1
        print("  ✅ [4/7] 包含文本内容")
    else:
        print("  ❌ [4/7] 缺少文本内容")
    
    if 'MESSAGE_STATUS_GENERATING' in response_body:
        score += 1
        print("  ✅ [5/7] 包含生成状态")
    else:
        print("  ❌ [5/7] 缺少生成状态")
    
    if 'MESSAGE_STATUS_COMPLETED' in response_body:
        score += 1
        print("  ✅ [6/7] 包含完成状态")
    else:
        print("  ❌ [6/7] 缺少完成状态")
    
    if not missing_events:
        score += 1
        print("  ✅ [7/7] 事件序列完整")
    else:
        print("  ❌ [7/7] 事件序列不完整")
    
    print()
    print(f"  📊 数据质量得分: {score}/{max_score} ({score/max_score*100:.1f}%)")
    
    if score == max_score:
        print("  🎉 评级: 优秀 - 数据完整且质量高")
    elif score >= 5:
        print("  ✅ 评级: 良好 - 数据基本完整")
    elif score >= 3:
        print("  ⚠️  评级: 一般 - 数据部分缺失")
    else:
        print("  ❌ 评级: 较差 - 数据严重缺失")


if __name__ == '__main__':
    analyze_json_file('kimi_data/conversation_20251001_095305.json')

