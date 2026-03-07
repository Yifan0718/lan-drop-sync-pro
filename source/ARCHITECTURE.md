# LAN Drop & Sync Pro - 架构设计文档

## 项目概述

LAN Drop & Sync Pro 是一个局域网文件/文本双向传输工具，采用"单端部署、跨端访问"的 B/S 架构。

### 核心特性

- **双向实时传输**: 通过 WebSocket 实现 PC 端与 Web 端的实时文本同步
- **文件双向传输**: 支持拖拽上传和 Web 端上传，自动保存到本地
- **文件夹上传**: 支持文件夹拖拽上传，自动压缩为 ZIP
- **文件预览**: 支持图片、PDF 等文件的在线预览
- **大文件支持**: 采用分块 IO，内存占用恒定
- **智能网络**: 多网卡选择、端口自动顺延
- **配置持久化**: 自动保存用户偏好设置
- **设备管理**: 显示已连接设备 UUID、类型和状态
- **历史记录**: Git-like 文本版本追踪，支持恢复历史版本
- **国际化支持**: 中英文界面切换
- **跨设备文件共享**: 文件上传时记录设备标识，支持多设备间文件共享

## 系统架构

```mermaid
graph TB
    subgraph PC端
        GUI[PyQt6 GUI]
        subgraph Views
            CP[ControlPanel]
            TP[TextPanel]
            FP[FilePanel]
            DP[DevicePanel]
        end
        subgraph Controllers
            SC[ServerController]
            TC[TextController]
            FC[FileController]
        end
        ST[ServerThread]
        WS[WebSocket Manager]
        FH[File Handler]
        CFG[Config Manager]
        TH[Text History Manager]
        Container[AppContainer]
    end
    
    subgraph FastAPI服务
        API[REST API]
        WSE[WebSocket Endpoint]
        STATIC[Static Files]
        Constants[MessageType/MessageSource]
    end
    
    subgraph Web端
        HTML[HTML5 Page]
        CSS[CSS3 Styles]
        JS[Vanilla JS + JSZip]
    end
    
    GUI --> Views
    GUI --> Controllers
    Controllers --> Container
    Container --> CFG
    Container --> FH
    Container --> TH
    Container --> WS
    Views --> Controllers
    ST --> API
    ST --> WSE
    API --> FH
    API --> CFG
    API --> TH
    WSE --> WS
    WS --> GUI
    WS --> TH
    TH --> CFG
    
    HTML --> API
    HTML --> WSE
    JS --> HTML
    CSS --> HTML
```

## 目录结构

