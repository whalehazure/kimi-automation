# Kimi 自动化程序 - Ubuntu 部署文档

## 系统要求

- Ubuntu 18.04 或更高版本
- Python 3.8 或更高版本
- 至少 2GB 可用内存
- 稳定的网络连接

## 一、安装依赖

### 1. 更新系统

```bash
sudo apt update
sudo apt upgrade -y
```

### 2. 安装 Python 和 pip

```bash
sudo apt install python3 python3-pip -y
```

### 3. 安装 Chromium 浏览器

```bash
sudo apt install chromium-browser -y
```

### 4. 安装虚拟显示（用于无头模式）

```bash
sudo apt install xvfb -y
```

### 5. 安装 Python 依赖

```bash
pip3 install DrissionPage
```

## 二、配置程序

### 1. 上传文件

将以下文件上传到服务器：

```
kimi_automation.py    # 主程序
config.py             # 配置文件
prompts.txt           # Prompt 列表
requirements.txt      # Python 依赖
```

### 2. 修改配置

编辑 `config.py`，设置无头模式：

```python
HEADLESS = True  # 服务器环境使用无头模式
```

### 3. 设置浏览器路径（如果需要）

如果 DrissionPage 无法自动找到浏览器，需要手动设置：

```python
from DrissionPage import ChromiumOptions

# 查找 Chromium 路径
# which chromium-browser

# 设置路径
path = '/usr/bin/chromium-browser'
ChromiumOptions().set_browser_path(path).save()
```

## 三、首次运行（登录）

### 1. 本地运行登录

**重要**：首次运行需要在有图形界面的环境中完成登录，以保存 cookies。

在本地 Windows/Mac 上运行：

```bash
python kimi_automation.py
```

按提示完成登录（手机验证码或微信扫码），程序会自动保存 cookies 到 `kimi_cookies.json`。

### 2. 上传 cookies 到服务器

将生成的 `kimi_cookies.json` 文件上传到服务器的程序目录。

## 四、服务器运行

### 方式 1：直接运行（前台）

```bash
python3 kimi_automation.py
```

### 方式 2：后台运行（推荐）

使用 `nohup` 在后台运行：

```bash
nohup python3 kimi_automation.py > output.log 2>&1 &
```

查看进程：

```bash
ps aux | grep kimi_automation
```

停止进程：

```bash
kill <PID>
```

### 方式 3：使用 screen（推荐）

安装 screen：

```bash
sudo apt install screen -y
```

创建新会话：

```bash
screen -S kimi
```

运行程序：

```bash
python3 kimi_automation.py
```

分离会话（保持程序运行）：

按 `Ctrl+A`，然后按 `D`

重新连接会话：

```bash
screen -r kimi
```

查看所有会话：

```bash
screen -ls
```

### 方式 4：使用 systemd 服务（最推荐）

创建服务文件：

```bash
sudo nano /etc/systemd/system/kimi-automation.service
```

添加以下内容：

```ini
[Unit]
Description=Kimi Automation Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/your/project
ExecStart=/usr/bin/python3 /path/to/your/project/kimi_automation.py
Restart=on-failure
RestartSec=10
StandardOutput=append:/path/to/your/project/service.log
StandardError=append:/path/to/your/project/service_error.log

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl start kimi-automation
sudo systemctl enable kimi-automation  # 开机自启
```

管理服务：

```bash
sudo systemctl status kimi-automation   # 查看状态
sudo systemctl stop kimi-automation     # 停止服务
sudo systemctl restart kimi-automation  # 重启服务
sudo systemctl disable kimi-automation  # 禁用开机自启
```

查看日志：

```bash
sudo journalctl -u kimi-automation -f
```

## 五、使用虚拟显示（Xvfb）

如果需要在无图形界面的服务器上运行浏览器：

### 1. 启动 Xvfb

```bash
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99
```

### 2. 运行程序

```bash
python3 kimi_automation.py
```

### 3. 自动启动 Xvfb

创建启动脚本 `start_with_xvfb.sh`：

```bash
#!/bin/bash
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99
sleep 2
python3 /path/to/kimi_automation.py
```

赋予执行权限：

```bash
chmod +x start_with_xvfb.sh
```

## 六、监控和日志

### 1. 查看实时日志

```bash
tail -f kimi_automation.log
```

### 2. 查看数据目录

```bash
ls -lh kimi_data/
```

### 3. 检查 cookies 是否有效

如果程序频繁要求登录，说明 cookies 已失效，需要重新登录。

## 七、定时任务（可选）

使用 cron 定时运行：

```bash
crontab -e
```

添加定时任务（每天凌晨 2 点运行）：

```
0 2 * * * cd /path/to/project && /usr/bin/python3 kimi_automation.py >> cron.log 2>&1
```

## 八、故障排查

### 1. 浏览器无法启动

```bash
# 检查 Chromium 是否安装
which chromium-browser

# 测试 Chromium
chromium-browser --version
```

### 2. 权限问题

```bash
# 赋予执行权限
chmod +x kimi_automation.py

# 检查文件所有权
ls -l
```

### 3. 网络问题

```bash
# 测试网络连接
ping www.kimi.com

# 检查防火墙
sudo ufw status
```

### 4. 内存不足

```bash
# 查看内存使用
free -h

# 查看进程内存
ps aux --sort=-%mem | head
```

### 5. 查看详细错误日志

```bash
# 查看完整日志
cat kimi_automation.log

# 查看最后 100 行
tail -n 100 kimi_automation.log
```

## 九、安全建议

1. **保护 cookies 文件**：
   ```bash
   chmod 600 kimi_cookies.json
   ```

2. **定期更新依赖**：
   ```bash
   pip3 install --upgrade DrissionPage
   ```

3. **备份数据**：
   ```bash
   tar -czf kimi_data_backup.tar.gz kimi_data/
   ```

4. **限制访问权限**：
   ```bash
   chmod 700 kimi_automation.py
   ```

## 十、性能优化

1. **减少日志输出**：修改 `config.py` 中的 `LOG_LEVEL = 'WARNING'`

2. **清理旧数据**：
   ```bash
   find kimi_data/ -name "*.json" -mtime +30 -delete
   ```

3. **监控资源使用**：
   ```bash
   htop
   ```

## 十一、常见问题

### Q: 如何更新 prompt 列表？

A: 编辑 `prompts.txt` 文件，每行一个 prompt。

### Q: 如何修改休息时间？

A: 编辑 `config.py`，修改 `MIN_SLEEP_TIME` 和 `MAX_SLEEP_TIME`。

### Q: 如何在多台服务器上运行？

A: 复制整个项目目录，包括 `kimi_cookies.json`，到其他服务器即可。

### Q: cookies 多久会过期？

A: 通常 7-30 天，过期后需要重新登录。

## 十二、联系支持

如遇到问题，请检查：

1. 日志文件 `kimi_automation.log`
2. 系统日志 `journalctl -xe`
3. 网络连接状态
4. 浏览器版本兼容性

