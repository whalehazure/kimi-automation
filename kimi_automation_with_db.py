#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kimi 自动化交互程序（数据库版本）
使用 DrissionPage 实现自动化登录、对话和数据采集
数据保存到 SQLite 数据库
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
from database import KimiDatabase


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('kimi_automation.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class KimiAutomationWithDB:
    """Kimi 自动化交互类（数据库版本）"""
    
    def __init__(self, headless: bool = False, use_database: bool = True):
        """
        初始化自动化程序
        
        Args:
            headless: 是否使用无头模式
            use_database: 是否使用数据库存储
        """
        self.headless = headless
        self.use_database = use_database
        self.browser = None
        self.tab = None
        self.cookies_file = Path('kimi_cookies.json')
        self.data_dir = Path('kimi_data')
        self.data_dir.mkdir(exist_ok=True)
        
        # 初始化数据库
        if self.use_database:
            self.db = KimiDatabase()
            logger.info("数据库已初始化")
        else:
            self.db = None
        
        # 初始化浏览器
        self._init_browser()
    
    def _init_browser(self):
        """初始化浏览器"""
        try:
            co = ChromiumOptions()
            
            # 设置无头模式（Ubuntu 服务器使用）
            if self.headless:
                co.headless(True)
            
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
    
    def save_cookies(self):
        """保存 cookies 到文件"""
        try:
            cookies = self.tab.cookies()
            with open(self.cookies_file, 'w', encoding='utf-8') as f:
                json.dump(cookies, f, ensure_ascii=False, indent=2)
            logger.info(f"Cookies 已保存到 {self.cookies_file}")
        except Exception as e:
            logger.error(f"保存 cookies 失败: {e}")
    
    def load_cookies(self) -> bool:
        """加载 cookies"""
        if not self.cookies_file.exists():
            logger.info("Cookies 文件不存在")
            return False
        
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            
            self.tab.get('https://www.kimi.com/')
            time.sleep(2)
            
            for cookie in cookies:
                self.tab.set.cookies(cookie)
            
            self.tab.refresh()
            time.sleep(3)
            
            logger.info("Cookies 加载成功")
            return True
        except Exception as e:
            logger.error(f"加载 cookies 失败: {e}")
            return False
    
    def check_login_status(self) -> bool:
        """检查是否已登录"""
        try:
            login_btn = self.tab.ele('登录', timeout=3)
            if login_btn:
                logger.info("未登录状态")
                return False
            logger.info("已登录状态")
            return True
        except:
            logger.info("已登录状态")
            return True
    
    def ensure_login(self) -> bool:
        """确保已登录"""
        if self.load_cookies():
            if self.check_login_status():
                logger.info("使用已保存的 cookies 登录成功")
                return True
        
        logger.info("需要重新登录")
        print("\n请选择登录方式：")
        print("1. 手机验证码登录")
        print("2. 微信扫码登录")
        
        choice = input("请输入选项 (1/2): ").strip()
        
        if choice == '1':
            return self.login_with_phone()
        elif choice == '2':
            return self.login_with_wechat()
        else:
            logger.error("无效的选项")
            return False
    
    def login_with_phone(self):
        """手机验证码登录"""
        logger.info("开始手机验证码登录流程")
        try:
            self.tab.get('https://www.kimi.com/')
            time.sleep(2)
            
            login_btn = self.tab.ele('登录', timeout=5)
            if login_btn:
                login_btn.click()
                time.sleep(2)
            
            phone_tab = self.tab.ele('手机号快捷登录', timeout=5)
            if phone_tab:
                phone_tab.click()
                time.sleep(1)
            
            print("\n请在浏览器中完成登录操作...")
            input("完成登录后，请按 Enter 键继续...")
            
            time.sleep(3)
            
            if self.check_login_status():
                logger.info("登录成功！")
                self.save_cookies()
                return True
            else:
                logger.error("登录失败")
                return False
        except Exception as e:
            logger.error(f"登录过程出错: {e}")
            return False
    
    def login_with_wechat(self):
        """微信扫码登录"""
        logger.info("开始微信扫码登录流程")
        try:
            self.tab.get('https://www.kimi.com/')
            time.sleep(2)
            
            login_btn = self.tab.ele('登录', timeout=5)
            if login_btn:
                login_btn.click()
                time.sleep(2)
            
            wechat_tab = self.tab.ele('微信扫码登录', timeout=5)
            if wechat_tab:
                wechat_tab.click()
                time.sleep(2)
            
            print("\n请使用微信扫描浏览器中的二维码...")
            input("完成扫码登录后，请按 Enter 键继续...")
            
            time.sleep(3)
            
            if self.check_login_status():
                logger.info("登录成功！")
                self.save_cookies()
                return True
            else:
                logger.error("登录失败")
                return False
        except Exception as e:
            logger.error(f"登录过程出错: {e}")
            return False
    
    def start_listening_network(self):
        """启动网络监听"""
        try:
            self.tab.listen.start('api/chat')
            logger.info("网络监听已启动")
        except Exception as e:
            logger.error(f"启动网络监听失败: {e}")
    
    def send_prompt(self, prompt: str) -> bool:
        """发送 prompt"""
        try:
            logger.info(f"发送 prompt: {prompt[:50]}...")
            
            input_box = self.tab.ele('tag:textarea', timeout=5)
            if not input_box:
                logger.error("未找到输入框")
                return False
            
            input_box.clear()
            time.sleep(0.5)
            input_box.input(prompt)
            time.sleep(1)
            input_box.input('\n')
            
            logger.info("Prompt 已发送")
            time.sleep(2)
            return True
        except Exception as e:
            logger.error(f"发送 prompt 失败: {e}")
            return False
    
    def capture_streaming_response(self, timeout: int = 120) -> List[Dict]:
        """捕获流式响应"""
        packets = []
        start_time = time.time()
        
        try:
            logger.info("开始捕获流式响应...")
            
            while time.time() - start_time < timeout:
                try:
                    packet = self.tab.listen.wait(timeout=5)
                    
                    if packet:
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
                        logger.info(f"捕获数据包: {packet.url}")
                        
                        if packet_data.get('response_body'):
                            body_str = str(packet_data['response_body'])
                            if '[DONE]' in body_str or 'finish_reason' in body_str:
                                logger.info("响应结束")
                                break
                except:
                    if packets:
                        break
            
            logger.info(f"共捕获 {len(packets)} 个数据包")
            return packets
        except Exception as e:
            logger.error(f"捕获失败: {e}")
            return packets
    
    def save_conversation_data(self, prompt: str, packets: List[Dict]):
        """保存对话数据"""
        try:
            # 保存到数据库
            if self.use_database and self.db:
                conv_id = self.db.save_conversation(prompt, packets)
                logger.info(f"数据已保存到数据库，ID: {conv_id}")
            
            # 同时保存到 JSON 文件（备份）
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
            
            logger.info(f"数据已保存到文件: {filename}")
        except Exception as e:
            logger.error(f"保存数据失败: {e}")
    
    def run_automation(self, prompts: List[str]):
        """运行自动化流程"""
        try:
            logger.info(f"开始运行，共 {len(prompts)} 个 prompt")
            
            if not self.ensure_login():
                logger.error("登录失败")
                return
            
            for i, prompt in enumerate(prompts, 1):
                logger.info(f"进度: {i}/{len(prompts)}")
                
                self.start_listening_network()
                
                if self.send_prompt(prompt):
                    packets = self.capture_streaming_response()
                    if packets:
                        self.save_conversation_data(prompt, packets)
                
                if i < len(prompts):
                    sleep_time = random.randint(240, 360)
                    logger.info(f"休息 {sleep_time/60:.1f} 分钟...")
                    time.sleep(sleep_time)
            
            logger.info("所有任务完成！")
        except Exception as e:
            logger.error(f"运行失败: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """清理资源"""
        try:
            if self.db:
                self.db.close()
            if self.browser:
                self.browser.quit()
        except Exception as e:
            logger.error(f"清理失败: {e}")


def main():
    """主函数"""
    prompts = [
        "请介绍一下人工智能的发展历史",
        "什么是机器学习？请详细解释",
        "深度学习和传统机器学习有什么区别？"
    ]
    
    automation = KimiAutomationWithDB(headless=False, use_database=True)
    automation.run_automation(prompts)


if __name__ == '__main__':
    main()