```
lan_drop_sync_pro/
├── app/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                # 配置管理 - JSON持久化
│   │   ├── network.py               # 网络工具 - IP获取、端口检测
│   │   ├── file_handler.py          # 文件处理 - 分块读写、设备标识
│   │   └── text_history.py          # 文本历史 - 版本追踪、恢复
│   ├── server/
│   │   ├── __init__.py
│   │   ├── app.py                   # FastAPI 应用工厂
│   │   ├── routes.py                # REST API 路由
│   │   ├── websocket_manager.py     # WebSocket 连接管理、客户端信息
│   │   └── constants.py             # 消息类型常量定义
│   ├── gui/
│   │   ├── __init__.py
│   │   ├── main_window.py           # PyQt6 主窗口
│   │   ├── server_thread.py         # Uvicorn 服务线程
│   │   ├── i18n.py                  # 国际化翻译字典
│   │   ├── constants.py             # GUI 常量定义
│   │   ├── dialogs.py               # 对话框组件
│   │   ├── file_table_model.py      # 文件表格数据模型
│   │   ├── container.py             # 依赖注入容器
│   │   ├── controllers/             # MVC 控制器层
│   │   │   ├── __init__.py
│   │   │   ├── server_controller.py # 服务器生命周期控制
│   │   │   ├── text_controller.py   # 文本同步控制
│   │   │   └── file_controller.py   # 文件操作控制
│   │   └── views/                   # MVC 视图层
│   │       ├── __init__.py
│   │       ├── control_panel.py     # 服务器控制面板
│   │       ├── text_panel.py        # 文本编辑面板
│   │       ├── file_panel.py        # 文件列表面板
│   │       └── device_panel.py      # 设备列表面板
│   └── static/
│       ├── index.html               # Web 前端页面
│       ├── style.css                # 样式文件
│       ├── app.js                   # 前端交互逻辑
│       └── jszip.min.js             # JSZip 库（文件夹压缩）
├── tests/
│   ├── __init__.py
│   ├── conftest.py                  # pytest 配置和 fixtures
│   ├── test_network.py              # 网络模块测试
│   ├── test_network_advanced.py     # 网络高级测试
│   ├── test_routes.py               # API 端点测试
│   ├── test_routes_extended.py      # API 扩展测试
│   ├── test_more_routes.py          # 更多路由测试
│   ├── test_websocket.py            # WebSocket 测试
│   ├── test_websocket_extended.py   # WebSocket 扩展测试
│   ├── test_websocket_additional.py # WebSocket 附加测试
│   ├── test_more_websocket.py       # 更多 WebSocket 测试
│   ├── test_file_handler.py         # 文件处理测试
│   ├── test_file_handler_extended.py# 文件处理扩展测试
│   ├── test_file_handler_advanced.py# 文件处理高级测试
│   ├── test_file_sync.py            # 文件同步测试
│   ├── test_folder_upload.py        # 文件夹上传测试
│   ├── test_filename_sanitization.py# 文件名清理测试
│   ├── test_atomic_file_operations.py# 原子文件操作测试
│   ├── test_text_history.py         # 文本历史测试
│   ├── test_text_history_extended.py# 文本历史扩展测试
│   ├── test_history_routes.py       # 历史记录路由测试
│   ├── test_device_management.py    # 设备管理测试
│   ├── test_config.py               # 配置管理测试
│   ├── test_config_extended.py      # 配置扩展测试
│   ├── test_i18n.py                 # 国际化测试
│   ├── test_i18n_extended.py        # 国际化扩展测试
│   ├── test_concurrency.py          # 并发测试
│   ├── test_error_handling.py       # 错误处理测试
│   ├── test_port_fallback.py        # 端口回退测试
│   ├── test_server_controller.py    # 服务器控制器测试
│   ├── test_text_controller.py      # 文本控制器测试
│   ├── test_file_controller.py      # 文件控制器测试
│   ├── test_gui_views.py            # GUI 视图测试
│   ├── test_app_container.py        # 应用容器测试
│   ├── test_imports.py              # 导入测试
│   ├── test_integration.py          # 集成测试
│   ├── test_static_files.py         # 静态文件测试
│   ├── test_upload_progress.py      # 上传进度测试
│   ├── test_core_components.py      # 核心组件测试
│   ├── test_more_core.py            # 更多核心测试
│   └── test_edge_cases*.py          # 边缘情况测试
├── main.py                          # 应用入口点
├── requirements.txt                 # Python 依赖
├── build_script.py                  # PyInstaller 打包脚本
├── pytest.ini                       # pytest 配置
├── ARCHITECTURE.md                  # 架构文档（本文件）
└── README.md                        # 项目文档
```

## 模块详细设计

### 1. 核心模块 (app/core/)

#### config.py - 配置管理器

```python
class ConfigManager:
    """配置持久化管理器"""
    - DEFAULT_CONFIG: 类变量，默认配置
    - config_path: Path 对象，配置文件路径
    - config: dict，当前配置
    
    + __init__(self, config_path: Path | None = None)
    + load(self) -> dict: 加载配置
    + save(self) -> None: 保存配置
    + get(self, key: str, default=None) -> Any: 获取配置项
    + set(self, key: str, value: Any, save: bool = True) -> None: 设置配置项
    + update(self, values: dict, save: bool = True) -> None: 批量更新配置
    + get_all(self) -> dict: 获取所有配置
    + reset(self, save: bool = True) -> None: 重置为默认配置
    + get_download_dir(self) -> Path: 获取下载目录
    + set_download_dir(self, path: str) -> None: 设置下载目录
```

#### network.py - 网络工具

