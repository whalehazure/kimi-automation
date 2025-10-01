#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试脚本
用于测试 Kimi 自动化程序的基本功能
"""

import sys
from pathlib import Path


def test_imports():
    """测试导入"""
    print("测试导入模块...")
    try:
        from DrissionPage import Chromium, ChromiumOptions
        print("✅ DrissionPage 导入成功")
        return True
    except ImportError as e:
        print(f"❌ DrissionPage 导入失败: {e}")
        print("请运行: pip install DrissionPage")
        return False


def test_browser():
    """测试浏览器启动"""
    print("\n测试浏览器启动...")
    try:
        from DrissionPage import Chromium, ChromiumOptions
        
        co = ChromiumOptions()
        co.headless(True)
        
        browser = Chromium(co)
        tab = browser.latest_tab
        
        print("✅ 浏览器启动成功")
        
        # 测试访问页面
        print("测试访问页面...")
        tab.get('https://www.baidu.com')
        print(f"页面标题: {tab.title}")
        
        browser.quit()
        print("✅ 浏览器测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 浏览器测试失败: {e}")
        return False


def test_kimi_access():
    """测试访问 Kimi"""
    print("\n测试访问 Kimi.com...")
    try:
        from DrissionPage import Chromium, ChromiumOptions
        
        co = ChromiumOptions()
        co.headless(False)  # 使用有头模式查看
        
        browser = Chromium(co)
        tab = browser.latest_tab
        
        print("访问 Kimi.com...")
        tab.get('https://www.kimi.com/')
        
        print(f"页面标题: {tab.title}")
        
        # 检查是否能找到输入框
        print("查找输入框...")
        input_box = tab.ele('tag:textarea', timeout=5)
        if input_box:
            print("✅ 找到输入框")
        else:
            print("⚠️  未找到输入框（可能需要登录）")
        
        input("\n按 Enter 键关闭浏览器...")
        browser.quit()
        
        print("✅ Kimi 访问测试完成")
        return True
        
    except Exception as e:
        print(f"❌ Kimi 访问测试失败: {e}")
        return False


def test_files():
    """测试文件是否存在"""
    print("\n测试项目文件...")
    
    required_files = [
        'kimi_automation.py',
        'config.py',
        'prompts.txt',
        'requirements.txt'
    ]
    
    all_exist = True
    for filename in required_files:
        if Path(filename).exists():
            print(f"✅ {filename}")
        else:
            print(f"❌ {filename} 不存在")
            all_exist = False
    
    return all_exist


def test_database():
    """测试数据库模块"""
    print("\n测试数据库模块...")
    try:
        from database import KimiDatabase
        
        with KimiDatabase('test.db') as db:
            # 测试保存
            test_packets = [{
                'url': 'https://test.com',
                'method': 'POST',
                'timestamp': '2025-01-01T12:00:00',
                'request_headers': {},
                'response_headers': {},
                'response_body': 'test',
                'status_code': 200
            }]
            
            conv_id = db.save_conversation("测试 prompt", test_packets)
            print(f"保存对话，ID: {conv_id}")
            
            # 测试读取
            conversation = db.get_conversation(conv_id)
            if conversation:
                print(f"读取对话: {conversation['prompt']}")
            
            # 测试统计
            stats = db.get_statistics()
            print(f"统计信息: {stats}")
        
        # 清理测试数据库
        Path('test.db').unlink(missing_ok=True)
        
        print("✅ 数据库模块测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 数据库模块测试失败: {e}")
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("  Kimi 自动化程序 - 快速测试")
    print("=" * 60)
    
    tests = [
        ("导入测试", test_imports),
        ("文件检查", test_files),
        ("浏览器测试", test_browser),
        ("数据库测试", test_database),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"测试 {name} 时发生错误: {e}")
            results.append((name, False))
    
    # 询问是否测试 Kimi 访问
    print("\n" + "=" * 60)
    choice = input("是否测试访问 Kimi.com？(y/n): ").strip().lower()
    if choice == 'y':
        result = test_kimi_access()
        results.append(("Kimi 访问测试", result))
    
    # 输出总结
    print("\n" + "=" * 60)
    print("  测试结果总结")
    print("=" * 60)
    
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name:20s} {status}")
    
    all_passed = all(r[1] for r in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有测试通过！")
        print("\n可以运行主程序:")
        print("  python kimi_automation.py")
    else:
        print("⚠️  部分测试未通过，请检查错误信息")
    print("=" * 60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())

