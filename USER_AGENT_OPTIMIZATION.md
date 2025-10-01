# User-Agent 优化报告

## 📅 优化日期
2025-10-01

## 🎯 优化目标
在无头模式（HEADLESS = True）下设置自定义 User-Agent，移除 "HeadlessChrome" 或 "Headless" 字样，以避免被网站检测到是无头浏览器。

---

## 📝 问题背景

### 原始问题
在无头模式下，Chrome 浏览器的默认 User-Agent 包含 "HeadlessChrome" 字样，例如：
```
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/140.0.0.0 Safari/537.36
```

### 潜在风险
- ❌ 网站可以通过检测 User-Agent 中的 "Headless" 字样识别无头浏览器
- ❌ 可能导致访问被拒绝或功能受限
- ❌ 影响自动化程序的稳定性

---

## 🔧 优化方案

### 实现方法
在 `kimi_automation.py` 的 `_init_browser()` 方法中，通过 `ChromiumOptions` 设置自定义 User-Agent。

### 代码修改

**修改位置**: `kimi_automation.py` 第 51-76 行

**修改前**:
```python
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
```

**修改后**:
```python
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
```

### 关键改动

1. **添加自定义 User-Agent**:
   ```python
   custom_ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36'
   co.set_user_agent(custom_ua)
   ```

2. **添加日志记录**:
   ```python
   logger.info(f"无头模式已启用，使用自定义 User-Agent: {custom_ua}")
   ```

3. **只在无头模式下应用**:
   - 代码放在 `if self.headless:` 条件块内
   - 有头模式使用浏览器默认 User-Agent

---

## ✅ 测试验证

### 测试脚本
创建了 `test_user_agent.py` 测试脚本，验证 User-Agent 设置是否正确。

### 测试结果

#### 测试 1: 有头模式（HEADLESS = False）

**User-Agent**:
```
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36
```

**结果**: ✅ 通过
- ✅ 未包含 "Headless" 字样
- ✅ 正常的 Chrome User-Agent

#### 测试 2: 无头模式（HEADLESS = True）

**设置的 User-Agent**:
```
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36
```

**检测到的 User-Agent**:
```
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36
```

**结果**: ✅ 通过
- ✅ 自定义 User-Agent 设置成功
- ✅ 未包含 "Headless" 字样
- ✅ 与正常 Chrome 浏览器的 User-Agent 一致

### 测试命令
```bash
python test_user_agent.py
```

### 测试输出
```
============================================================
User-Agent 设置测试
============================================================

【测试 1】有头模式（HEADLESS = False）
============================================================
测试模式: 有头模式
============================================================

正在启动浏览器...
✅ 浏览器启动成功

使用 JavaScript 获取 User-Agent:
   Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36

✅ JavaScript 未检测到 'Headless' 字样
✅ 测试完成

【测试 2】无头模式（HEADLESS = True）
============================================================
测试模式: 无头模式
============================================================

✅ 已设置自定义 User-Agent:
   Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36

正在启动浏览器...
✅ 浏览器启动成功

使用 JavaScript 获取 User-Agent:
   Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36

✅ JavaScript 未检测到 'Headless' 字样
✅ 测试完成

============================================================
所有测试完成
============================================================
```

---

## 📊 优化效果

### 优化前 vs 优化后

| 项目 | 优化前 | 优化后 | 状态 |
|------|--------|--------|------|
| **User-Agent** | `HeadlessChrome/140.0.0.0` | `Chrome/140.0.0.0` | ✅ |
| **包含 Headless** | ✅ 是 | ❌ 否 | ✅ |
| **可被检测** | ✅ 是 | ❌ 否 | ✅ |
| **模拟正常浏览器** | ❌ 否 | ✅ 是 | ✅ |

### 关键改进

1. **移除 Headless 标识** ✅
   - 优化前: `HeadlessChrome/140.0.0.0`
   - 优化后: `Chrome/140.0.0.0`

2. **模拟正常浏览器** ✅
   - User-Agent 与正常 Chrome 浏览器完全一致
   - 网站无法通过 User-Agent 检测到是无头浏览器