```python
def get_local_ips() -> list[str]:
    """获取本机所有可用 IPv4 地址"""
    
def is_port_available(host: str, port: int) -> bool:
    """检查端口是否可用"""
    
def find_available_port(host: str, start_port: int, max_attempts: int = 100) -> int:
    """从起始端口开始寻找可用端口"""

def _is_private_ip(ip: str) -> bool:
    """判断是否为私有 IP 地址"""
```

#### file_handler.py - 文件处理

```python
class FileHandler:
    """文件分块处理管理器"""
    - save_dir: Path，保存目录
    - files_metadata: dict，文件元数据（含设备标识）
    - config_manager: ConfigManager，配置管理器
    - CHUNK_SIZE: int = 1024 * 1024  # 1MB
    
    + __init__(self, save_dir: Path, config_manager: ConfigManager | None = None)
    + get_files_list(self) -> list[dict]: 获取文件列表（含上传设备信息）
    + save_file_chunked(self, filename: str, file_obj: UploadFile, 
                        uploaded_by: str | None = None, 
                        device_name: str | None = None) -> Path: 分块保存文件
    + delete_file(self, filename: str) -> bool: 删除文件
    + get_file_path(self, filename: str) -> Path | None: 获取文件路径
    + file_exists(self, filename: str) -> bool: 检查文件是否存在
    + clear_all(self) -> int: 清空所有文件
    + get_unique_filename_atomic(self, filename: str) -> tuple[int, str]: 原子获取唯一文件名
    
    # 文件名清理
    - _sanitize_filename(self, filename: str) -> str: 清洗文件名
    - WINDOWS_RESERVED_NAMES: set[str]  # Windows 保留名称
```

#### text_history.py - 文本历史管理器

```python
@dataclass
class TextHistoryEntry:
    """文本历史记录条目"""
    - id: str                    # 记录唯一ID
    - timestamp: float           # 时间戳
    - client_id: str             # 操作者客户端ID
    - device_name: str           # 设备名称
    - device_type: str           # 设备类型 (pc, phone, tablet, browser)
    - operation: str             # 操作类型 (create, update, clear)
    - old_text: str              # 变更前完整文本
    - new_text: str              # 变更后完整文本
    - diff_summary: str          # 变更摘要
    
    + to_dict(self) -> dict: 转换为字典
    + from_dict(cls, data: dict) -> TextHistoryEntry: 从字典创建

class TextHistoryManager:
    """文本历史记录管理器"""
    - _entries: list[TextHistoryEntry]
    - _max_entries: int          # 最大记录数（默认100）
    - _history_file: Path        # 历史文件路径
    
    + add_entry(self, client_id: str, device_name: str, device_type: str,
                operation: str, old_text: str, new_text: str) -> TextHistoryEntry
    + get_entries(self, limit: int = 50, offset: int = 0, 
                  client_id: str | None = None, operation: str | None = None) -> list[TextHistoryEntry]
    + get_entry(self, entry_id: str) -> TextHistoryEntry | None
    + restore_entry(self, entry_id: str) -> str | None  # 返回恢复的文本
    + get_total_count(self, client_id: str | None = None, operation: str | None = None) -> int
    + to_api_response(self, entries: list[TextHistoryEntry]) -> list[dict]
    + clear_old_entries(self) -> None  # 清理超出限制的旧记录

# 全局单例
_text_history_manager: TextHistoryManager | None = None

def get_text_history_manager() -> TextHistoryManager: 获取全局实例
def reset_text_history_manager() -> None: 重置全局实例（测试用）
```

### 2. 服务端模块 (app/server/)

#### constants.py - 消息类型常量

```python
class MessageType(str, Enum):
    """WebSocket 消息类型枚举"""
    TEXT_UPDATE = "text_update"           # 文本同步
    FILE_LIST_UPDATE = "file_list_update" # 文件列表更新
    DEVICE_LIST_UPDATE = "device_list_update"  # 设备列表更新
    NOTIFICATION = "notification"         # 通知消息
    CLIENT_INFO = "client_info"           # 客户端信息注册
    PING = "ping"                         # 心跳检测
    PONG = "pong"                         # 心跳响应

class MessageSource(str, Enum):
    """WebSocket 消息来源枚举"""
    SERVER = "server"
    WEB = "web"
    PC_GUI = "pc_gui"
    RESTORE = "restore"
    INIT = "init"
```

