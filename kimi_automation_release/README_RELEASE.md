# Kimi 自动化交互程序 - 发布版本

## 📦 版本信息

**版本**: v1.1.0  
**发布日期**: 2025-10-01  
**状态**: ✅ 生产就绪

---

## 🎯 简介

这是 Kimi 自动化交互程序的发布版本，包含运行程序所需的所有核心文件。

基于 DrissionPage 开发，支持自动登录、批量发送 prompt、捕获流式响应数据，可在 Windows、Linux、macOS 上运行。

---

## 📁 文件清单

本文件夹包含以下文件：

| 文件 | 说明 | 必需 |
|------|------|------|
| `kimi_automation.py` | 主程序 | ✅ |
| `config.py` | 配置文件 | ✅ |
| `prompts.txt` | Prompt 列表 | ✅ |
| `requirements.txt` | Python 依赖 | ✅ |
| `README.md` | 完整项目说明 | 📖 |
| `QUICK_START.md` | 快速开始指南 | 📖 |
| `DEPLOYMENT.md` | 部署文档 | 📖 |
| `README_RELEASE.md` | 本文件 | 📖 |

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Prompt

编辑 `prompts.txt`，每行一个 prompt：

```
请介绍一下人工智能的发展历史
什么是机器学习？
深度学习和传统机器学习有什么区别？
```

### 3. 运行程序

```bash
python kimi_automation.py
```

### 4. 完成登录

首次运行时，按提示选择登录方式：
- 选项 1: 手机验证码登录
- 选项 2: 微信扫码登录

登录成功后，程序会自动开始处理 prompt 列表。

### 5. 查看数据

程序会自动创建 `kimi_data/` 目录，保存每次对话的数据：

```
kimi_data/
├── conversation_20250101_120000.json
├── conversation_20250101_120530.json
└── ...
```

---

## ⚙️ 配置说明

编辑 `config.py` 可以自定义配置：

```python
# 浏览器配置
HEADLESS = False  # 无头模式（服务器设置为 True）

# 登录配置
AUTO_DETECT_LOGIN = True  # 自动检测登录状态
SAVE_QRCODE_IN_HEADLESS = True  # 无头模式下保存二维码

# 休息时间配置（秒）
MIN_SLEEP_TIME = 240  # 最小休息时间（4分钟）
MAX_SLEEP_TIME = 360  # 最大休息时间（6分钟）

# 超时配置
RESPONSE_TIMEOUT = 120  # 响应超时时间（秒）

# 日志配置
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR
```

---

## 📚 文档说明

### 新手入门
- **QUICK_START.md** - 快速开始指南，5 分钟上手

### 完整文档
- **README.md** - 完整的项目说明，包含所有功能介绍
- **DEPLOYMENT.md** - Ubuntu 服务器部署指南

### 推荐阅读顺序
1. 先阅读 `QUICK_START.md` 快速上手
2. 遇到问题查看 `README.md` 的故障排查部分
3. 需要部署到服务器时查看 `DEPLOYMENT.md`

---

## 🎯 核心功能

- ✅ **智能登录**: 自动检测登录状态，已登录时跳过登录流程
- ✅ **会话持久化**: 利用 DrissionPage 自动管理浏览器会话
- ✅ **多种登录方式**: 支持手机验证码和微信扫码
- ✅ **批量处理**: 自动处理 prompt 列表中的所有 prompt
- ✅ **流式数据捕获**: 捕获完整的 gRPC-Web 流式响应
- ✅ **智能休息**: 每次对话后随机休息 4-6 分钟
- ✅ **无人值守**: 支持在服务器上后台运行
- ✅ **完整日志**: 详细记录运行过程

---

## 💡 使用场景

### 场景 1: 本地开发测试
```bash
# 1. 修改配置
HEADLESS = False  # 有头模式，方便观察

# 2. 运行程序
python kimi_automation.py

# 3. 完成登录
# 按提示选择登录方式

# 4. 观察运行
# 可以看到浏览器自动操作
```

