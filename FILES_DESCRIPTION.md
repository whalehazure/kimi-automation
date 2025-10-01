# 项目文件说明

## 📁 完整文件列表

### 🔥 核心程序文件（必需）

| 文件名 | 大小 | 说明 | 优先级 |
|--------|------|------|--------|
| `kimi_automation.py` | 17.9 KB | **主程序**（JSON 存储版本） | ⭐⭐⭐⭐⭐ |
| `config.py` | 1.0 KB | 配置文件 | ⭐⭐⭐⭐⭐ |
| `prompts.txt` | 478 B | Prompt 列表 | ⭐⭐⭐⭐⭐ |
| `requirements.txt` | 21 B | Python 依赖 | ⭐⭐⭐⭐⭐ |

### 🔧 扩展功能文件（可选）

| 文件名 | 大小 | 说明 | 优先级 |
|--------|------|------|--------|
| `kimi_automation_with_db.py` | 12.7 KB | 主程序（数据库版本） | ⭐⭐⭐ |
| `database.py` | 9.7 KB | SQLite 数据库模块 | ⭐⭐⭐ |

### 📚 文档文件

| 文件名 | 大小 | 说明 | 推荐阅读 |
|--------|------|------|----------|
| `README.md` | 7.1 KB | 项目说明文档 | ⭐⭐⭐⭐⭐ |
| `QUICK_START.md` | 5.2 KB | 快速开始指南 | ⭐⭐⭐⭐⭐ |
| `DEPLOYMENT.md` | 6.4 KB | Ubuntu 部署文档 | ⭐⭐⭐⭐ |
| `PROJECT_SUMMARY.md` | 9.2 KB | 项目完整总结 | ⭐⭐⭐ |
| `FILES_DESCRIPTION.md` | 本文件 | 文件说明 | ⭐⭐⭐ |
| `需求.md` | - | 原始需求文档 | ⭐⭐ |

### 🧪 测试和工具文件

| 文件名 | 大小 | 说明 | 用途 |
|--------|------|------|------|
| `test_environment.py` | 5.8 KB | 环境测试脚本 | 部署前测试 |
| `quick_test.py` | 5.6 KB | 快速测试脚本 | 功能测试 |
| `start_with_xvfb.sh` | 503 B | Xvfb 启动脚本 | Ubuntu 无头运行 |

### 📦 自动生成文件（运行时创建）

| 文件名 | 说明 | 何时生成 |
|--------|------|----------|
| `kimi_cookies.json` | 登录 cookies | 首次登录成功后 |
| `kimi_automation.log` | 运行日志 | 程序运行时 |
| `kimi_data/` | 数据目录 | 程序运行时 |
| `kimi_data.db` | SQLite 数据库 | 使用数据库版本时 |

---

## 📖 文件详细说明

### 1. kimi_automation.py（主程序）

**功能**：
- 自动登录（手机验证码/微信扫码）
- Cookie 管理
- 批量发送 prompt
- 捕获流式响应
- 保存数据到 JSON 文件

**使用**：
```bash
python kimi_automation.py
```

**适用场景**：
- 日常使用
- 数据量不大
- 需要直观查看数据

---

### 2. kimi_automation_with_db.py（数据库版本）

**功能**：
- 所有主程序功能
- 数据保存到 SQLite 数据库
- 支持 SQL 查询
- 数据统计分析

**使用**：
```bash
python kimi_automation_with_db.py
```

**适用场景**：
- 大量数据
- 需要查询和统计
- 长期运行

---

### 3. database.py（数据库模块）

**功能**：
- SQLite 数据库操作
- 对话数据存储
- 数据查询和统计
- 数据导出

**使用示例**：
```python
from database import KimiDatabase

with KimiDatabase() as db:
    stats = db.get_statistics()
    results = db.search_conversations('关键词')
    db.export_to_json('output_dir')
```

---

### 4. config.py（配置文件）

**配置项**：
- 浏览器设置（无头模式、路径）
- 超时时间
- 休息时间
- 日志级别
- 文件路径