#### websocket_manager.py - WebSocket 管理

```python
@dataclass
class ClientInfo:
    """客户端信息"""
    - client_id: str             # 客户端唯一ID
    - device_name: str           # 设备名称
    - device_type: str           # 设备类型 (pc, phone, tablet, browser)
    - connected_at: float        # 连接时间戳
    - websocket: WebSocket       # WebSocket连接对象
    
    + to_dict(self, include_ws: bool = False) -> dict
    + get_display_info(self) -> dict: 获取显示信息

class WebSocketManager:
    """WebSocket 连接管理器"""
    - _connections: set[WebSocket]         # 活跃连接集合
    - _client_info: dict[WebSocket, ClientInfo]  # 客户端信息映射
    - _lock: asyncio.Lock                  # 异步锁
    - _on_get_old_text: Callable           # 获取旧文本回调
    - _on_text_received: Callable          # 文本接收回调
    - _on_client_connected: Callable       # 客户端连接回调
    - _on_client_disconnected: Callable    # 客户端断开回调
    - _on_file_received: Callable          # 文件接收回调
    
    + connect(self, websocket: WebSocket, client_id: str | None = None,
              device_name: str = "Unknown", device_type: str = "browser") -> None
    + disconnect(self, websocket: WebSocket) -> None
    + update_client_info(self, websocket: WebSocket, client_id: str,
                         device_name: str, device_type: str) -> None
    + get_all_clients(self) -> list[dict]: 获取所有客户端信息
    + broadcast(self, message: dict, exclude: WebSocket | None = None) -> None: 广播消息
    + send_text_update(self, text: str, sender_id: str | None = None, 
                       source: str = "web") -> None
    + send_file_update(self, files: list) -> None
    + send_device_list_update(self) -> None: 广播设备列表更新
    + set_callbacks(...) -> None: 设置事件回调

# 全局单例
_websocket_manager: WebSocketManager | None = None

def get_websocket_manager() -> WebSocketManager: 获取全局实例
def reset_websocket_manager() -> None: 重置全局实例
```

#### routes.py - API 路由

```python
# ============ 页面路由 ============
GET  /                            # 返回前端页面

# ============ 配置API ============
GET  /api/config                  # 获取当前配置

# ============ 网络API ============
GET  /api/ips                     # 获取可用 IP 列表

# ============ 文本API ============
GET  /api/text                    # 获取当前文本
POST /api/text                    # 更新文本

# ============ 历史记录API ============
GET  /api/text/history            # 获取文本历史记录（支持分页和过滤）
GET  /api/text/history/{entry_id} # 获取历史详情
POST /api/text/history/{entry_id}/restore  # 恢复历史版本

# ============ 设备API ============
GET  /api/devices                 # 获取已连接设备列表
GET  /api/devices/my-id           # 获取客户端ID提示

# ============ 文件API ============
GET  /api/files                   # 获取文件列表
POST /api/files/upload            # 上传文件（分块，含设备标识）
GET  /api/files/download/{filename}  # 下载文件（支持预览模式）
DELETE /api/files/{filename}      # 删除文件

# ============ WebSocket端点 ============
WS   /ws/text                     # 文本实时同步、设备信息注册
```

#### app.py - FastAPI 应用工厂

```python
def create_app(config: ConfigManager, file_handler: FileHandler) -> FastAPI:
    """创建 FastAPI 应用实例"""
    - 配置依赖注入
    - 挂载静态文件
    - 注册路由
    - 配置 CORS
    - 设置生命周期管理

def set_callbacks(
    on_text_received: Callable[[str], None] | None = None,
    on_file_received: Callable[[dict], None] | None = None,
    on_client_connected: Callable[[int], None] | None = None,
    on_client_disconnected: Callable[[int], None] | None = None,
    on_get_old_text: Callable[[], str] | None = None,
) -> None:
    """设置全局回调函数"""

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
```

### 3. GUI 模块 (app/gui/)

#### container.py - 依赖注入容器

