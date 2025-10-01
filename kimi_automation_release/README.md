# Kimi 自动化交互程序

基于 DrissionPage 开发的 Kimi.com 自动化交互工具，支持自动登录、批量发送 prompt、捕获流式响应数据，并可在 Ubuntu 服务器上无人值守运行。

## 🎯 功能特性

- ✅ **智能登录** 🆕：自动检测登录状态，已登录时跳过登录流程
- ✅ **会话持久化** 🆕：利用 DrissionPage 自动管理浏览器会话，无需手动管理 cookies
- ✅ **多种登录方式**：支持手机验证码和微信扫码（无头模式支持保存二维码图片）
- ✅ **批量处理**：从列表中自动读取并处理多个 prompt
- ✅ **流式数据捕获**：监听网络请求，捕获原始 gRPC-Web 流式响应
- ✅ **智能休息**：每次对话后随机休息 4-6 分钟，模拟真实用户行为
- ✅ **无人值守**：支持在 Ubuntu 服务器上后台运行
- ✅ **完整日志**：详细记录运行过程，便于调试和监控
- ✅ **数据持久化**：保存每次对话的 prompt 和完整响应数据

## 📁 项目结构

```
kimi/
├── kimi_automation.py      # 主程序
├── config.py               # 配置文件
├── prompts.txt             # Prompt 列表
├── requirements.txt        # Python 依赖
├── DEPLOYMENT.md           # Ubuntu 部署文档
├── README.md               # 项目说明
├── LOGIN_OPTIMIZATION.md   # 登录优化说明 🆕
├── kimi_automation.log     # 运行日志（自动生成）
└── kimi_data/              # 数据目录（自动生成）
    ├── conversation_20250101_120000.json
    ├── conversation_20250101_120530.json
    └── ...
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Prompt 列表

编辑 `prompts.txt`，每行一个 prompt：

```
请介绍一下人工智能的发展历史
什么是机器学习？请详细解释
深度学习和传统机器学习有什么区别？
```

### 3. 运行程序

```bash
python kimi_automation.py
```

**首次运行**：程序会自动检测登录状态

- 如果已登录：直接开始处理 prompt
- 如果未登录：提示选择登录方式

```
请选择登录方式：
1. 手机验证码登录
2. 微信扫码登录
请输入选项 (1/2):
```

**后续运行**：程序会自动复用浏览器会话，无需重新登录 🆕

> **注意**：DrissionPage 会自动管理浏览器会话和登录状态，无需手动管理 cookies 文件。

## 📝 配置说明

编辑 `config.py` 可以自定义以下配置：

```python
# 浏览器配置
HEADLESS = False  # 无头模式（服务器设置为 True）

# 登录配置 🆕
AUTO_DETECT_LOGIN = True  # 自动检测登录状态
SAVE_QRCODE_IN_HEADLESS = True  # 无头模式下保存二维码
QRCODE_FILE = 'qrcode.png'  # 二维码保存路径

# 休息时间配置（秒）
MIN_SLEEP_TIME = 240  # 最小休息时间（4分钟）
MAX_SLEEP_TIME = 360  # 最大休息时间（6分钟）

# 超时配置
RESPONSE_TIMEOUT = 120  # 响应超时时间（秒）

# 日志配置
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR
```

## 🖥️ Ubuntu 服务器部署

详细部署步骤请参考 [DEPLOYMENT.md](DEPLOYMENT.md)

### 快速部署

```bash
# 1. 安装依赖
sudo apt install python3 python3-pip chromium-browser xvfb -y
pip3 install DrissionPage

# 2. 上传文件到服务器
scp -r kimi/ user@server:/path/to/

# 3. 首次登录（本地完成）
python kimi_automation.py  # 完成登录，生成 cookies

# 4. 上传 cookies 到服务器
scp kimi_cookies.json user@server:/path/to/kimi/