### 场景 2: 服务器无人值守
```bash
# 1. 修改配置
HEADLESS = True  # 无头模式

# 2. 后台运行
nohup python kimi_automation.py > output.log 2>&1 &

# 3. 查看日志
tail -f kimi_automation.log
```

### 场景 3: 定时任务
```bash
# 添加到 crontab
0 2 * * * cd /path/to/kimi_automation_release && python kimi_automation.py
```

---

## 🔧 系统要求

### 最低要求
- **Python**: 3.8+
- **内存**: 512 MB
- **磁盘**: 100 MB

### 推荐配置
- **Python**: 3.10+
- **内存**: 1 GB
- **磁盘**: 1 GB

### 支持的操作系统
- ✅ Windows 10/11
- ✅ Ubuntu 18.04+
- ✅ macOS 10.14+
- ✅ 其他 Linux 发行版

---

## 📊 运行时文件

程序运行时会自动创建以下文件和目录：

```
kimi_automation_release/
├── kimi_data/              # 数据目录（自动创建）
│   ├── conversation_*.json # 对话数据
│   └── ...
├── kimi_automation.log     # 运行日志（自动创建）
└── qrcode.png              # 二维码图片（无头模式，自动创建）
```

**注意**: 这些文件会自动生成，无需手动创建。

---

## ⚠️ 注意事项

### 1. 首次运行
- 必须完成登录才能使用
- 建议在有图形界面的环境中完成首次登录
- 登录成功后，后续运行无需重新登录

### 2. 登录状态
- DrissionPage 会自动保存浏览器会话
- 登录状态会持久化，程序重启后仍然有效
- 如果登录过期，程序会自动提示重新登录

### 3. 数据安全
- 浏览器配置文件包含登录信息，请妥善保管
- 不要在公共环境中运行程序
- 建议定期备份 `kimi_data/` 目录

### 4. 网络要求
- 需要稳定的网络连接
- 建议使用有线网络或稳定的 Wi-Fi
- 避免使用代理或 VPN（可能导致登录失败）

---

## 🐛 故障排查

### 问题 1: 无法启动浏览器
**错误**: `Chromium not found`

**解决方案**:
```bash
# 安装 Chromium
# Ubuntu
sudo apt install chromium-browser

# macOS
brew install chromium
```

### 问题 2: 登录失败
**错误**: 无法找到登录按钮

**解决方案**:
1. 检查网络连接
2. 清除浏览器缓存
3. 尝试另一种登录方式

### 问题 3: 无法捕获数据
**错误**: 未捕获到数据包

**解决方案**:
1. 检查日志中的网络监听信息
2. 确认 API 端点是否变化
3. 查看 `kimi_automation.log` 了解详细错误

### 问题 4: 程序卡住
**现象**: 程序长时间无响应

**解决方案**:
1. 检查是否在等待登录
2. 检查网络连接是否正常
3. 查看日志了解当前状态
4. 如果确实卡住，可以 Ctrl+C 终止并重新运行

---

## 📞 获取帮助

### 查看日志
```bash
# 实时查看日志
tail -f kimi_automation.log

# 查看最近 100 行
tail -n 100 kimi_automation.log
```

### 调试模式
```python
# 在 config.py 中设置
LOG_LEVEL = 'DEBUG'  # 输出详细日志
```

### 文档资源
- `README.md` - 完整项目说明
- `QUICK_START.md` - 快速开始指南
- `DEPLOYMENT.md` - 部署文档

---

## 🎉 开始使用

现在你已经了解了所有必要的信息，可以开始使用了！

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行程序
python kimi_automation.py

# 3. 享受自动化！
```

---

## 📝 版本历史

### v1.1.0 (2025-10-01)
- ✅ 优化登录逻辑，支持智能登录检测
- ✅ 移除手动 cookie 管理，使用浏览器会话持久化
- ✅ 支持无头模式保存二维码
- ✅ 完善文档和测试

### v1.0.0 (2025-01-01)
- ✅ 初始版本发布
- ✅ 支持自动登录和批量处理
- ✅ 支持流式数据捕获

---

**祝使用愉快！** 🚀