```python
class AppContainer:
    """应用容器 - 管理所有单例的生命周期"""
    - _config: ConfigManager
    - _file_handler: FileHandler
    - _text_history_manager: TextHistoryManager | None
    - _websocket_manager: WebSocketManager | None
    
    + __init__(self, config: ConfigManager, file_handler: FileHandler, ...)
    + config -> ConfigManager
    + file_handler -> FileHandler
    + text_history_manager -> TextHistoryManager
    + websocket_manager -> WebSocketManager
    + set_text_history_manager(manager) -> None
    + set_websocket_manager(manager) -> None
    + reset() -> None

# 全局容器实例
_container: AppContainer | None = None

def get_container() -> AppContainer: 获取全局容器
def init_container(...) -> AppContainer: 初始化容器
def reset_container() -> None: 重置容器
```

#### controllers/ - 控制器层

```python
class ServerController(QObject):
    """服务器生命周期控制器"""
    Signals:
        - server_started(str, int)
        - server_stopped()
        - server_error(str)
        - port_changed(int)
        - client_connected(int)
        - client_disconnected(int)
    
    + start(host: str, port: int) -> None
    + stop() -> None
    + is_running() -> bool
    + get_actual_port() -> int
    + get_actual_host() -> str

class TextController(QObject):
    """文本同步控制器"""
    Signals:
        - text_updated(str)
        - text_cleared()
    
    + set_text(text: str) -> None
    + get_text() -> str
    + clear_text() -> None

class FileController(QObject):
    """文件操作控制器"""
    Signals:
        - file_list_updated(list)
        - file_received(dict)
    
    + refresh_file_list() -> None
    + get_file_list() -> list[dict]
    + delete_file(filename: str) -> bool
```

#### views/ - 视图层

```python
class ControlPanel(QWidget):
    """控制面板视图"""
    Signals:
        - start_server_requested(str, int)
        - stop_server_requested()
        - ip_changed(str)
    
    + update_server_status(running: bool) -> None
    + update_url(url: str) -> None
    + update_qrcode(qrcode: QPixmap) -> None

class TextPanel(QWidget):
    """文本编辑面板"""
    Signals:
        - text_changed(str)
        - clear_requested()
        - copy_requested()
    
    + set_text(text: str) -> None
    + get_text() -> str

class FilePanel(QWidget):
    """文件列表面板"""
    Signals:
        - refresh_requested()
        - delete_requested(str)
        - download_requested(str)
    
    + update_file_list(files: list) -> None

class DevicePanel(QWidget):
    """设备列表面板"""
    + update_devices(devices: list) -> None
    + get_selected_device() -> dict | None
```

#### main_window.py - 主窗口

```python
class MainWindow(QMainWindow):
    """主窗口"""
    Signals:
        - text_updated(str): 文本更新信号
        - file_list_updated(list): 文件列表更新信号
        - start_server_requested(str, int): 启动服务请求
        - stop_server_requested(): 停止服务请求
    
    Slots:
        - on_server_started(str, int): 服务启动成功
        - on_server_stopped(): 服务已停止
        - on_server_error(str): 服务错误
        - on_file_received(dict): 收到新文件
        - on_text_from_web(str): 来自 Web 的文本更新
        - on_client_connected(int): 客户端连接
        - on_client_disconnected(int): 客户端断开
    
    Methods:
        - _refresh_device_list(): 刷新设备列表
        - _update_server_status(): 更新服务器状态
```

#### server_thread.py - 服务线程

```python
class ServerThread(QThread):
    """Uvicorn 服务线程"""
    Signals:
        - server_started(str, int): 服务启动成功
        - server_stopped(): 服务已停止
        - server_error(str): 服务错误
        - port_changed(int): 端口变化
        - file_received(dict): 收到文件
        - text_updated(str): 文本更新
        - client_connected(int): 客户端连接
        - client_disconnected(int): 客户端断开
    
    Methods:
        - run(): 线程入口
        - stop(): 优雅停止服务
        - set_host_port(host: str, port: int): 设置监听地址
        - get_actual_port() -> int: 获取实际端口
        - get_actual_host() -> str: 获取实际主机
```

