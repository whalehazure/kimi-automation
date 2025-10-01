#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 User-Agent 设置
验证无头模式下是否正确设置了自定义 User-Agent
"""

import sys
from DrissionPage import Chromium, ChromiumOptions

def test_user_agent(headless=False):
    """测试 User-Agent 设置"""
    print(f"\n{'='*60}")
    print(f"测试模式: {'无头模式' if headless else '有头模式'}")
    print(f"{'='*60}\n")
    
    try:
        # 初始化浏览器选项
        co = ChromiumOptions()
        
        if headless:
            co.headless(True)
            # 设置自定义 User-Agent
            custom_ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36'
            co.set_user_agent(custom_ua)
            print(f"✅ 已设置自定义 User-Agent:")
            print(f"   {custom_ua}\n")
        
        # 设置其他选项
        co.set_argument('--no-sandbox')
        co.set_argument('--disable-dev-shm-usage')
        co.set_argument('--disable-blink-features=AutomationControlled')
        
        # 创建浏览器实例
        print("正在启动浏览器...")
        browser = Chromium(co)
        tab = browser.latest_tab
        print("✅ 浏览器启动成功\n")
        
        # 访问测试页面
        print("正在访问 User-Agent 检测页面...")
        tab.get('https://www.whatismybrowser.com/detect/what-is-my-user-agent')
        
        # 等待页面加载
        import time
        time.sleep(3)
        
        # 获取显示的 User-Agent
        try:
            # 尝试多种方式获取 User-Agent
            ua_element = tab.ele('tag:div@@class=string-major', timeout=5)
            if ua_element:
                detected_ua = ua_element.text
                print(f"✅ 检测到的 User-Agent:")
                print(f"   {detected_ua}\n")
                
                # 检查是否包含 Headless 字样
                if 'headless' in detected_ua.lower():
                    print("❌ 警告: User-Agent 中包含 'Headless' 字样！")
                    print("   网站可能会检测到这是无头浏览器。\n")
                else:
                    print("✅ User-Agent 中不包含 'Headless' 字样")
                    print("   看起来像正常的浏览器。\n")
                
                # 如果是无头模式，验证是否匹配自定义 UA
                if headless:
                    if custom_ua in detected_ua:
                        print("✅ 自定义 User-Agent 设置成功！")
                    else:
                        print("⚠️  检测到的 User-Agent 与设置的不完全匹配")
                        print("   这可能是正常的，因为浏览器可能会添加额外信息。")
            else:
                print("⚠️  无法获取 User-Agent 元素")
        except Exception as e:
            print(f"⚠️  获取 User-Agent 时出错: {e}")
        
        # 使用 JavaScript 获取 User-Agent
        print("\n使用 JavaScript 获取 User-Agent:")
        js_ua = tab.run_js('return navigator.userAgent;')
        print(f"   {js_ua}\n")
        
        if 'headless' in js_ua.lower():
            print("❌ JavaScript 检测到 'Headless' 字样！")
        else:
            print("✅ JavaScript 未检测到 'Headless' 字样")
        
        # 保持浏览器打开一会儿以便观察
        if not headless:
            print("\n浏览器将保持打开 10 秒以便观察...")
            time.sleep(10)
        
        # 关闭浏览器
        print("\n正在关闭浏览器...")
        browser.quit()
        print("✅ 测试完成\n")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}\n")
        return False


if __name__ == '__main__':
    print("\n" + "="*60)
    print("User-Agent 设置测试")
    print("="*60)
    
    # 测试有头模式
    print("\n【测试 1】有头模式（HEADLESS = False）")
    test_user_agent(headless=False)
    
    # 测试无头模式
    print("\n【测试 2】无头模式（HEADLESS = True）")
    test_user_agent(headless=True)
    
    print("\n" + "="*60)
    print("所有测试完成")
    print("="*60 + "\n")

