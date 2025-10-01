#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件
"""

# 浏览器配置
HEADLESS = True  # 是否使用无头模式（Ubuntu 服务器设置为 True）
BROWSER_PATH = None  # 浏览器路径（None 表示自动检测）

# 登录配置
AUTO_DETECT_LOGIN = True  # 自动检测登录状态
SAVE_QRCODE_IN_HEADLESS = True  # 无头模式下保存二维码
QRCODE_FILE = 'qrcode.png'  # 二维码保存路径

# 网络监听配置
LISTEN_KEYWORDS = ['api/chat', 'completion', 'stream']  # 监听的关键词

# 超时配置
LOGIN_TIMEOUT = 300  # 登录超时时间（秒）
RESPONSE_TIMEOUT = 120  # 响应超时时间（秒）
ELEMENT_TIMEOUT = 10  # 元素查找超时时间（秒）

# 休息时间配置（秒）
MIN_SLEEP_TIME = 240  # 最小休息时间（4分钟）
MAX_SLEEP_TIME = 360  # 最大休息时间（6分钟）

# 文件路径配置
DATA_DIR = 'kimi_data'
PROMPTS_FILE = 'prompts.txt'
LOG_FILE = 'kimi_automation.log'

# 日志配置
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'

# 重试配置
MAX_RETRIES = 3  # 最大重试次数
RETRY_DELAY = 5  # 重试延迟（秒）