#### i18n.py - 国际化

```python
TRANSLATIONS: dict[str, dict[str, str]] = {
    "zh": {
        "server_control": "服务器控制",
        "start_server": "启动服务",
        # ... 中文翻译
    },
    "en": {
        "server_control": "Server Control",
        "start_server": "Start Server",
        # ... English translations
    }
}

def tr(key: str, lang: str = "zh") -> str:
    """翻译函数"""
```

### 4. 前端模块 (app/static/)

#### index.html - 页面结构

- 响应式布局，适配移动端和桌面端
- 语言切换按钮
- 连接状态指示器
- 文本同步区域（textarea）
- 历史记录按钮
- 文件上传区域（input type=file + 拖拽 + 文件夹上传）
- 文件列表显示（含上传设备标识）
- 设备列表区域
- 历史记录模态框
- 历史详情模态框

#### style.css - 样式

- 现代化 UI 设计
- 移动端友好的触摸交互
- 拖拽区域视觉反馈
- 设备列表样式
- 历史记录样式
- 模态框样式
- 进度条样式
- 响应式媒体查询

#### app.js - 交互逻辑

```javascript
// 配置常量
const CONFIG = {
    DEBOUNCE_DELAY: 300,        // 文本防抖延迟（毫秒）
    RECONNECT_DELAY: 3000,      // WebSocket 重连延迟
    HEARTBEAT_INTERVAL: 30000,  // 心跳间隔
    NOTIFICATION_DURATION: 3000, // 通知显示时长
    SIZE_WARNING_THRESHOLD: 500 * 1024 * 1024,  // 大小警告阈值（500MB）
    PROGRESS_SIZE_THRESHOLD: 20 * 1024 * 1024,  // 显示进度条阈值（20MB）
    MAX_RETRY_COUNT: 3          // 最大重试次数
};

// 消息类型常量
const MessageType = {
    TEXT_UPDATE, FILE_LIST_UPDATE, DEVICE_LIST_UPDATE,
    NOTIFICATION, CLIENT_INFO, PING, PONG
};

// 状态管理
const state = {
    ws: WebSocket,
    isConnected: boolean,
    clientId: string,
    deviceName: string,
    deviceType: string,
    devices: array,
    historyEntries: array,
    selectedHistoryEntry: object,
    currentLang: string
};

// WebSocket 管理
function connectWebSocket()
function sendClientInfo()
function handleWsMessage(event)
function startHeartbeat()

// 设备列表
function loadDeviceList()
function renderDeviceList(devices)

// 历史记录
function loadHistory()
function renderHistoryList(entries)
function viewHistoryDetail(entryId)
function showHistoryDetail(entry)
function restoreHistoryVersion()

// 文件上传
async function uploadFile(file)
async function uploadFolder(files)
function createZipFromFiles(files)
function showUploadProgress(show)
function updateProgress(percent, text)

// 文件操作
function loadFileList()
function renderFileList(files)
function downloadFile(filename)
function deleteFile(filename)
function previewFile(filename)

// 工具函数
function debounce(func, delay)
function formatFileSize(bytes)
function formatTimestamp(timestamp)
function formatRelativeTime(timestamp)
function getDeviceIcon(deviceType)
function showNotification(message, type)
function switchLanguage(lang)
```

## 数据流设计

### 文本同步流程（含历史记录）

```mermaid
sequenceDiagram
    participant GUI as PC GUI
    participant WS as WebSocket Manager
    participant TH as Text History
    participant Web1 as Web Client 1
    participant Web2 as Web Client 2
    
    Note over GUI,Web2: Web1 文本更新
    Web1->>WS: WebSocket message (text_update + client_id)
    WS->>TH: 记录历史 (client_id, old_text, new_text)
    WS->>GUI: text_updated signal
    WS->>Web2: broadcast text_update (排除发送者)
    GUI->>GUI: update textarea
    Web2->>Web2: update textarea
```

### 设备连接流程

