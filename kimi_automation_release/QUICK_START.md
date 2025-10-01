# Kimi 自动化程序 - 快速开始指南

## 🚀 5 分钟快速上手

### 第一步：安装依赖

```bash
pip install DrissionPage
```

### 第二步：测试环境

```bash
python test_environment.py
```

如果所有检查通过，继续下一步。

### 第三步：配置 Prompts

编辑 `prompts.txt`，每行一个问题：

```
请介绍一下人工智能的发展历史
什么是机器学习？
深度学习有哪些应用？
```

### 第四步：运行程序

```bash
python kimi_automation.py
```

### 第五步：完成登录

程序会提示选择登录方式：

```
请选择登录方式：
1. 手机验证码登录
2. 微信扫码登录
请输入选项 (1/2):
```

选择后按提示完成登录，程序会自动保存登录状态。

### 第六步：自动运行

登录成功后，程序会自动：
1. 读取 prompts.txt 中的问题
2. 逐个发送到 Kimi
3. 捕获完整的流式响应
4. 保存数据到 `kimi_data/` 目录
5. 每次对话后休息 4-6 分钟
6. 处理完所有问题后自动退出

## 📊 查看结果

### 查看日志

```bash
tail -f kimi_automation.log
```

### 查看数据

```bash
ls -lh kimi_data/
cat kimi_data/conversation_20250101_120000.json
```

## 🖥️ Ubuntu 服务器部署

### 快速部署（3 步）

#### 1. 安装依赖

```bash
sudo apt update
sudo apt install python3 python3-pip chromium-browser xvfb -y
pip3 install DrissionPage
```

#### 2. 本地完成首次登录

在本地 Windows/Mac 上运行：

```bash
python kimi_automation.py
```

完成登录后，会生成 `kimi_cookies.json` 文件。

#### 3. 上传并运行

```bash
# 上传项目文件到服务器
scp -r kimi/ user@server:/home/user/

# SSH 登录服务器
ssh user@server

# 进入项目目录
cd kimi

# 后台运行
nohup python3 kimi_automation.py > output.log 2>&1 &

# 查看日志
tail -f kimi_automation.log
```

## 🔧 常用命令

### 查看运行状态

```bash
ps aux | grep kimi_automation
```

### 停止程序

```bash
kill <PID>
```

### 查看实时日志

```bash
tail -f kimi_automation.log
```

### 清理旧数据

```bash
find kimi_data/ -name "*.json" -mtime +30 -delete
```

## ⚙️ 配置选项

编辑 `config.py` 修改配置：

```python
# 无头模式（服务器使用）
HEADLESS = True

# 休息时间（秒）
MIN_SLEEP_TIME = 240  # 4 分钟
MAX_SLEEP_TIME = 360  # 6 分钟

# 响应超时（秒）
RESPONSE_TIMEOUT = 120
```

## 🐛 常见问题

### Q1: 浏览器无法启动

**A:** 手动设置浏览器路径

```python
from DrissionPage import ChromiumOptions
ChromiumOptions().set_browser_path('/usr/bin/chromium-browser').save()
```

### Q2: 登录失效

**A:** 删除 cookies 重新登录

```bash
rm kimi_cookies.json
python kimi_automation.py
```

### Q3: 未捕获到数据

**A:** 增加超时时间

编辑 `config.py`：
```python
RESPONSE_TIMEOUT = 180  # 增加到 3 分钟
```

### Q4: Ubuntu 无头模式报错

**A:** 使用 Xvfb

```bash
./start_with_xvfb.sh
```

## 📚 进阶使用

### 使用数据库版本

```bash
python kimi_automation_with_db.py
```

数据会保存到 SQLite 数据库，支持 SQL 查询。

### 查询数据库

```python
from database import KimiDatabase

with KimiDatabase() as db:
    # 获取统计
    stats = db.get_statistics()
    print(stats)
    
    # 搜索对话
    results = db.search_conversations('人工智能')
    for conv in results:
        print(conv['prompt'])
    
    # 导出数据
    db.export_to_json('exported_data')
```

### 定时运行

使用 cron 定时任务：

```bash
crontab -e
```

添加：
```
0 2 * * * cd /path/to/kimi && python3 kimi_automation.py >> cron.log 2>&1
```

每天凌晨 2 点自动运行。

### 使用 systemd 服务

```bash
# 创建服务文件
sudo nano /etc/systemd/system/kimi-automation.service
```

内容：
```ini
[Unit]
Description=Kimi Automation Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/kimi
ExecStart=/usr/bin/python3 kimi_automation.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl start kimi-automation
sudo systemctl enable kimi-automation  # 开机自启
```

## 📞 获取帮助

1. **查看完整文档**：`README.md`
2. **部署指南**：`DEPLOYMENT.md`
3. **项目总结**：`PROJECT_SUMMARY.md`
4. **测试环境**：`python test_environment.py`
5. **快速测试**：`python quick_test.py`

## ⚠️ 注意事项

1. **首次运行必须在有图形界面的环境中完成登录**
2. **Cookies 有效期约 7-30 天，过期需重新登录**
3. **建议每次对话间隔 4-6 分钟，避免触发限制**
4. **定期备份 `kimi_data/` 目录**
5. **妥善保管 `kimi_cookies.json` 文件**

## 🎯 使用流程图

```
开始
  ↓
安装依赖
  ↓
测试环境 ← 失败 → 修复问题
  ↓ 成功
配置 prompts.txt
  ↓
运行程序
  ↓
首次登录 → 生成 cookies
  ↓
自动处理 prompts
  ↓
保存数据
  ↓
完成
```

## 🎉 完成！

现在你已经可以使用 Kimi 自动化程序了！

如有问题，请查看详细文档或运行测试脚本。

---

**提示**：建议先在本地测试成功后，再部署到服务器。

