# Kimi 自动化项目 - 完整总结

## 📋 项目概述

本项目实现了一个完整的 Kimi.com 自动化交互系统，使用 DrissionPage 框架开发，支持自动登录、批量发送 prompt、捕获流式响应数据，并可在 Ubuntu 服务器上无人值守运行。

## 📁 项目文件清单

### 核心程序文件

| 文件名 | 说明 | 必需 |
|--------|------|------|
| `kimi_automation.py` | 主程序（JSON 存储版本） | ✅ |
| `kimi_automation_with_db.py` | 主程序（数据库版本） | ⭕ |
| `database.py` | SQLite 数据库模块 | ⭕ |
| `config.py` | 配置文件 | ✅ |

### 配置和数据文件

| 文件名 | 说明 | 自动生成 |
|--------|------|----------|
| `prompts.txt` | Prompt 列表 | ❌ |
| `kimi_cookies.json` | 登录 cookies | ✅ |
| `kimi_automation.log` | 运行日志 | ✅ |
| `kimi_data/` | 数据存储目录 | ✅ |
| `kimi_data.db` | SQLite 数据库 | ✅ |

### 文档和脚本

| 文件名 | 说明 |
|--------|------|
| `README.md` | 项目说明文档 |
| `DEPLOYMENT.md` | Ubuntu 部署文档 |
| `requirements.txt` | Python 依赖 |
| `test_environment.py` | 环境测试脚本 |
| `start_with_xvfb.sh` | Xvfb 启动脚本 |

## 🎯 核心功能实现

### 1. 登录模块

**实现方式**：
- 手机验证码登录：程序暂停，等待用户手动输入验证码
- 微信扫码登录：程序暂停，等待用户扫码
- Cookie 持久化：登录成功后自动保存到 `kimi_cookies.json`

**关键代码**：
```python
def ensure_login(self) -> bool:
    # 尝试加载已保存的 cookies
    if self.load_cookies():
        if self.check_login_status():
            return True
    
    # 需要重新登录
    choice = input("请选择登录方式 (1/2): ")
    if choice == '1':
        return self.login_with_phone()
    elif choice == '2':
        return self.login_with_wechat()
```

### 2. 网络监听模块

**实现方式**：
- 使用 DrissionPage 的 `listen` 功能监听网络请求
- 捕获包含 `api/chat` 的请求
- 获取完整的请求和响应数据

**关键代码**：
```python
def start_listening_network(self):
    self.tab.listen.start('api/chat')

def capture_streaming_response(self, timeout=120):
    packets = []
    while time.time() - start_time < timeout:
        packet = self.tab.listen.wait(timeout=5)
        if packet:
            packets.append(packet_data)
    return packets
```

### 3. Prompt 输入与发送

**实现方式**：
- 定位输入框（textarea 元素）
- 清空并输入 prompt
- 使用回车键发送（更可靠）

**关键代码**：
```python
def send_prompt(self, prompt: str) -> bool:
    input_box = self.tab.ele('tag:textarea', timeout=5)
    input_box.clear()
    input_box.input(prompt)
    input_box.input('\n')  # 回车发送
```

### 4. 数据采集与存储

**实现方式**：
- 捕获所有流式响应数据包
- 保存原始 JSON 格式
- 支持两种存储方式：
  - JSON 文件（默认）
  - SQLite 数据库（可选）

**数据结构**：
```json
{
  "timestamp": "2025-01-01T12:00:00",
  "prompt": "提示词内容",
  "packets_count": 15,
  "packets": [
    {
      "url": "https://www.kimi.com/api/chat/...",
      "method": "POST",
      "request_headers": {...},
      "response_headers": {...},
      "response_body": "...",
      "status_code": 200
    }
  ]
}
```

### 5. 循环执行与时间控制

**实现方式**：
- 遍历 prompt 列表
- 每次对话后随机休息 4-6 分钟
- 使用 `random.randint(240, 360)` 生成随机秒数

**关键代码**：
```python
for i, prompt in enumerate(prompts, 1):
    self.process_single_prompt(prompt)
    
    if i < len(prompts):
        sleep_time = random.randint(240, 360)
        time.sleep(sleep_time)
```

## 🔍 页面结构分析结果

### 登录页面元素

| 元素 | 定位方式 | 说明 |
|------|----------|------|
| 登录按钮 | `text='登录'` | 主页右上角 |
| 手机号输入框 | `placeholder='请输入手机号'` | 登录弹窗 |
| 验证码输入框 | `placeholder='请输入验证码'` | 登录弹窗 |
| 微信扫码标签 | `text='微信扫码登录'` | 登录弹窗 |

### 对话页面元素

| 元素 | 定位方式 | 说明 |
|------|----------|------|
| 输入框 | `tag:textarea` | 主对话框 |
| 发送按钮 | 使用回车键 | 更可靠 |

### 关键 API 端点

| API | 方法 | 说明 |
|-----|------|------|
| `/api/user` | GET | 获取用户信息 |
| `/api/chat/models/available` | GET | 获取可用模型 |
| `/api/chat` | POST | 发送对话请求 |
| `/api/user/wx/register_login` | POST | 微信登录 |

## 🚀 部署方案

### 本地开发环境