**修改示例**：
```python
HEADLESS = True  # 服务器使用无头模式
MIN_SLEEP_TIME = 300  # 增加休息时间到 5 分钟
LOG_LEVEL = 'DEBUG'  # 详细日志
```

---

### 5. prompts.txt（Prompt 列表）

**格式**：每行一个 prompt

**示例**：
```
请介绍一下人工智能的发展历史
什么是机器学习？
深度学习有哪些应用？
```

**注意**：
- 使用 UTF-8 编码
- 每行一个问题
- 空行会被忽略

---

### 6. test_environment.py（环境测试）

**功能**：
- 检查 Python 版本
- 检查 DrissionPage 安装
- 检查浏览器
- 检查 Xvfb（Linux）
- 测试基本功能

**使用**：
```bash
python test_environment.py
```

**输出**：
- ✅ 通过
- ❌ 失败
- ⚠️ 警告

---

### 7. quick_test.py（快速测试）

**功能**：
- 测试导入
- 测试浏览器
- 测试 Kimi 访问
- 测试数据库

**使用**：
```bash
python quick_test.py
```

---

### 8. start_with_xvfb.sh（启动脚本）

**功能**：
- 启动 Xvfb 虚拟显示
- 运行主程序

**使用**：
```bash
chmod +x start_with_xvfb.sh
./start_with_xvfb.sh
```

**适用**：Ubuntu 无头环境

---

## 🎯 使用建议

### 新手入门

1. 阅读 `QUICK_START.md`
2. 运行 `test_environment.py`
3. 编辑 `prompts.txt`
4. 运行 `kimi_automation.py`

### 进阶使用

1. 阅读 `README.md`
2. 使用 `kimi_automation_with_db.py`
3. 学习 `database.py` 的使用
4. 自定义 `config.py`

### 服务器部署

1. 阅读 `DEPLOYMENT.md`
2. 运行 `test_environment.py`
3. 使用 `start_with_xvfb.sh`
4. 配置 systemd 服务

---

## 📊 文件依赖关系

```
kimi_automation.py
├── config.py
├── prompts.txt
└── DrissionPage

kimi_automation_with_db.py
├── config.py
├── prompts.txt
├── database.py
└── DrissionPage

database.py
└── sqlite3 (Python 内置)

test_environment.py
└── DrissionPage

quick_test.py
├── DrissionPage
└── database.py
```

---

## 🔄 数据流程

```
prompts.txt
    ↓
kimi_automation.py
    ↓
网络监听 → 捕获数据
    ↓
保存数据
    ├→ JSON 文件 (kimi_data/)
    └→ SQLite 数据库 (kimi_data.db)
```

---

## 📝 最小运行集

只需要这些文件即可运行：

```
kimi_automation.py
config.py
prompts.txt
requirements.txt
```

其他文件都是可选的扩展功能或文档。

---

## 🎓 学习路径

### 第 1 天：基础使用
- 阅读 `QUICK_START.md`
- 运行 `kimi_automation.py`
- 查看生成的数据

### 第 2 天：配置优化
- 学习 `config.py`
- 自定义 `prompts.txt`
- 调整休息时间

### 第 3 天：数据库版本
- 学习 `database.py`
- 使用 `kimi_automation_with_db.py`
- 查询和统计数据

### 第 4 天：服务器部署
- 阅读 `DEPLOYMENT.md`
- 配置 Ubuntu 环境
- 后台运行程序

---

## 💡 提示

1. **首次使用**：先阅读 `QUICK_START.md`
2. **遇到问题**：查看 `README.md` 的故障排查部分
3. **服务器部署**：参考 `DEPLOYMENT.md`
4. **深入了解**：阅读 `PROJECT_SUMMARY.md`

---

## 📞 获取帮助

按优先级查看文档：

1. `QUICK_START.md` - 快速开始
2. `README.md` - 完整说明
3. `DEPLOYMENT.md` - 部署指南
4. `PROJECT_SUMMARY.md` - 技术细节

---

**更新时间**：2025-01-01  
**项目版本**：1.0.0