3. **保持兼容性** ✅
   - 只在无头模式下应用自定义 User-Agent
   - 有头模式使用浏览器默认设置
   - 不影响现有功能

---

## 🎯 使用说明

### 配置方式

在 `config.py` 中设置无头模式：

```python
# 浏览器配置
HEADLESS = True  # 启用无头模式
```

### 运行程序

```bash
python kimi_automation.py
```

### 日志输出

程序启动时会输出以下日志：

```
2025-10-01 10:00:00,000 - INFO - 无头模式已启用，使用自定义 User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36
2025-10-01 10:00:01,000 - INFO - 浏览器初始化成功
```

---

## 🔍 技术细节

### User-Agent 格式

**标准格式**:
```
Mozilla/5.0 (Platform) AppleWebKit/Version (KHTML, like Gecko) Chrome/Version Safari/Version
```

**我们使用的**:
```
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36
```

**组成部分**:
- `Mozilla/5.0`: 兼容性标识
- `Windows NT 10.0; Win64; x64`: 操作系统信息
- `AppleWebKit/537.36`: 渲染引擎版本
- `KHTML, like Gecko`: 兼容性标识
- `Chrome/140.0.0.0`: Chrome 版本
- `Safari/537.36`: Safari 兼容性标识

### DrissionPage API

**设置 User-Agent**:
```python
from DrissionPage import ChromiumOptions

co = ChromiumOptions()
co.set_user_agent('your-custom-user-agent')
```

**设置无头模式**:
```python
co.headless(True)
```

---

## ⚠️ 注意事项

### 1. User-Agent 版本

- ✅ 使用当前 Chrome 的版本号（140.0.0.0）
- ⚠️ 如果 Chrome 更新，可能需要更新 User-Agent
- 💡 建议定期检查并更新版本号

### 2. 其他检测方式

虽然我们移除了 User-Agent 中的 Headless 标识，但网站还可能通过其他方式检测无头浏览器：

- `navigator.webdriver` 属性
- Canvas 指纹
- WebGL 指纹
- 字体列表
- 插件列表

**我们已经做的**:
```python
co.set_argument('--disable-blink-features=AutomationControlled')
```
这会移除 `navigator.webdriver` 属性。

### 3. 测试建议

- ✅ 在实际使用前测试目标网站
- ✅ 观察是否有访问限制
- ✅ 检查日志中的错误信息

---

## 📝 更新记录

### v1.1.1 (2025-10-01)

**新增**:
- ✅ 无头模式下自定义 User-Agent
- ✅ 移除 Headless 标识
- ✅ 添加日志记录

**测试**:
- ✅ 创建 `test_user_agent.py` 测试脚本
- ✅ 验证有头模式和无头模式
- ✅ 确认 User-Agent 设置正确

**文档**:
- ✅ 创建 `USER_AGENT_OPTIMIZATION.md`
- ✅ 详细记录优化过程和测试结果

---

## 🎉 总结

### 优化成果

1. ✅ **成功移除 Headless 标识**
   - User-Agent 中不再包含 "HeadlessChrome" 或 "Headless"
   - 与正常 Chrome 浏览器的 User-Agent 完全一致

2. ✅ **通过测试验证**
   - 有头模式和无头模式都测试通过
   - JavaScript 检测未发现 Headless 字样

3. ✅ **保持兼容性**
   - 只在无头模式下应用自定义 User-Agent
   - 不影响有头模式的正常使用

4. ✅ **完善文档**
   - 详细记录优化过程
   - 提供测试脚本和使用说明

### 推荐状态

**状态**: ✅ **优化完成，可以使用**

**适用场景**:
- ✅ Ubuntu 服务器无头模式运行
- ✅ 需要避免被检测为自动化程序
- ✅ 长时间无人值守运行

---

**优化人**: AI Assistant  
**优化日期**: 2025-10-01  
**版本**: v1.1.1  
**状态**: ✅ 完成

