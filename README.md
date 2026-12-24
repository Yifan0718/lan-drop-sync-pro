# LAN Drop Sync Pro v1.0.0

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![Tests](https://img.shields.io/badge/tests-1235%20passed-brightgreen.svg)

**局域网文件/文本双向传输工具**

单端部署，跨端访问 | 无需安装，即开即用

</div>

---

## TL;DR

**功能概述**： 一个 Python 桌面应用，在电脑上启动后，手机/平板通过浏览器访问，实现文本实时同步、文件双向传输。

**部署流程**：
```
方式一（Windows 用户）: 从 Release 页面下载 EXE → 双击运行
方式二（所有平台）: pip install -r requirements.txt -> python main.py
```

📥 **EXE 下载地址**: https://github.com/Yifan0718/lan-drop-sync-pro/releases/tag/v1.0.0

---

## 目录结构

```
lan_drop_sync_pro_release/
├── README.md              # 本文档
├── exe/
│   └── README.txt         # EXE 使用说明（EXE 文件从 Release 页面下载）
└── source/
    ├── main.py             # 程序入口
    ├── requirements.txt    # Python 依赖
    ├── pytest.ini          # 测试配置
    ├── app/                # 应用代码
    │   ├── core/           # 核心模块（配置、文件处理、网络、文本历史）
    │   ├── gui/            # GUI 模块（PyQt6）
    │   │   ├── controllers/  # MVC 控制器
    │   │   └── views/       # MVC 视图
    │   ├── server/         # FastAPI 服务器
    │   └── static/         # Web 静态资源
    └── tests/              # 测试套件（51 个测试文件，1235 个测试用例）
```

---

## 系统架构

### 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| **后端** | FastAPI + Uvicorn | 高性能异步 Web 框架 |
| **前端** | HTML5 + CSS3 + JavaScript | 纯原生，无框架依赖 |
| **通信** | WebSocket | 实时双向通信 |
| **GUI** | PyQt6 | 跨平台桌面界面 |
| **打包** | PyInstaller | 生成独立 EXE |

### 架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        LAN Drop Sync Pro                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐        │
│  │   PyQt6     │    │  FastAPI    │    │  WebSocket  │        │
│  │  GUI 桌面   │◄──►│  服务器     │◄──►│   实时通信   │        │
│  └─────────────┘    └─────────────┘    └─────────────┘        │
│         │                  │                   │                │
│         │                  │                   │                │
│         ▼                  ▼                   ▼                │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │                    Web 浏览器客户端                      │  │
│  │  (手机/平板/电脑通过浏览器访问 http://IP:PORT)          │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 核心模块

#### 1. Core 层 (`app/core/`)

| 模块 | 文件 | 功能 |
|------|------|------|
| 配置管理 | `config.py` | JSON 配置持久化，支持默认值 |
| 文件处理 | `file_handler.py` | 文件 CRUD、分块 IO、大文件支持 |
| 网络工具 | `network.py` | IP 获取、端口检测、二维码生成 |
| 文本历史 | `text_history.py` | Git-like 版本追踪，最多 100 条 |

#### 2. Server 层 (`app/server/`)

| 模块 | 文件 | 功能 |
|------|------|------|
| 应用工厂 | `app.py` | FastAPI 应用创建、生命周期管理 |
| 路由处理 | `routes.py` | REST API + WebSocket 端点 |
| 连接管理 | `websocket_manager.py` | 设备连接状态、广播消息 |
| 常量定义 | `constants.py` | 默认端口、缓冲区大小等 |

#### 3. GUI 层 (`app/gui/`)

采用 MVC 架构：

| 模块 | 目录 | 功能 |
|------|------|------|
| 控制器 | `controllers/` | 业务逻辑（服务器、文本、文件） |
| 视图 | `views/` | UI 组件（控制面板、文本面板、文件面板、设备面板） |

#### 4. Static 层 (`app/static/`)

| 文件 | 功能 |
|------|------|
| `index.html` | Web 客户端主页面 |
| `app.js` | 前端逻辑（WebSocket、文件上传、文本同步） |
| `style.css` | 响应式样式 |
| `jszip.min.js` | ZIP 压缩库（文件夹上传） |

---

## 功能特性

### 1. 文本实时同步

- **技术**: WebSocket 双向通信
- **防抖**: 300ms 防抖，避免频繁更新
- **历史**: 自动保存版本，支持回滚

### 2. 文件传输

- **上传**: 拖拽上传、Web 端上传
- **下载**: GUI 右键下载
- **大文件**: 1MB 分块 IO，支持 GB 级文件
- **文件夹**: 自动压缩为 ZIP 上传

### 3. 设备管理

- **实时显示**: 已连接设备列表
- **心跳检测**: 30秒 超时断开
- **设备信息**: IP、User-Agent、连接时间

### 4. 文件预览

- **图片**: JPEG/PNG/GIF/WebP 在线预览
- **PDF**: 内嵌 PDF 查看器
- **文本**: 代码高亮显示

### 5. 多语言

- **支持语言**: 中文、英文
- **自动检测**: 根据系统语言切换

---

## 测试套件

项目包含完整的测试套件，确保代码质量：

### 测试统计

- **测试文件**: 51 个
- **测试用例**: 1235 个
- **覆盖率**: 核心功能 100% 覆盖

### 测试分类

| 类别 | 文件数 | 测试数 | 覆盖内容 |
|------|--------|--------|----------|
| **核心模块** | 8 | 180 | 配置、文件处理、网络、文本历史 |
| **服务器** | 10 | 350 | REST API、WebSocket、静态文件 |
| **GUI** | 6 | 200 | 控制器、视图 |
| **集成测试** | 5 | 150 | 端到端流程 |
| **边缘情况** | 12 | 255 | 错误处理、边界条件 |
| **高级测试** | 10 | 100 | 并发、网络、性能 |

### 运行测试

```bash
cd source
pip install -r requirements.txt
pip install pytest pytest-asyncio pytest-cov
python -m pytest --tb=short -q
```

---

## 部署指南

### 方式一：EXE 版本（Windows）

1. 从 Release 页面下载 `LANDropSyncPro.exe`
2. 双击运行
3. 点击"启动服务"
4. 使用手机扫描二维码访问

**注意**: 
- 首次运行可能需要允许防火墙访问
- 如遇"Windows 已保护你的电脑"提示，点击"更多信息"→"仍要运行"

### 方式二：源码版本（所有平台）

```bash
# 1. 安装 Python 3.10+
# Windows: winget install Python.Python.3.12
# macOS: brew install python@3.12
# Linux: sudo apt install python3.12

# 2. 克隆仓库
git clone https://github.com/Yifan0718/lan-drop-sync-pro.git
cd lan-drop-sync-pro/source

# 3. 安装依赖
pip install -r requirements.txt

# 4. 运行
python main.py           # GUI 模式
python main.py --headless  # 无头模式（仅服务）
```

---

## 命令行参数

```bash
LANDropSyncPro.exe [选项]

选项:
  --headless    无头模式（无GUI界面）
  --port PORT   指定端口号（默认8000）
  --debug       调试模式（详细日志）

示例:
  LANDropSyncPro.exe --headless --port 8080
  python main.py --debug
```

---

## 常见问题

**Q: 启动后无法访问？**
A: 检查防火墙设置，确保允许程序通过防火墙。

**Q: 手机无法连接？**
A: 确保手机和电脑在同一个 WiFi 网络下。

**Q: EXE 下载慢？**
A: EXE 文件约 112MB（包含 Python 运行时和所有依赖），请耐心等待。

**Q: 如何查看日志？**
A: 使用 `--debug` 参数启动，日志会输出到控制台。

---

## 文档

| 文档 | 说明 |
|------|------|
| [快速开始指南](source/QUICKSTART.md) | 详细的安装和使用教程 |
| [架构文档](source/ARCHITECTURE.md) | 系统架构和技术细节 |
| [EXE 说明](exe/README.txt) | EXE 版本使用说明 |

---

## 许可证

项目原创内容采用 [MITNC-1.0（No Claude）](LICENSE) 许可。除 Anthropic 及第 2 条列明的其他排除方外，用户可按协议使用、修改和分发原创内容，包括用于商业目的。再分发时须保留版权及许可声明，并延续第 2 条的限制。第三方组件沿用各自许可。

---

## 问题反馈

如有问题或建议，请提交 Issue（或直接联系liuyifan111111@gmail.com）。

---

## Code completed by GLM-5