# 5. 服务器后台运行
nohup python3 kimi_automation.py > output.log 2>&1 &
```

## 📊 数据格式

每次对话的数据保存为 JSON 格式：

```json
{
  "timestamp": "2025-01-01T12:00:00",
  "prompt": "请介绍一下人工智能的发展历史",
  "packets_count": 15,
  "packets": [
    {
      "url": "https://www.kimi.com/api/chat/...",
      "method": "POST",
      "timestamp": "2025-01-01T12:00:01",
      "request_headers": {...},
      "response_headers": {...},
      "response_body": "...",
      "status_code": 200
    },
    ...
  ]
}
```

## 🔧 核心功能说明

### 1. 登录模块

- **手机验证码登录**：程序暂停，等待用户手动输入验证码
- **微信扫码登录**：程序暂停，等待用户扫码
- **Cookie 持久化**：登录成功后自动保存，下次运行直接使用

### 2. 网络监听

使用 DrissionPage 的 `listen` 功能监听网络请求：

```python
# 启动监听
tab.listen.start('api/chat')

# 捕获数据包
packet = tab.listen.wait()
```

### 3. 流式数据捕获

程序会持续监听并捕获所有流式响应数据包，直到：

- 检测到 `[DONE]` 标记
- 检测到 `finish_reason` 字段
- 超时（默认 120 秒）

### 4. 智能休息

每次对话完成后，随机休息 4-6 分钟：

```python
sleep_time = random.randint(240, 360)
time.sleep(sleep_time)
```

## 📋 使用示例

### 示例 1：基本使用

```python
from kimi_automation import KimiAutomation

# 创建实例
automation = KimiAutomation(headless=False)

# 定义 prompts
prompts = [
    "什么是人工智能？",
    "机器学习的基本原理是什么？"
]

# 运行自动化
automation.run_automation(prompts)
```

### 示例 2：从文件加载 Prompts

```python
from kimi_automation import KimiAutomation, load_prompts_from_file

# 从文件加载
prompts = load_prompts_from_file('prompts.txt')

# 运行
automation = KimiAutomation(headless=False)
automation.run_automation(prompts)
```

### 示例 3：服务器无头模式

```python
# 设置无头模式
automation = KimiAutomation(headless=True)
automation.run_automation(prompts)
```

## 🐛 故障排查

### 1. 浏览器无法启动

```bash
# 检查 Chromium 是否安装
which chromium-browser

# 手动设置浏览器路径
from DrissionPage import ChromiumOptions
ChromiumOptions().set_browser_path('/usr/bin/chromium-browser').save()
```

### 2. 登录失败

- 检查网络连接
- 确认手机号或微信可用
- 查看日志文件 `kimi_automation.log`

### 3. 未捕获到数据

**⚠️ 重要更新**: Kimi 的 API 端点已更新！

**实际 API 端点**: `/apiv2/kimi.gateway.chat.v1.ChatService/Chat`

**监听关键词**: 代码已更新为 `'ChatService/Chat'`

**排查步骤**:
1. 检查日志中是否有 "网络监听已启动，监听关键词: ChatService/Chat"
2. 查看日志中的网络请求
3. 增加 `RESPONSE_TIMEOUT` 时间
4. 如果仍无法捕获，尝试使用更通用的关键词 `'apiv2'`

### 4. Cookies 失效

- 删除 `kimi_cookies.json`
- 重新运行程序并登录

## 📈 监控和日志

### 查看实时日志

```bash
tail -f kimi_automation.log
```

### 查看数据文件

```bash
ls -lh kimi_data/
```

### 检查进程状态

```bash
ps aux | grep kimi_automation
```

## ⚠️ 注意事项

1. **首次运行**：必须在有图形界面的环境中完成首次登录
2. **Cookie 有效期**：通常 7-30 天，过期需重新登录
3. **频率限制**：建议每次对话间隔 4-6 分钟，避免触发限制
4. **数据备份**：定期备份 `kimi_data/` 目录
5. **隐私保护**：妥善保管 `kimi_cookies.json` 文件

## 🔒 安全建议

```bash
# 限制 cookies 文件权限
chmod 600 kimi_cookies.json

# 限制程序执行权限
chmod 700 kimi_automation.py

# 定期更新依赖
pip install --upgrade DrissionPage
```

## 📚 技术栈

- **DrissionPage**: 网页自动化框架
- **Python 3.8+**: 编程语言
- **Chromium**: 浏览器引擎
- **Xvfb**: 虚拟显示（Ubuntu 无头环境）

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 📞 支持

如有问题，请查看：

1. [DEPLOYMENT.md](DEPLOYMENT.md) - 详细部署文档
2. `kimi_automation.log` - 运行日志
3. GitHub Issues - 提交问题

---

**注意**：本工具仅供学习和研究使用，请遵守 Kimi 的服务条款和使用规范。

