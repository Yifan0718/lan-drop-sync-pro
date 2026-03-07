# LAN Drop Sync Pro v1.0.0

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)

**局域网文件/文本双向传输工具**

单端部署，跨端访问 | 无需安装，即开即用

</div>

---

## TL;DR - 快速开始

### 方式一：EXE 版本（推荐 Windows 用户）

📥 **下载地址**: https://github.com/Yifan0718/lan-drop-sync-pro/releases/tag/v1.0.0

> 由于 EXE 文件较大（约 112MB），请从上方 GitHub Release 页面下载最新版本。

### 方式二：源码版本（所有平台）

```bash
cd source
pip install -r requirements.txt
python main.py
```

---

## 目录说明

| 目录 | 说明 | 适用平台 |
|------|------|----------|
| `exe/` | 独立可执行文件，无需 Python 环境 | Windows 10/11 |
| `source/` | 完整源代码，需要 Python 3.10+ | Windows/macOS/Linux |

---

## 功能特性

- **双向实时传输**: WebSocket 文本实时同步，300ms 防抖
- **文件双向传输**: 拖拽上传、Web 端上传，自动保存
- **文件夹上传**: 支持文件夹拖拽，自动压缩为 ZIP
- **大文件支持**: 1MB 分块 IO，轻松传输 GB 级文件
- **文件预览**: 图片、PDF 等文件在线预览
- **历史版本**: Git-like 文本版本追踪
- **设备管理**: 实时显示已连接设备
- **国际化**: 中英文界面切换
- **纯局域网**: 无需外网，断网环境完全可用

---

## 使用方法

### 1. 启动服务

**EXE 版本：**
- 双击 `exe/LANDropSyncPro.exe`
- 点击界面中的"启动服务"按钮

**源码版本：**
```bash
cd source
python main.py          # GUI 模式
python main.py --headless  # 无头模式
```

### 2. 访问服务

启动服务后，有两种方式访问：

1. **扫描二维码**：使用手机扫描界面显示的二维码
2. **手动输入地址**：在浏览器中输入显示的地址（如 `http://192.168.1.100:8000`）

### 3. 开始传输

- **文本同步**：在 Web 页面或 GUI 中输入文本，自动同步
- **文件上传**：拖拽文件到 Web 页面或点击上传按钮
- **文件下载**：在 GUI 中右键文件选择下载

---

## 文档

| 文档 | 说明 |
|------|------|
| [快速开始指南](source/QUICKSTART.md) | 详细的安装和使用教程 |
| [架构文档](source/ARCHITECTURE.md) | 系统架构和技术细节 |
| [EXE 说明](exe/README.txt) | EXE 版本使用说明 |

---

## 系统要求

### EXE 版本
- Windows 10 或更高版本
- 网络连接（局域网）

### 源码版本
- Python 3.10 或更高版本
- Windows / macOS / Linux

---

## 许可证

MIT License

---

## 问题反馈

如有问题或建议，请提交 Issue。
