#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kimi 自动化交互程序
使用 DrissionPage 实现自动化登录、对话和数据采集
"""

import os
import json
import time
import random
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from DrissionPage import Chromium, ChromiumOptions
from DrissionPage.errors import ElementNotFoundError
import config  # 导入配置文件


# 配置日志
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class KimiAutomation:
    """Kimi 自动化交互类"""
    
    def __init__(self, headless: bool = None):
        """
        初始化自动化程序

        Args:
            headless: 是否使用无头模式（None 表示使用 config.py 中的配置）
        """
        # 如果没有指定 headless，则使用配置文件中的值
        self.headless = headless if headless is not None else config.HEADLESS
        self.browser = None
        self.tab = None
        self.data_dir = Path(config.DATA_DIR)
        self.data_dir.mkdir(exist_ok=True)
        
        # 初始化浏览器
        self._init_browser()
    
    def _init_browser(self):
        """初始化浏览器"""
        try:
            co = ChromiumOptions()

            # 设置无头模式（Ubuntu 服务器使用）
            if self.headless:
                co.headless(True)
                # 设置自定义 User-Agent，移除 Headless 标识以避免被检测
                custom_ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36'
                co.set_user_agent(custom_ua)
                logger.info(f"无头模式已启用，使用自定义 User-Agent: {custom_ua}")

            # 设置其他选项
            co.set_argument('--no-sandbox')
            co.set_argument('--disable-dev-shm-usage')
            co.set_argument('--disable-blink-features=AutomationControlled')

            # 创建浏览器实例
            self.browser = Chromium(co)
            self.tab = self.browser.latest_tab

            logger.info("浏览器初始化成功")
        except Exception as e:
            logger.error(f"浏览器初始化失败: {e}")
            raise
    

    def check_login_status(self) -> bool:
        """
        智能检测登录状态

        检测方法：
        1. 检查是否存在"登录"按钮（未登录的标志）
        2. 检查是否存在用户信息元素（已登录的标志）

        Returns:
            是否已登录
        """
        try:
            logger.info("正在检测登录状态...")

            # 方法1: 检查是否存在"登录"按钮
            try:
                login_btn = self.tab.ele('text=登录', timeout=2)
                if login_btn:
                    logger.info("❌ 检测到登录按钮，当前未登录")
                    return False
            except:
                pass  # 没找到登录按钮，继续检查

            # 方法2: 检查是否存在用户头像或用户名（已登录的标志）
            try:
                # 尝试查找用户相关元素
                user_element = self.tab.ele('tag:img@@alt^=登月者', timeout=2)
                if user_element:
                    logger.info("✅ 检测到用户信息，当前已登录")
                    return True
            except:
                pass

            # 方法3: 检查 URL 或其他特征
            # 如果既没有登录按钮，也没有明确的用户信息，假设已登录
            logger.info("✅ 未检测到登录按钮，假设已登录")
            return True

        except Exception as e:
            logger.warning(f"登录状态检测异常: {e}，假设已登录")
            return True
    
    def login_with_phone(self):
        """手机验证码登录（需要人工输入验证码）"""
        logger.info("=" * 50)
        logger.info("开始手机验证码登录流程")
        logger.info("=" * 50)
        
        try:
            # 访问网站
            self.tab.get('https://www.kimi.com/')
            time.sleep(2)
            
            # 点击登录按钮
            login_btn = self.tab.ele('登录', timeout=5)
            if login_btn:
                login_btn.click()
                time.sleep(2)
            
            # 确保在手机号登录标签页
            phone_tab = self.tab.ele('手机号快捷登录', timeout=5)
            if phone_tab:
                phone_tab.click()
                time.sleep(1)
            
            # 提示用户输入手机号
            print("\n" + "=" * 50)
            print("请在浏览器中完成以下操作：")
            print("1. 输入手机号")
            print("2. 点击'发送验证码'")
            print("3. 输入收到的验证码")
            print("4. 勾选协议并点击'登录'")
            print("=" * 50)
            
            # 等待用户完成登录
            input("\n完成登录后，请按 Enter 键继续...")
            
            # 等待页面加载
            time.sleep(3)
            
            # 检查登录状态
            if self.check_login_status():
                logger.info("✅ 登录成功！")
                logger.info("DrissionPage 会自动保持登录状态，下次运行无需重新登录")
                return True
            else:
                logger.error("❌ 登录失败，请重试")
                return False
                
        except Exception as e:
            logger.error(f"登录过程出错: {e}")
            return False
    
    def login_with_wechat(self):
        """
        微信扫码登录（支持有头和无头模式）

        有头模式：正常显示二维码
        无头模式：保存二维码图片到文件
        """
        logger.info("=" * 50)
        logger.info("开始微信扫码登录流程")
        logger.info("=" * 50)

        try:
            # 访问网站
            self.tab.get('https://www.kimi.com/')
            time.sleep(2)

            # 点击登录按钮
            login_btn = self.tab.ele('text=登录', timeout=5)
            if login_btn:
                login_btn.click()
                time.sleep(2)
                logger.info("已点击登录按钮")

            # 切换到微信扫码登录
            wechat_tab = self.tab.ele('text=微信扫码登录', timeout=5)
            if wechat_tab:
                wechat_tab.click()
                time.sleep(3)
                logger.info("已切换到微信扫码登录")

            # 无头模式：保存二维码图片
            if self.headless:
                try:
                    logger.info("无头模式：正在保存二维码图片...")
                    # 尝试截取二维码区域
                    # 注意：这里需要根据实际页面结构调整选择器
                    qr_container = self.tab.ele('tag:canvas', timeout=5)
                    if qr_container:
                        qr_container.get_screenshot(path='qrcode.png', full_page=False)
                        logger.info("✅ 二维码已保存到 qrcode.png")

                        print("\n" + "=" * 60)
                        print("⚠️  无头模式：二维码已保存到 qrcode.png")
                        print("=" * 60)
                        print("\n请按以下步骤操作：")
                        print("1. 使用以下命令下载二维码图片：")
                        print("   scp user@server:/path/to/qrcode.png .")
                        print("\n2. 使用微信扫描下载的图片")
                        print("\n3. 扫码成功后，按 Enter 键继续...")
                        print("=" * 60 + "\n")
                    else:
                        logger.warning("未找到二维码元素，请手动查看浏览器")
                except Exception as e:
                    logger.warning(f"保存二维码失败: {e}")
                    print("\n⚠️  无法自动保存二维码，请手动截图")
            else:
                # 有头模式：正常提示
                print("\n" + "=" * 50)
                print("请使用微信扫描浏览器中的二维码")
                print("=" * 50)

            # 等待用户完成扫码
            input("\n完成扫码登录后，请按 Enter 键继续...")

            # 等待页面加载
            logger.info("等待登录完成...")
            time.sleep(3)

            # 检查登录状态
            if self.check_login_status():
                logger.info("✅ 登录成功！")
                logger.info("DrissionPage 会自动保持登录状态，下次运行无需重新登录")
                return True
            else:
                logger.error("❌ 登录失败，请重试")
                return False

        except Exception as e:
            logger.error(f"登录过程出错: {e}")
            return False
    
    def ensure_login(self) -> bool:
        """
        智能确保已登录

        优化逻辑：
        1. 首先访问 Kimi.com
        2. 自动检测当前浏览器会话的登录状态
        3. 如果已登录，直接继续
        4. 如果未登录，提示用户选择登录方式

        Returns:
            是否成功登录
        """
        try:
            # 访问网站
            logger.info("正在访问 Kimi.com...")
            self.tab.get('https://www.kimi.com/')
            time.sleep(3)  # 等待页面加载

            # 自动检测登录状态
            if self.check_login_status():
                logger.info("✅ 检测到已登录状态，无需重新登录")
                logger.info("DrissionPage 自动复用了之前的浏览器会话")
                return True

            # 未登录，需要登录
            logger.info("⚠️  未检测到登录状态，需要登录")
            print("\n请选择登录方式：")
            print("1. 手机验证码登录")
            print("2. 微信扫码登录")

            choice = input("请输入选项 (1/2): ").strip()

            if choice == '1':
                return self.login_with_phone()
            elif choice == '2':
                return self.login_with_wechat()
            else:
                logger.error("❌ 无效的选项")
                return False

        except Exception as e:
            logger.error(f"登录检测失败: {e}")
            return False

    def start_listening_network(self):
        """启动网络监听，捕获流式响应"""
        try:
            # 监听包含 completion 数据的请求
            # Kimi 使用 gRPC-Web API 返回流式数据
            # 实际 API 端点: /apiv2/kimi.gateway.chat.v1.ChatService/Chat
            self.tab.listen.start('ChatService/Chat')
            logger.info("网络监听已启动，监听关键词: ChatService/Chat")
        except Exception as e:
            logger.error(f"启动网络监听失败: {e}")

    def find_input_box(self):
        """查找输入框"""
        try:
            # 尝试多种定位方式
            input_box = self.tab.ele('tag:textarea', timeout=5)
            if not input_box:
                input_box = self.tab.ele('@placeholder=尽管问', timeout=5)
            if not input_box:
                input_box = self.tab.ele('尽管问', timeout=5)

            return input_box
        except Exception as e:
            logger.error(f"查找输入框失败: {e}")
            return None

    def send_prompt(self, prompt: str) -> bool:
        """
        发送 prompt 到 Kimi

        Args:
            prompt: 要发送的提示词

        Returns:
            是否成功发送
        """
        try:
            logger.info(f"准备发送 prompt: {prompt[:50]}...")

            # 查找输入框
            input_box = self.find_input_box()
            if not input_box:
                logger.error("未找到输入框")
                return False

            # 清空输入框
            input_box.clear()
            time.sleep(0.5)

            # 输入 prompt
            input_box.input(prompt)
            time.sleep(1)

            # 查找并点击发送按钮
            # 尝试多种方式定位发送按钮
            send_btn = None

            # 方式1: 通过图标定位
            try:
                send_btn = self.tab.ele('tag:button', timeout=2)
            except:
                pass

            # 方式2: 通过键盘发送（更可靠）
            if not send_btn:
                logger.info("使用键盘 Enter 发送")
                input_box.input('\n')
            else:
                send_btn.click()

            logger.info("Prompt 已发送")
            time.sleep(2)
            return True

        except Exception as e:
            logger.error(f"发送 prompt 失败: {e}")
            return False

    def capture_streaming_response(self, timeout: int = 120) -> List[Dict]:
        """
        捕获流式响应数据

        Args:
            timeout: 超时时间（秒）

        Returns:
            捕获到的数据包列表
        """
        packets = []
        start_time = time.time()

        try:
            logger.info("开始捕获流式响应...")

            # 持续监听数据包
            while time.time() - start_time < timeout:
                try:
                    # 等待数据包（设置较短的超时）
                    packet = self.tab.listen.wait(timeout=5)

                    if packet:
                        # 保存原始数据
                        packet_data = {
                            'url': packet.url,
                            'method': packet.method,
                            'timestamp': datetime.now().isoformat(),
                            'request_headers': dict(packet.request.headers) if hasattr(packet, 'request') else {},
                            'response_headers': dict(packet.response.headers) if hasattr(packet, 'response') else {},
                            'response_body': packet.response.body if hasattr(packet, 'response') else None,
                            'status_code': packet.response.status if hasattr(packet, 'response') else None
                        }

                        packets.append(packet_data)
                        logger.info(f"捕获到数据包: {packet.url}")

                        # 检查是否是最后一个数据包
                        # 通常流式响应结束会有特定标记
                        if packet_data.get('response_body'):
                            body_str = str(packet_data['response_body'])
                            if '[DONE]' in body_str or 'finish_reason' in body_str:
                                logger.info("检测到响应结束标记")
                                break

                except Exception as e:
                    # 超时或其他错误，可能响应已结束
                    if packets:
                        logger.info("未捕获到新数据包，响应可能已结束")
                        break
                    else:
                        logger.warning(f"等待数据包时出错: {e}")

            logger.info(f"共捕获 {len(packets)} 个数据包")
            return packets

        except Exception as e:
            logger.error(f"捕获流式响应失败: {e}")
            return packets

    def save_conversation_data(self, prompt: str, packets: List[Dict]):
        """
        保存对话数据

        Args:
            prompt: 发送的提示词
            packets: 捕获的数据包
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = self.data_dir / f'conversation_{timestamp}.json'

            data = {
                'timestamp': datetime.now().isoformat(),
                'prompt': prompt,
                'packets_count': len(packets),
                'packets': packets
            }

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.info(f"对话数据已保存到: {filename}")

        except Exception as e:
            logger.error(f"保存对话数据失败: {e}")

    def process_single_prompt(self, prompt: str) -> bool:
        """
        处理单个 prompt

        Args:
            prompt: 要处理的提示词

        Returns:
            是否成功处理
        """
        try:
            logger.info("=" * 60)
            logger.info(f"开始处理 prompt: {prompt[:100]}...")
            logger.info("=" * 60)

            # 启动网络监听
            self.start_listening_network()

            # 发送 prompt
            if not self.send_prompt(prompt):
                logger.error("发送 prompt 失败")
                return False

            # 捕获流式响应
            packets = self.capture_streaming_response(timeout=config.RESPONSE_TIMEOUT)

            if not packets:
                logger.warning("未捕获到任何数据包")
                return False

            # 保存数据
            self.save_conversation_data(prompt, packets)

            logger.info("Prompt 处理完成")
            return True

        except Exception as e:
            logger.error(f"处理 prompt 失败: {e}")
            return False

    def run_automation(self, prompts: List[str]):
        """
        运行自动化流程

        Args:
            prompts: 提示词列表
        """
        try:
            logger.info("=" * 60)
            logger.info("开始运行 Kimi 自动化程序")
            logger.info(f"共有 {len(prompts)} 个 prompt 待处理")
            logger.info("=" * 60)

            # 确保已登录
            if not self.ensure_login():
                logger.error("登录失败，程序退出")
                return

            # 处理每个 prompt
            for i, prompt in enumerate(prompts, 1):
                logger.info(f"\n处理进度: {i}/{len(prompts)}")

                # 处理 prompt
                success = self.process_single_prompt(prompt)

                if not success:
                    logger.warning(f"Prompt {i} 处理失败，继续下一个")

                # 如果不是最后一个 prompt，随机休息
                if i < len(prompts):
                    sleep_time = random.randint(config.MIN_SLEEP_TIME, config.MAX_SLEEP_TIME)
                    logger.info(f"休息 {sleep_time} 秒 ({sleep_time/60:.1f} 分钟)...")
                    time.sleep(sleep_time)

            logger.info("=" * 60)
            logger.info("所有 prompt 处理完成！")
            logger.info("=" * 60)

        except KeyboardInterrupt:
            logger.info("用户中断程序")
        except Exception as e:
            logger.error(f"运行自动化流程失败: {e}")
        finally:
            self.cleanup()

    def cleanup(self):
        """清理资源"""
        try:
            if self.browser:
                logger.info("关闭浏览器...")
                self.browser.quit()
        except Exception as e:
            logger.error(f"清理资源失败: {e}")


