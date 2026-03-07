# LAN Drop & Sync Pro - 快速开始指南

## TL;DR - 三步启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动应用
python main.py

# 3. 访问服务
# 在浏览器中输入显示的地址（如 http://192.168.1.100:8000）
```

---

## 环境要求

- **Python**: 3.10 或更高版本
- **操作系统**: Windows / macOS / Linux
- **网络**: 局域网连接

---

## 安装步骤

### 1. 安装 Python

**Windows:**
- 从 [python.org](https://www.python.org/downloads/) 下载安装
- 或使用 winget: `winget install Python.Python.3.12`

**macOS:**
```bash
brew install python@3.12
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update && sudo apt install python3.12 python3-pip
```

### 2. 安装依赖

```bash
cd source
pip install -r requirements.txt
```

如果 pip 不可用，尝试：
```bash
python -m pip install -r requirements.txt
# 或
python3 -m pip install -r requirements.txt
```

### 3. 验证安装

```bash
python -c "import fastapi, uvicorn, PyQt6; print('所有依赖已安装')"
```

---

## 启动方式

### GUI 模式（推荐）

```bash
python main.py
```

启动后会显示图形界面，点击"启动服务"按钮开始。

### 无头模式（服务器/CI环境）

```bash
python main.py --headless
```

无头模式下服务自动启动，无 GUI 界面。

### 指定端口

```bash
python main.py --port 8080
```

### 调试模式

```bash
python main.py --debug
```

---

## 使用教程

### 1. 启动服务

1. 运行 `python main.py`
2. 在 GUI 界面中选择网卡和端口
3. 点击"启动服务"按钮
4. 等待服务启动成功提示

### 2. 连接设备

**方式一：扫描二维码**
- 使用手机扫描界面显示的二维码
- 自动跳转到 Web 页面

**方式二：手动输入地址**
- 在设备浏览器中输入显示的地址
- 如 `http://192.168.1.100:8000`

### 3. 文本同步

1. 在 Web 页面或 GUI 的文本框中输入内容
2. 内容会自动同步到所有连接的设备
3. 支持查看和恢复历史版本

### 4. 文件传输

**上传文件：**
- 在 Web 页面拖拽文件到上传区域
- 或点击"选择文件"按钮上传
- 支持文件夹上传（自动压缩为 ZIP）

**下载文件：**
- 在 GUI 的文件列表中右键点击文件
- 选择"打开所在目录"或"删除"

**预览文件：**
- 在 Web 页面点击文件名
- 支持图片、PDF 等格式预览

### 5. 设备管理

- GUI 界面显示所有已连接设备
- 显示设备类型、连接时间等信息

### 6. 停止服务

- 点击 GUI 界面的"停止服务"按钮
- 或直接关闭窗口

---

## 常见问题

### Q: 启动失败，提示端口被占用？

A: 更换端口或关闭占用端口的程序：
```bash
python main.py --port 8080
```

### Q: 手机无法访问？

A: 检查以下几点：
1. 手机和电脑在同一个局域网
2. 电脑防火墙允许端口访问
3. 使用正确的 IP 地址

### Q: 文件上传失败？

A: 可能原因：
1. 磁盘空间不足
2. 文件名包含特殊字符
3. 文件过大（需要调整服务器配置）

### Q: 如何修改下载目录？

A: 在 GUI 界面中点击"设置"按钮，修改下载路径。

### Q: 如何切换语言？

A: 在 GUI 界面中点击"设置"按钮，选择语言。

---

## 运行测试

```bash
# 运行所有测试
pytest tests/ -v

# 带覆盖率报告
pytest tests/ --cov=app --cov-report=html

# 无头环境运行
set QT_QPA_PLATFORM=offscreen && pytest tests/ -v
```

---

## 打包 EXE

如需自行打包 EXE 文件：

```bash
pip install pyinstaller
python build_script.py --clean
```

生成的 EXE 文件位于 `dist/` 目录。

---

## 获取帮助

- 查看 [架构文档](ARCHITECTURE.md) 了解技术细节
- 提交 Issue 反馈问题