```mermaid
sequenceDiagram
    participant Web as Web Client
    participant WS as WebSocket Manager
    participant GUI as PC GUI
    participant Other as Other Clients
    
    Web->>WS: WebSocket connect
    Web->>WS: client_info (client_id, device_name, device_type)
    WS->>WS: 存储 ClientInfo
    WS->>GUI: client_connected(count)
    WS->>Other: device_list_update
    GUI->>GUI: 刷新设备列表
    Other->>Other: 刷新设备列表
```

### 文件上传流程（含设备标识）

```mermaid
sequenceDiagram
    participant Web as Web Client
    participant API as FastAPI
    participant FH as FileHandler
    participant WS as WebSocket Manager
    participant GUI as PC GUI
    participant Other as Other Clients
    
    Web->>API: POST /api/files/upload (file + client_id + device_name)
    API->>FH: save_file_chunked(file, uploaded_by, device_name)
    FH->>FH: 写入文件 + 记录元数据
    FH->>API: return file path
    API->>WS: send_file_update(files)
    WS->>GUI: file_list_update
    WS->>Other: file_list_update
    GUI->>GUI: refresh file list
    Other->>Other: refresh file list
    API->>Web: return success
```

### 文件夹上传流程

```mermaid
sequenceDiagram
    participant User as User
    participant JS as app.js
    participant JSZip as JSZip Library
    participant API as FastAPI
    
    User->>JS: 选择文件夹
    JS->>JS: 获取所有文件
    JS->>JS: 检查总大小（>500MB警告）
    JS->>JSZip: 创建 ZIP 压缩
    JSZip->>JS: ZIP Blob
    JS->>API: POST /api/files/upload (ZIP file)
    API->>JS: 返回成功
    JS->>JS: 显示成功通知
```

### 历史记录查询流程

```mermaid
sequenceDiagram
    participant Web as Web Client
    participant API as FastAPI
    participant TH as Text History Manager
    
    Web->>API: GET /api/text/history
    API->>TH: get_entries(limit, offset)
    TH->>API: return entries
    API->>Web: return history list
    
    Web->>API: GET /api/text/history/{id}
    API->>TH: get_entry(id)
    TH->>API: return entry
    API->>Web: return entry detail
    
    Web->>API: POST /api/text/history/{id}/restore
    API->>TH: restore_entry(id)
    TH->>API: return restored text
    API->>Web: return success
```

## 线程安全设计

### 跨线程通信规则

1. **GUI 线程**: 所有 UI 操作必须在主线程执行
2. **服务线程**: Uvicorn 在独立 QThread 中运行
3. **信号机制**: 使用 pyqtSignal 进行跨线程通信

```python
# 正确示例
class ServerThread(QThread):
    file_received = pyqtSignal(dict)
    client_connected = pyqtSignal(int)
    client_disconnected = pyqtSignal(int)
    
    def on_file_upload(self, file_info):
        self.file_received.emit(file_info)

class MainWindow(QMainWindow):
    def __init__(self):
        self.server_thread.file_received.connect(self.on_file_received)
        self.server_thread.client_connected.connect(self.on_client_connected)
    
    @pyqtSlot(dict)
    def on_file_received(self, file_info):
        self.update_file_list(file_info)
    
    @pyqtSlot(int)
    def on_client_connected(self, count):
        self._refresh_device_list()
```

## 错误处理策略

### 端口占用处理

```python
def start_server(self, host: str, port: int):
    actual_port = find_available_port(host, port)
    if actual_port != port:
        self.port_changed.emit(actual_port)
    # 继续启动服务
```

### 大文件传输

```python
async def upload_file(file: UploadFile):
    chunk_size = 1024 * 1024  # 1MB chunks
    async with aiofiles.open(save_path, 'wb') as f:
        while chunk := await file.read(chunk_size):
            await f.write(chunk)
```

### 历史记录存储

```python
def _save(self) -> None:
    """保存历史记录到文件"""
    try:
        data = {
            "version": 1,
            "entries": [entry.to_dict() for entry in self._entries],
        }
        with open(self._history_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"保存历史记录失败: {e}")
```

### 文件名清理

