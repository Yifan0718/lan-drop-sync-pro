# -*- coding: utf-8 -*-
"""
FastAPI 应用工厂 - 创建和配置 FastAPI 应用实例
"""

from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Callable

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles


def get_base_path() -> Path:
    """
    获取应用基础路径
    
    在 PyInstaller 打包后，文件会被解压到临时目录（sys._MEIPASS）。
    此函数返回正确的基础路径，无论是开发环境还是打包后的环境。
    
    注意：PyInstaller 打包时使用 --add-data app/static;app/static，
    静态文件会被复制到 sys._MEIPASS/app/static/ 目录下。
    
    Returns:
        基础路径 Path 对象（指向 app/ 目录）
    """
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # PyInstaller 打包后的环境
        # PyInstaller 将 app/static 复制到 sys._MEIPASS/app/static/
        # 所以基础路径应该是 sys._MEIPASS/app/
        return Path(sys._MEIPASS) / "app"
    else:
        # 开发环境
        return Path(__file__).parent.parent

from .routes import api_router, ws_router, get_config_manager, get_file_handler, get_ws_manager, get_text_history
from .websocket_manager import WebSocketManager

if TYPE_CHECKING:
    from ..core.config import ConfigManager
    from ..core.file_handler import FileHandler
    from ..core.text_history import TextHistoryManager

logger = logging.getLogger(__name__)


# 全局引用，用于依赖注入
_app_config: "ConfigManager | None" = None
_app_file_handler: "FileHandler | None" = None
_app_ws_manager: "WebSocketManager | None" = None
_app_text_history: "TextHistoryManager | None" = None

# 回调函数
_on_text_received: Callable[[str], None] | None = None
_on_file_received: Callable[[dict], None] | None = None
_on_client_connected: Callable[[int], None] | None = None
_on_client_disconnected: Callable[[int], None] | None = None


