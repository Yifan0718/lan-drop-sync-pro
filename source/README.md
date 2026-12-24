# LAN Drop & Sync Pro

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-brightgreen.svg)
[![License: MITNC-1.0](https://img.shields.io/badge/license-MITNC--1.0-red.svg)](../LICENSE)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)

**局域网文件/文本双向传输工具**

单端部署，跨端访问 | 无需安装，即开即用

</div>

---

## 项目简介

LAN Drop & Sync Pro 是一个高效的局域网文件和文本双向传输工具，采用"单端部署、跨端访问"的极简 B/S 架构。

- **PC 端**：运行 PyQt6 GUI 应用程序
- **移动端/其他 PC**：通过浏览器直接访问，无需安装任何软件

### 核心优势

- **零配置启动**：一键启动服务，自动检测可用 IP 和端口
- **双向实时同步**：WebSocket 文本实时同步，300ms 防抖
- **大文件支持**：1MB 分块 IO，轻松传输 GB 级文件
- **文件夹上传**：支持文件夹拖拽上传，自动压缩为 ZIP
- **文件预览**：支持图片、PDF等文件的在线预览
- **历史版本**：Git-like 文本版本追踪，支持恢复历史版本
- **设备管理**：实时显示已连接设备列表
- **国际化支持**：中英文界面切换
- **纯局域网运行**：无需外网，断网环境完全可用
- **安全可靠**：仅局域网可访问，数据不经过公网

---

## 极速运行指南

### 环境要求

- Python 3.10 或更高版本
- Windows / macOS / Linux

### 安装依赖

```bash
cd lan_drop_sync_pro
pip install -r requirements.txt
```

### 启动应用

```bash
# GUI 模式（推荐）
python main.py

# 无头模式（仅启动服务，无 GUI）
python main.py --headless

# 指定端口
python main.py --port 8080

# 调试模式
python main.py --debug
```

### 访问服务

1. 启动应用后，在 GUI 中点击"启动服务"
2. 使用手机或其他设备扫描二维码
3. 或在浏览器中输入显示的地址（如 `http://192.168.1.100:8000`）

---

## 功能特性

### 文本同步

- **实时同步**：通过 WebSocket 实现毫秒级文本同步
- **防抖处理**：300ms 防抖，避免频繁更新
- **历史记录**：自动记录每次变更，支持查看和恢复
- **字符统计**：实时显示字符数

### 文件传输

- **拖拽上传**：支持文件和文件夹拖拽上传
- **文件夹压缩**：文件夹自动压缩为 ZIP 后上传
- **分块传输**：1MB 分块 IO，支持大文件
- **进度显示**：实时显示上传进度
- **文件预览**：支持图片、PDF 等文件在线预览
- **设备标识**：记录文件上传设备信息

### 设备管理

- **实时列表**：显示所有已连接设备
- **设备信息**：显示设备名称、类型、连接时间
- **设备类型**：支持 PC、手机、平板、浏览器等

### 国际化

- **多语言支持**：中文、英文界面切换
- **自动检测**：根据浏览器语言自动选择

---

## 自动化测试指南 (CI/CD 友好)

### 运行测试

```bash
# 在项目目录下运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/test_routes.py -v

# 带覆盖率报告
pytest tests/ --cov=app --cov-report=html
```

### Headless 环境测试

在无显示器的 CI/CD 环境中运行测试：

**Linux / macOS:**
```bash
export QT_QPA_PLATFORM=offscreen
pytest tests/ -v
```

**Windows CMD:**
```cmd
set QT_QPA_PLATFORM=offscreen && pytest tests/ -v
```

**Windows PowerShell:**
```powershell
$env:QT_QPA_PLATFORM="offscreen"
pytest tests/ -v
```

**或者一行命令（跨平台）:**
```bash
QT_QPA_PLATFORM=offscreen pytest tests/ -v
```

### 测试覆盖的功能

| 功能 | 测试文件 | 测试用例 |
|------|----------|----------|
| IP 地址获取 | test_network.py | TestGetLocalIps |
| 端口可用性检测 | test_network.py | TestIsPortAvailable |
| 端口自动顺延 | test_port_fallback.py | TestFindAvailablePort |
| 文件分块上传 | test_file_handler.py | TestFileHandler |
| 文件安全检查 | test_file_handler.py | TestFileHandlerSecurity |
| 文件名清理 | test_filename_sanitization.py | TestFilenameSanitization |
| 原子文件操作 | test_atomic_file_operations.py | TestAtomicFileCreation |
| REST API 端点 | test_routes.py, test_routes_extended.py | TestFileRoutes, TestTextRoutes |
| WebSocket 连接 | test_websocket.py | TestWebSocketConnection |
| WebSocket 文本同步 | test_websocket.py | TestWebSocketTextSync |
| WebSocket 高级功能 | test_websocket_extended.py, test_websocket_additional.py | TestWebSocketExtended |
| 大文件传输 | test_routes.py | TestLargeFileUpload |
| 文件夹上传（ZIP压缩） | test_folder_upload.py | TestZipCreation, TestFolderCompression |
| 文件夹拖拽上传 | test_folder_upload.py | TestFolderUploadEdgeCases |
| 文本历史记录 | test_text_history.py, test_text_history_extended.py | TestTextHistoryManager |
| 历史记录API | test_history_routes.py | TestHistoryRoutes |
| 设备管理 | test_device_management.py | TestDeviceManagement |
| i18n翻译完整性 | test_i18n.py, test_i18n_extended.py | TestI18n |
| 配置管理 | test_config.py, test_config_extended.py | TestConfigManager |
| 并发处理 | test_concurrency.py | TestConcurrentWebSocketConnections |
| 错误处理 | test_error_handling.py | TestErrorHandling |
| 边缘情况 | test_edge_cases*.py | TestEdgeCases |
| GUI视图 | test_gui_views.py | TestGuiViews |
| 控制器 | test_server_controller.py, test_text_controller.py, test_file_controller.py | TestControllers |
| 应用容器 | test_app_container.py | TestAppContainer |
| 集成测试 | test_integration.py | TestIntegration |

---

## 架构设计说明

### 线程模型

```
┌─────────────────────────────────────────────────────────────┐
│                     主线程 (GUI线程)                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              PyQt6 MainWindow                        │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │Views: ControlPanel, TextPanel, FilePanel,   │    │   │
│  │  │       DevicePanel                           │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  │  ┌─────────────────────────────────────────────┐    │   │
│  │  │Controllers: ServerController, TextController│    │   │
│  │  │             FileController                  │    │   │
│  │  └─────────────────────────────────────────────┘    │   │
│  └─────────────────────────────────────────────────────┘   │
│                          ▲                                  │
│                          │ pyqtSignal                       │
│                          │                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              ServerThread (QThread)                  │   │
│  │  - 运行独立的 asyncio 事件循环                        │   │
│  │  - 托管 Uvicorn/FastAPI 服务                         │   │
│  └─────────────────────────────────────────────────────┘   │
│                          │                                  │
│                          ▼                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              FastAPI Application                     │   │
│  │  - REST API 端点                                     │   │
│  │  - WebSocket 端点                                    │   │
│  │  - 静态文件服务                                       │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 跨线程通信

1. **GUI → Server**: 通过 `ServerThread` 的公共方法（如 `stop()`）
2. **Server → GUI**: 通过 `pyqtSignal` 发射信号
   - `server_started(host, port)`
   - `server_stopped()`
   - `text_updated(text)`
   - `file_received(file_info)`
   - `client_connected(count)`
   - `client_disconnected(count)`

### WebSocket 同步机制

```
Web Client                    FastAPI Server                  GUI
    │                              │                           │
    │──── WebSocket Connect ─────>│                           │
    │<─── Initial Text ──────────│                           │
    │                              │                           │
    │──── Text Update ───────────>│                           │
    │                              │── pyqtSignal ───────────>│
    │                              │                           │
    │                              │<── User Edit ────────────│
    │<─── Broadcast Update ───────│                           │
```

---

## 打包指南

### 使用 PyInstaller 打包

```bash
# 安装打包依赖
pip install pyinstaller

# 标准打包
python build_script.py

# 清理后重新打包
python build_script.py --clean

# 调试模式打包（显示控制台）
python build_script.py --debug

# 打包前运行测试
python build_script.py --test
```

### 输出文件

| 平台 | 输出路径 |
|------|----------|
| Windows | `dist/LANDropSyncPro.exe` |
| macOS | `dist/LANDropSyncPro` |
| Linux | `dist/LANDropSyncPro` |

---

## 部署指南

### Windows 部署

1. **安装 Python 3.10+**
   - 从 [python.org](https://www.python.org/downloads/) 下载安装
   - 或使用 `winget install Python.Python.3.12`

2. **克隆并安装**
   ```cmd
   git clone https://github.com/yourusername/lan_drop_sync_pro.git
   cd lan_drop_sync_pro
   pip install -r requirements.txt
   ```

3. **运行**
   ```cmd
   python main.py
   ```

4. **打包为 EXE（可选）**
   ```cmd
   pip install pyinstaller
   python build_script.py
   ```

### macOS 部署

1. **安装 Python 3.10+**
   ```bash
   brew install python@3.12
   ```

2. **克隆并安装**
   ```bash
   git clone https://github.com/yourusername/lan_drop_sync_pro.git
   cd lan_drop_sync_pro
   pip3 install -r requirements.txt
   ```

3. **运行**
   ```bash
   python3 main.py
   ```

### Linux 部署

1. **安装 Python 3.10+**
   ```bash
   # Ubuntu/Debian
   sudo apt update && sudo apt install python3.12 python3-pip
   
   # Fedora/RHEL
   sudo dnf install python3.12 python3-pip
   ```

2. **克隆并安装**
   ```bash
   git clone https://github.com/yourusername/lan_drop_sync_pro.git
   cd lan_drop_sync_pro
   pip3 install -r requirements.txt
   ```

3. **运行**
   ```bash
   python3 main.py
   ```

### Docker 部署（可选）

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE 8000
CMD ["python", "main.py", "--headless", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t lan-drop-sync-pro .
docker run -p 8000:8000 -v /path/to/files:/app/files lan-drop-sync-pro
```

---

## API 端点参考

### 页面路由

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/` | 前端页面 |

### 配置API

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/config` | 获取当前配置 |

### 网络API

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/ips` | 获取本机 IP 列表 |

### 文本API

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/text` | 获取当前共享文本 |
| POST | `/api/text` | 更新共享文本 |
| GET | `/api/text/history` | 获取文本历史记录（支持分页和过滤） |
| GET | `/api/text/history/{entry_id}` | 获取单条历史记录详情 |
| POST | `/api/text/history/{entry_id}/restore` | 恢复到指定历史版本 |

### 文件API

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/files` | 获取文件列表 |
| POST | `/api/files/upload` | 上传文件（分块，支持设备标识） |
| GET | `/api/files/download/{filename}` | 下载文件（支持预览模式） |
| DELETE | `/api/files/{filename}` | 删除文件 |

### 设备API

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/devices` | 获取已连接设备列表 |
| GET | `/api/devices/my-id` | 获取客户端ID提示信息 |

### WebSocket端点

| 端点 | 说明 |
|------|------|
| WS `/ws/text` | 文本实时同步、设备信息注册、心跳检测 |

### 健康检查

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |

---

## 配置文件

配置文件位置: `~/.lan_drop_sync_pro/config.json`

```json
{
  "host": "0.0.0.0",
  "port": 8000,
  "selected_ip": "192.168.1.100",
  "download_dir": "/path/to/downloads",
  "last_text": "",
  "auto_start": false,
  "show_notifications": true,
  "window_geometry": null,
  "window_state": null,
  "files_metadata": {}
}
```

### 配置项说明

| 配置项 | 类型 | 说明 |
|--------|------|------|
| `host` | string | 服务器绑定地址 |
| `port` | int | 服务器端口 |
| `selected_ip` | string | 选中的IP地址 |
| `download_dir` | string | 文件下载目录 |
| `last_text` | string | 最后保存的文本 |
| `auto_start` | bool | 是否自动启动服务 |
| `show_notifications` | bool | 是否显示系统通知 |
| `window_geometry` | string | 窗口几何信息 |
| `window_state` | string | 窗口状态 |
| `files_metadata` | object | 文件元数据 |

---

## 常见问题

### Q: 端口被占用怎么办？
A: 程序会自动检测并尝试下一个可用端口（最多尝试100个端口）。

### Q: 无法访问服务？
A: 
1. 检查防火墙是否放行了对应端口
2. 确保设备在同一局域网内
3. 尝试使用 `0.0.0.0` 作为绑定地址

### Q: 大文件上传失败？
A: 程序使用1MB分块传输，理论上支持无限大小文件。如果失败，请检查：
1. 磁盘空间是否充足
2. 文件名是否包含特殊字符

### Q: 文件夹上传有什么限制？
A: 文件夹会自动压缩为ZIP后上传。超过500MB会显示警告提示。

### Q: 如何查看文本历史记录？
A: 在Web界面点击"历史"按钮，或在PC端查看历史记录面板。

---

## 许可证

项目原创内容采用 [MITNC-1.0（No Claude）](../LICENSE) 许可。除 Anthropic 及第 2 条列明的其他排除方外，用户可按协议使用、修改和分发原创内容，包括用于商业目的。再分发时须保留版权及许可声明，并延续第 2 条的限制。第三方组件沿用各自许可。

---

## 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的 Web 框架
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - 跨平台 GUI 框架
- [Uvicorn](https://www.uvicorn.org/) - ASGI 服务器
- [JSZip](https://stuk.github.io/jszip/) - JavaScript ZIP 库