def load_prompts_from_file(filename: str) -> List[str]:
    """
    从文件加载 prompts

    Args:
        filename: 文件名

    Returns:
        prompts 列表
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            prompts = [line.strip() for line in f if line.strip()]
        logger.info(f"从 {filename} 加载了 {len(prompts)} 个 prompts")
        return prompts
    except Exception as e:
        logger.error(f"加载 prompts 文件失败: {e}")
        return []


def main():
    """主函数"""
    logger.info("="*60)
    logger.info("Kimi 自动化程序启动")
    logger.info("="*60)

    # 显示配置信息
    logger.info(f"配置信息:")
    logger.info(f"  - 无头模式: {config.HEADLESS}")
    logger.info(f"  - 休息时间: {config.MIN_SLEEP_TIME}-{config.MAX_SLEEP_TIME} 秒")
    logger.info(f"  - 响应超时: {config.RESPONSE_TIMEOUT} 秒")
    logger.info(f"  - 数据目录: {config.DATA_DIR}")
    logger.info(f"  - Prompts 文件: {config.PROMPTS_FILE}")
    logger.info("")

    # 从文件加载 prompts
    prompts = load_prompts_from_file(config.PROMPTS_FILE)

    if not prompts:
        logger.error("没有找到任何 prompts，程序退出")
        return

    logger.info(f"准备处理 {len(prompts)} 个 prompts")
    logger.info("")

    # 创建自动化实例（使用 config.py 中的配置）
    automation = KimiAutomation()

    # 运行自动化
    automation.run_automation(prompts)


if __name__ == '__main__':
    main()

