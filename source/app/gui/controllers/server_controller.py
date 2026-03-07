# -*- coding: utf-8 -*-
"""
服务器控制器 - 管理服务器生命周期
"""

from __future__ import annotations

import logging
import socket
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import QObject, pyqtSignal

if TYPE_CHECKING:
    from ...core.config import ConfigManager
    from ...core.file_handler import FileHandler
    from ..server_thread import ServerThread

logger = logging.getLogger(__name__)


class ServerController(QObject):
    """
    服务器生命周期控制器
    
    负责服务器的启动、停止和状态管理。
    从 MainWindow 中提取的服务器相关逻辑。
    """
    
    # 信号定义
    server_started = pyqtSignal(str, int)      # host, port
    server_stopped = pyqtSignal()
    server_error = pyqtSignal(str)              # error_message
    port_changed = pyqtSignal(int)              # new_port
    client_connected = pyqtSignal(int)          # client_count
    client_disconnected = pyqtSignal(int)       # client_count
    
    def __init__(
        self,
        config: "ConfigManager",
        file_handler: "FileHandler",
        parent=None
    ) -> None:
        """
        初始化服务器控制器
        
        Args:
            config: 配置管理器
            file_handler: 文件处理器
            parent: 父对象
        """
        super().__init__(parent)
        
        self._config = config
        self._file_handler = file_handler
        self._server_thread: ServerThread | None = None
        self._is_running = False
        self._host: str = "0.0.0.0"
        self._port: int = 8000
    
    def is_running(self) -> bool:
        """检查服务器是否正在运行"""
        return self._is_running
    
    def get_actual_port(self) -> int:
        """获取实际使用的端口"""
        if self._server_thread:
            return self._server_thread.get_actual_port()
        return self._port
    
    def get_actual_host(self) -> str:
        """获取实际使用的主机"""
        if self._server_thread:
            return self._server_thread.get_actual_host()
        return self._host
    
    def start(self, host: str, port: int) -> None:
        """
        启动服务器
        
        Args:
            host: 主机地址
            port: 端口号
        """
        if self._is_running:
            logger.warning("服务器已在运行中")
            return
        
        from ..server_thread import ServerThread
        
        self._host = host
        self._port = port
        
        # 创建并启动服务线程
        self._server_thread = ServerThread(self._config, self._file_handler)
        self._server_thread.set_host_port(host, port)
        
        # 连接信号
        self._server_thread.server_started.connect(self._on_server_started)
        self._server_thread.server_stopped.connect(self._on_server_stopped)
        self._server_thread.server_error.connect(self._on_server_error)
        self._server_thread.port_changed.connect(self._on_port_changed)
        self._server_thread.client_connected.connect(self.client_connected)
        self._server_thread.client_disconnected.connect(self.client_disconnected)
        
        # 启动
        self._server_thread.start()
        logger.info(f"正在启动服务器: {host}:{port}")
    
    def stop(self) -> None:
        """停止服务器"""
        if not self._is_running or not self._server_thread:
            return
        
        logger.info("正在停止服务器...")
        
        # 停止服务线程
        self._server_thread.stop()
        self._server_thread = None
        self._is_running = False
        
        self.server_stopped.emit()
    
    def _on_server_started(self, host: str, port: int) -> None:
        """服务器启动成功"""
        self._is_running = True
        self._port = port
        logger.info(f"服务器已启动: {host}:{port}")
        self.server_started.emit(host, port)
    
    def _on_server_stopped(self) -> None:
        """服务器已停止"""
        self._is_running = False
        self._server_thread = None
        logger.info("服务器已停止")
        # 不需要发射 server_stopped 信号，因为 stop() 方法已经发射了
    
    def _on_server_error(self, error: str) -> None:
        """服务器错误"""
        self._is_running = False
        logger.error(f"服务器错误: {error}")
        self.server_error.emit(error)
    
    def _on_port_changed(self, new_port: int) -> None:
        """端口变化"""
        self._port = new_port
        self._config.set("port", new_port)
        logger.info(f"端口已变更: {new_port}")
        self.port_changed.emit(new_port)
    
    @staticmethod
    def find_available_port(host: str, start_port: int, max_attempts: int = 100) -> int:
        """
        查找可用端口
        
        Args:
            host: 主机地址
            start_port: 起始端口
            max_attempts: 最大尝试次数
            
        Returns:
            可用的端口号
            
        Raises:
            RuntimeError: 如果找不到可用端口
        """
        port = start_port
        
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
