#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境测试脚本
用于验证 DrissionPage 和浏览器是否正确安装
"""

import sys
import subprocess
from pathlib import Path


def print_section(title):
    """打印分隔线"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def check_python_version():
    """检查 Python 版本"""
    print_section("检查 Python 版本")
    version = sys.version_info
    print(f"Python 版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python 版本符合要求 (>= 3.8)")
        return True
    else:
        print("❌ Python 版本过低，需要 3.8 或更高版本")
        return False


def check_drissionpage():
    """检查 DrissionPage 是否安装"""
    print_section("检查 DrissionPage")
    try:
        import DrissionPage
        version = DrissionPage.__version__ if hasattr(DrissionPage, '__version__') else "未知"
        print(f"DrissionPage 版本: {version}")
        print("✅ DrissionPage 已安装")
        return True
    except ImportError:
        print("❌ DrissionPage 未安装")
        print("请运行: pip install DrissionPage")
        return False


def check_chromium():
    """检查 Chromium 浏览器"""
    print_section("检查 Chromium 浏览器")
    
    # 常见的浏览器路径
    possible_paths = [
        'chromium-browser',
        'chromium',
        'google-chrome',
        'chrome',
        '/usr/bin/chromium-browser',
        '/usr/bin/chromium',
        '/usr/bin/google-chrome',
        'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
        'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    ]
    
    found = False
    for path in possible_paths:
        try:
            result = subprocess.run(
                [path, '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                print(f"找到浏览器: {path}")
                print(f"版本: {result.stdout.strip()}")
                print("✅ 浏览器可用")
                found = True
                break
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
    
    if not found:
        print("❌ 未找到 Chromium/Chrome 浏览器")
        print("Ubuntu 安装: sudo apt install chromium-browser")
        print("或手动设置浏览器路径")
    
    return found


def check_xvfb():
    """检查 Xvfb（仅 Linux）"""
    if sys.platform != 'linux':
        return True
    
    print_section("检查 Xvfb（虚拟显示）")
    try:
        result = subprocess.run(
            ['which', 'Xvfb'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print(f"Xvfb 路径: {result.stdout.strip()}")
            print("✅ Xvfb 已安装")
            return True
        else:
            print("⚠️  Xvfb 未安装（无头模式需要）")
            print("安装: sudo apt install xvfb")
            return False
    except FileNotFoundError:
        print("⚠️  无法检查 Xvfb")
        return False


def check_files():
    """检查必要文件"""
    print_section("检查项目文件")
    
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


def test_drissionpage():
    """测试 DrissionPage 基本功能"""
    print_section("测试 DrissionPage 基本功能")
    
    try:
        from DrissionPage import Chromium, ChromiumOptions
        
        print("创建浏览器选项...")
        co = ChromiumOptions()
        co.headless(True)
        
        print("尝试启动浏览器...")
        browser = Chromium(co)
        tab = browser.latest_tab
        
        print("访问测试页面...")
        tab.get('https://www.baidu.com')
        
        print(f"页面标题: {tab.title}")
        
        print("关闭浏览器...")
        browser.quit()
        
        print("✅ DrissionPage 功能测试通过")
        return True
        
    except Exception as e:
        print(f"❌ DrissionPage 测试失败: {e}")
        return False


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("  Kimi 自动化程序 - 环境检测")
    print("=" * 60)
    
    results = []
    
    # 执行各项检查
    results.append(("Python 版本", check_python_version()))
    results.append(("DrissionPage", check_drissionpage()))
    results.append(("浏览器", check_chromium()))
    results.append(("Xvfb", check_xvfb()))
    results.append(("项目文件", check_files()))
    
    # 如果基本检查通过，进行功能测试
    if all(r[1] for r in results[:3]):
        results.append(("功能测试", test_drissionpage()))
    
    # 输出总结
    print_section("检测结果总结")
    
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name:20s} {status}")
    
    all_passed = all(r[1] for r in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有检查通过！环境配置正确。")
        print("可以运行: python kimi_automation.py")
    else:
        print("⚠️  部分检查未通过，请根据提示修复问题。")
    print("=" * 60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())