def set_callbacks(
    on_text_received: Callable[[str], None] | None = None,
    on_file_received: Callable[[dict], None] | None = None,
    on_client_connected: Callable[[int], None] | None = None,
    on_client_disconnected: Callable[[int], None] | None = None,
    on_get_old_text: Callable[[], str] | None = None,
) -> None:
    """
    设置全局回调函数
    
    这些回调会在 GUI 线程中被调用，用于更新 UI。
    
    Args:
        on_text_received: 收到文本时的回调
        on_file_received: 收到文件时的回调
        on_client_connected: 客户端连接时的回调
        on_client_disconnected: 客户端断开时的回调
        on_get_old_text: 获取旧文本的回调（用于历史记录）
    """
    global _on_text_received, _on_file_received, _on_client_connected, _on_client_disconnected
    _on_text_received = on_text_received
    _on_file_received = on_file_received
    _on_client_connected = on_client_connected
    _on_client_disconnected = on_client_disconnected
    
    # 同时设置 WebSocketManager 的回调
    if _app_ws_manager:
        _app_ws_manager.set_callbacks(
            on_text_received=on_text_received,
            on_client_connected=on_client_connected,
            on_client_disconnected=on_client_disconnected,
            on_get_old_text=on_get_old_text,
            on_file_received=on_file_received,
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    
    在启动和关闭时执行必要的初始化和清理操作。
    """
    # 启动时
    logger.info("FastAPI 应用启动中...")
    
    # 注意：WebSocket 回调已在 server_thread.py 中设置
    # 这里不需要再设置，避免覆盖
    
    yield
    
    # 关闭时
    logger.info("FastAPI 应用关闭中...")


def _handle_text_received(text: str) -> None:
    """处理收到的文本"""
    global _app_config, _on_text_received
    
    # 保存文本到配置
    if _app_config:
        _app_config.set("last_text", text, save=True)
    
    # 触发回调
    if _on_text_received:
        try:
            _on_text_received(text)
        except Exception as e:
            logger.error(f"文本接收回调失败: {e}")


def _handle_client_connected(count: int) -> None:
    """处理客户端连接"""
    global _on_client_connected
    
    logger.info(f"客户端已连接，当前连接数: {count}")
    
    if _on_client_connected:
        try:
            _on_client_connected(count)
        except Exception as e:
            logger.error(f"客户端连接回调失败: {e}")


def _handle_client_disconnected(count: int) -> None:
    """处理客户端断开"""
    global _on_client_disconnected
    
    logger.info(f"客户端已断开，当前连接数: {count}")
    
    if _on_client_disconnected:
        try:
            _on_client_disconnected(count)
        except Exception as e:
            logger.error(f"客户端断开回调失败: {e}")


def _handle_file_received(file_info: dict) -> None:
    """处理文件接收"""
    global _on_file_received
    
    logger.info(f"收到文件: {file_info.get('name', 'unknown')}")
    
    if _on_file_received:
        try:
            _on_file_received(file_info)
        except Exception as e:
            logger.error(f"文件接收回调失败: {e}")


# 覆盖路由中的依赖注入函数
def _get_config() -> "ConfigManager":
    if _app_config is None:
        raise RuntimeError("ConfigManager 未初始化")
    return _app_config


def _get_file_handler() -> "FileHandler":
    if _app_file_handler is None:
        raise RuntimeError("FileHandler 未初始化")
    return _app_file_handler


def _get_ws_manager() -> WebSocketManager:
    if _app_ws_manager is None:
        raise RuntimeError("WebSocketManager 未初始化")
    return _app_ws_manager


def _get_text_history() -> "TextHistoryManager":
    if _app_text_history is None:
        raise RuntimeError("TextHistoryManager 未初始化")
    return _app_text_history


def create_app(
    config: "ConfigManager",
    file_handler: "FileHandler",
    ws_manager: WebSocketManager | None = None,
    text_history_manager: "TextHistoryManager | None" = None,
) -> FastAPI:
    """
    创建 FastAPI 应用实例
    
    Args:
        config: 配置管理器
        file_handler: 文件处理器
        ws_manager: WebSocket 管理器（可选，默认从容器获取）
        text_history_manager: 文本历史管理器（可选，默认从容器获取）
        
    Returns:
        配置好的 FastAPI 应用实例
    """
    global _app_config, _app_file_handler, _app_ws_manager, _app_text_history
    
    # 尝试从容器获取依赖
    try:
        from app.gui.container import get_container
        container = get_container()
    except (ImportError, RuntimeError):
        container = None
    
    # 设置全局引用
    _app_config = config
    _app_file_handler = file_handler
    _app_ws_manager = ws_manager or (container.websocket_manager if container else None)
    _app_text_history = text_history_manager or (container.text_history_manager if container else None)
    
    # 如果仍然没有，创建新实例
    if _app_ws_manager is None:
        _app_ws_manager = WebSocketManager()
    
    if _app_text_history is None:
        # 使用全局单例，确保与 WebSocket 使用同一个实例
        from app.core.text_history import get_text_history_manager
        _app_text_history = get_text_history_manager()
    
    # 创建应用
    app = FastAPI(
        title="LAN Drop & Sync Pro",
        description="局域网文件/文本双向传输工具",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # 配置 CORS（允许局域网访问）
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 局域网环境允许所有来源
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 使用 FastAPI 的 dependency_overrides 机制覆盖依赖
    # 必须在注册路由之前设置，这样路由中的 Depends() 才会使用覆盖后的函数
    app.dependency_overrides[get_config_manager] = _get_config
    app.dependency_overrides[get_file_handler] = _get_file_handler
    app.dependency_overrides[get_ws_manager] = _get_ws_manager
    app.dependency_overrides[get_text_history] = _get_text_history
    
    # 注册路由
    app.include_router(api_router)
    app.include_router(ws_router)
    
    # 挂载静态文件目录（支持 PyInstaller 打包）
    static_dir = get_base_path() / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
        logger.info(f"静态文件目录已挂载: {static_dir}")
    else:
        logger.warning(f"静态文件目录不存在: {static_dir}")
    
    logger.info("FastAPI 应用创建完成")
    return app


def get_app_config() -> "ConfigManager | None":
    """获取当前应用配置（用于外部访问）"""
    return _app_config


def get_app_file_handler() -> "FileHandler | None":
    """获取当前文件处理器（用于外部访问）"""
    return _app_file_handler


def get_app_ws_manager() -> WebSocketManager | None:
    """获取当前 WebSocket 管理器（用于外部访问）"""
    return _app_ws_manager


def notify_file_received(file_info: dict) -> None:
    """
    通知文件接收事件
    
    当从 GUI 添加文件时调用此函数。
    
    Args:
        file_info: 文件信息字典
    """
    _handle_file_received(file_info)


async def broadcast_text_update(text: str) -> None:
    """
    广播文本更新
    
    从 GUI 调用以广播文本更新到所有 WebSocket 客户端。
    
    Args:
        text: 要广播的文本
    """
    if _app_ws_manager:
        await _app_ws_manager.send_text_update(text, source="gui")


async def broadcast_file_list_update(files: list[dict]) -> None:
    """
    广播文件列表更新
    
    Args:
        files: 文件列表
    """
    if _app_ws_manager:
        await _app_ws_manager.send_file_update(files)