```python
def _sanitize_filename(self, filename: str) -> str:
    """清洗文件名以确保跨平台兼容性"""
    # 处理以下情况：
    # 1. Windows非法字符: < > : " / \ | ? *
    # 2. 控制字符: 0x00-0x1F
    # 3. Windows保留名称: CON, PRN, AUX, NUL, COM1-9, LPT1-9
    # 4. 首尾空格和点
```

## 测试策略

### Headless 环境配置

```python
# conftest.py
import os
os.environ["QT_QPA_PLATFORM"] = "offscreen"

@pytest.fixture
def qapp():
    app = QApplication([])
    yield app
    app.quit()
```

### 测试覆盖

1. **网络模块测试**: IP 获取、端口检测、端口回退
2. **API 测试**: 使用 TestClient 模拟请求
3. **WebSocket 测试**: 模拟连接和消息
4. **文件处理测试**: 使用 tmp_path 隔离
5. **历史记录测试**: 记录添加、查询、恢复
6. **设备管理测试**: 连接、断开、信息更新
7. **并发测试**: 多客户端同时连接
8. **边缘情况测试**: 特殊字符、大文件、空输入
9. **国际化测试**: 翻译完整性
10. **集成测试**: 端到端功能验证

## 打包配置

### PyInstaller 配置

```python
# build_script.py
a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('app/static', 'app/static'),
    ],
    hiddenimports=[
        'uvicorn.logging', 
        'uvicorn.loops', 
        'uvicorn.protocols',
        'PyQt6',
    ],
    hookspath=[],
    runtime_hooks=[],
)
```

## 依赖清单

```
fastapi>=0.100.0
uvicorn>=0.20.0
PyQt6>=6.5.0
qrcode>=7.4
Pillow>=9.0.0
aiofiles>=23.0.0
python-multipart>=0.0.6
requests>=2.28.0
```

## 安全考虑

1. **局域网限制**: 服务仅绑定到局域网 IP，不暴露到公网
2. **文件类型验证**: 通过扩展名和 MIME 类型双重验证
3. **路径遍历防护**: 文件名过滤，防止目录遍历攻击
4. **历史记录限制**: 最大记录数限制，防止存储膨胀
5. **文件名清理**: 跨平台兼容性处理，防止非法字符

## 数据存储位置

- **配置文件**: `~/.lan_drop_sync_pro/config.json`
- **文本历史**: `~/.lan_drop_sync_pro/text_history.json`
- **文件元数据**: 存储在配置文件的 `files_metadata` 字段
- **下载目录**: `~/Downloads/LAN_Drop_Sync/`（可配置）

## API 响应格式

### 设备列表

```json
{
    "success": true,
    "count": 2,
    "devices": [
        {
            "client_id": "client_1234567890_abc123",
            "device_name": "Chrome (browser)",
            "device_type": "browser",
            "connected_at": 1709452800.0,
            "connected": true,
            "connected_time": "14:30:00",
            "connected_datetime": "2024-03-06 14:30:00"
        }
    ]
}
```

### 历史记录列表

```json
{
    "success": true,
    "total": 10,
    "limit": 50,
    "offset": 0,
    "entries": [
        {
            "id": "uuid-string",
            "timestamp": 1709452800.0,
            "datetime_formatted": "2024-03-06 14:30:00",
            "client_id": "client_1234567890_abc123",
            "device_name": "Chrome (browser)",
            "device_type": "browser",
            "operation": "update",
            "diff_summary": "+50字符, -10字符"
        }
    ]
}
```

### 历史详情

```json
{
    "success": true,
    "entry": {
        "id": "uuid-string",
        "timestamp": 1709452800.0,
        "datetime_formatted": "2024-03-06 14:30:00",
        "client_id": "client_1234567890_abc123",
        "device_name": "Chrome (browser)",
        "device_type": "browser",
        "operation": "update",
        "old_text": "旧文本内容...",
        "new_text": "新文本内容...",
        "diff_summary": "+50字符, -10字符"
    }
}
```

### 文件列表

```json
{
    "success": true,
    "files": [
        {
            "name": "example.txt",
            "size": 1024,
            "modified": "2024-03-06T14:30:00",
            "path": "/path/to/file",
            "uploaded_by": "client_1234567890_abc123",
            "device_name": "Chrome (browser)"
        }
    ]
}
```