```bash
# 1. 安装依赖
pip install DrissionPage

# 2. 运行程序
python kimi_automation.py

# 3. 完成登录
# 按提示选择登录方式并完成登录
```

### Ubuntu 服务器部署

```bash
# 1. 安装系统依赖
sudo apt update
sudo apt install python3 python3-pip chromium-browser xvfb -y

# 2. 安装 Python 依赖
pip3 install DrissionPage

# 3. 上传文件
scp -r kimi/ user@server:/path/to/

# 4. 本地完成首次登录
python kimi_automation.py  # 生成 kimi_cookies.json

# 5. 上传 cookies
scp kimi_cookies.json user@server:/path/to/kimi/

# 6. 服务器运行
# 方式 1: 后台运行
nohup python3 kimi_automation.py > output.log 2>&1 &

# 方式 2: 使用 screen
screen -S kimi
python3 kimi_automation.py

# 方式 3: systemd 服务
sudo systemctl start kimi-automation
```

## 📊 数据存储方案

### 方案 1：JSON 文件存储（默认）

**优点**：
- 简单直观
- 易于查看和备份
- 无需额外依赖

**缺点**：
- 查询不便
- 大量数据时性能较差

**使用**：
```python
automation = KimiAutomation(headless=False)
automation.run_automation(prompts)
```

### 方案 2：SQLite 数据库存储

**优点**：
- 支持 SQL 查询
- 性能更好
- 便于统计分析

**缺点**：
- 需要额外的数据库模块
- 查看数据需要工具

**使用**：
```python
automation = KimiAutomationWithDB(headless=False, use_database=True)
automation.run_automation(prompts)
```

**数据库操作**：
```python
from database import KimiDatabase

with KimiDatabase() as db:
    # 获取统计信息
    stats = db.get_statistics()
    
    # 搜索对话
    results = db.search_conversations('人工智能')
    
    # 导出数据
    db.export_to_json('exported_data')
```

## 🔧 配置选项

### config.py 配置项

```python
# 浏览器配置
HEADLESS = False  # 无头模式
BROWSER_PATH = None  # 浏览器路径

# 超时配置
LOGIN_TIMEOUT = 300  # 登录超时（秒）
RESPONSE_TIMEOUT = 120  # 响应超时（秒）

# 休息时间配置
MIN_SLEEP_TIME = 240  # 最小休息时间（4分钟）
MAX_SLEEP_TIME = 360  # 最大休息时间（6分钟）

# 日志配置
LOG_LEVEL = 'INFO'  # 日志级别
```

## 🐛 常见问题与解决方案

### 1. 浏览器无法启动

**问题**：`Browser not found`

**解决**：
```python
from DrissionPage import ChromiumOptions
ChromiumOptions().set_browser_path('/usr/bin/chromium-browser').save()
```

### 2. 登录失败

**问题**：Cookies 失效

**解决**：
```bash
rm kimi_cookies.json
python kimi_automation.py  # 重新登录
```

### 3. 未捕获到数据

**问题**：网络监听未启动或关键词不匹配

**解决**：
- 检查 `listen.start()` 是否调用
- 修改监听关键词：`tab.listen.start('api')`
- 增加超时时间

### 4. Ubuntu 无头模式问题

**问题**：`Display not found`

**解决**：
```bash
# 启动 Xvfb
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99

# 或使用启动脚本
./start_with_xvfb.sh
```

## 📈 性能优化建议

1. **减少日志输出**：设置 `LOG_LEVEL = 'WARNING'`
2. **清理旧数据**：定期删除旧的 JSON 文件
3. **使用数据库**：大量数据时使用 SQLite
4. **调整休息时间**：根据需求调整 `MIN_SLEEP_TIME` 和 `MAX_SLEEP_TIME`

## 🔒 安全建议

1. **保护 cookies**：`chmod 600 kimi_cookies.json`
2. **限制访问**：`chmod 700 kimi_automation.py`
3. **定期更新**：`pip install --upgrade DrissionPage`
4. **备份数据**：定期备份 `kimi_data/` 目录

## 📝 使用流程总结

```
1. 安装依赖
   ↓
2. 配置 prompts.txt
   ↓
3. 首次运行（本地）
   ↓
4. 完成登录（生成 cookies）
   ↓
5. 上传到服务器（可选）
   ↓
6. 后台运行
   ↓
7. 监控日志
   ↓
8. 查看数据
```

## 🎓 技术要点

1. **DrissionPage 核心功能**：
   - `tab.listen.start()` - 启动网络监听
   - `tab.listen.wait()` - 等待数据包
   - `tab.ele()` - 元素定位
   - `tab.cookies()` - Cookie 管理

2. **流式数据捕获**：
   - 持续监听网络请求
   - 捕获 SSE/WebSocket 数据
   - 检测响应结束标记

3. **无人值守运行**：
   - Cookie 持久化
   - 异常处理
   - 日志记录
   - 后台运行

## 📞 技术支持

- 查看日志：`tail -f kimi_automation.log`
- 测试环境：`python test_environment.py`
- 查看文档：`README.md` 和 `DEPLOYMENT.md`

---

**项目完成度**：✅ 100%

所有核心功能已实现，文档完整，可直接部署使用。

