# -*- coding: utf-8 -*-
"""
服务线程管理器 - 在独立线程中运行 Uvicorn 服务
"""

from __future__ import annotations

import asyncio
import logging
import socket
from pathlib import Path
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import QThread, pyqtSignal

if TYPE_CHECKING:
    from ..core.config import ConfigManager
    from ..core.file_handler import FileHandler

logger = logging.getLogger(__name__)


class ServerThread(QThread):
    """
    Uvicorn 服务线程
    
    在独立的 QThread 中运行 FastAPI 应用，支持优雅启停。
    """
    
    # 信号定义
    server_started = pyqtSignal(str, int)      # host, port
    server_stopped = pyqtSignal()
    server_error = pyqtSignal(str)              # error_message
    port_changed = pyqtSignal(int)              # new_port
    file_received = pyqtSignal(dict)            # file_info
    text_updated = pyqtSignal(str)              # text
    client_connected = pyqtSignal(int)          # client_count
    client_disconnected = pyqtSignal(int)       # client_count
    
    def __init__(
        self,
        config: "ConfigManager",
        file_handler: "FileHandler",
        parent=None
    ) -> None:
        """
        初始化服务线程
        
        Args:
            config: 配置管理器
            file_handler: 文件处理器
            parent: 父对象
        """
        super().__init__(parent)
        
        self._config = config
        self._file_handler = file_handler
        
        self._host: str = "0.0.0.0"
        self._port: int = 8000
        self._server = None
        self._should_exit = False
        self._loop: asyncio.AbstractEventLoop | None = None
    
    def set_host_port(self, host: str, port: int) -> None:
        """
        设置服务主机和端口
        
        Args:
            host: 主机地址
            port: 端口号
        """
        self._host = host
        self._port = port
    
    def run(self) -> None:
        """
        线程入口点
        
        创建新的事件循环并运行 Uvicorn 服务。
        """
        try:
            # 为这个线程创建新的事件循环
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            
            # 运行服务
            self._loop.run_until_complete(self._run_server())
            
        except Exception as e:
            logger.error(f"服务线程错误: {e}")
            self.server_error.emit(str(e))
        finally:
            if self._loop:
                self._loop.close()
                self._loop = None
            self.server_stopped.emit()
    
    async def _run_server(self) -> None:
        """
        运行 Uvicorn 服务器
        """
        from uvicorn import Config, Server
        
        from ..server.app import create_app
        from ..server.websocket_manager import get_websocket_manager
        
        # 设置回调函数（直接设置到 WebSocketManager）
        def on_text_received(text: str) -> None:
            if not self._should_exit:
                self.text_updated.emit(text)
        
        def on_client_connected(count: int) -> None:
            if not self._should_exit:
                self.client_connected.emit(count)
        
        def on_client_disconnected(count: int) -> None:
            if not self._should_exit:
                self.client_disconnected.emit(count)
        
        def on_get_old_text() -> str:
            """获取旧文本（用于历史记录）"""
            return self._config.get("last_text", "")
        
        def on_file_received(file_info: dict) -> None:
            """收到文件时的回调（用于电脑端自动刷新文件列表）"""
            if not self._should_exit:
                self.file_received.emit(file_info)
        
        # 直接设置回调到 WebSocketManager（避免被 app.py 的 set_callbacks 覆盖）
        ws_manager = get_websocket_manager()
        ws_manager.set_callbacks(
            on_text_received=on_text_received,
            on_client_connected=on_client_connected,
            on_client_disconnected=on_client_disconnected,
            on_get_old_text=on_get_old_text,
            on_file_received=on_file_received,
        )
        
        # 检查端口可用性
        actual_port = self._find_available_port(self._host, self._port)
        if actual_port != self._port:
            logger.info(f"端口 {self._port} 不可用，使用端口 {actual_port}")
            self._port = actual_port
            self.port_changed.emit(actual_port)
        
        # 创建 FastAPI 应用
        ws_manager = get_websocket_manager()
        app = create_app(self._config, self._file_handler, ws_manager)
        
        # 配置 Uvicorn
        # 禁用默认日志配置以避免 PyInstaller 打包后的 "unable to configure formatter 'default'" 错误
        config = Config(
            app=app,
            host=self._host,
            port=self._port,
            log_level="info",
            access_log=False,
            loop="asyncio",
            log_config=None,  # 禁用 uvicorn 默认日志配置
        )
        
        # 创建服务器
        self._server = Server(config)
        self._server.force_exit = True
        
        # 通知服务已启动
        self.server_started.emit(self._host, self._port)
        
        logger.info(f"服务启动在 {self._host}:{self._port}")
        
        # 运行服务器
        try:
            await self._server.serve()
        except asyncio.CancelledError:
            logger.info("服务被取消")
        except Exception as e:
            logger.error(f"服务运行错误: {e}")
            self.server_error.emit(str(e))
    
    def _find_available_port(self, host: str, start_port: int) -> int:
        """
        查找可用端口
        
        Args:
            host: 主机地址
            start_port: 起始端口
            
        Returns:
            可用的端口号
        """
        port = start_port
        max_attempts = 100
        
        for _ in range(max_attempts):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(1)
                    s.bind((host, port))
                    return port
            except OSError:
                port += 1
                if port > 65535:
                    port = 1
        
        raise RuntimeError(f"无法找到可用端口（从 {start_port} 开始）")
    
    def stop(self) -> None:
        """
        优雅停止服务
        """
        logger.info("正在停止服务...")
        self._should_exit = True
        
        if self._server:
            self._server.should_exit = True
            
            # 如果有事件循环，安排关闭
            if self._loop and self._loop.is_running():
                self._loop.call_soon_threadsafe(self._shutdown_server)
        
        # 等待线程结束
        if self.isRunning():
            self.wait(5000)  # 最多等待5秒
    
    def _shutdown_server(self) -> None:
        """关闭服务器"""
        if self._server:
            self._server.should_exit = True
    
    def is_server_running(self) -> bool:
        """
        检查服务是否正在运行
        
        Returns:
            服务运行中返回 True
        """
        return self.isRunning() and not self._should_exit
    
    def get_actual_port(self) -> int:
        """
        获取实际使用的端口
        
        Returns:
            实际端口号
        """
        return self._port
    
    def get_actual_host(self) -> str:
        """
        获取实际使用的主机
        
        Returns:
            实际主机地址
        """
        return self._host
    
    def get_event_loop(self) -> asyncio.AbstractEventLoop | None:
        """
        获取服务线程的事件循环
        
        Returns:
            事件循环对象，如果服务未运行则返回 None
        """
        return self._loop
