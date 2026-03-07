# -*- coding: utf-8 -*-
"""
应用容器 - 管理所有单例的生命周期
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler
    from app.core.text_history import TextHistoryManager
    from app.server.websocket_manager import WebSocketManager

logger = logging.getLogger(__name__)


class AppContainer:
    """
    应用容器 - 管理所有单例的生命周期
    
    使用依赖注入模式替代全局单例，确保组件之间的解耦和可测试性。
    """
    
    def __init__(
        self,
        config: "ConfigManager",
        file_handler: "FileHandler",
        text_history_manager: "TextHistoryManager | None" = None,
        websocket_manager: "WebSocketManager | None" = None,
    ) -> None:
        """
        初始化应用容器
        
        Args:
            config: 配置管理器
            file_handler: 文件处理器
            text_history_manager: 文本历史管理器（可选，延迟创建）
            websocket_manager: WebSocket 管理器（可选，延迟创建）
        """
        self._config = config
        self._file_handler = file_handler
        self._text_history_manager = text_history_manager
        self._websocket_manager = websocket_manager
    
    @property
    def config(self) -> "ConfigManager":
        """获取配置管理器"""
        return self._config
    
    @property
    def file_handler(self) -> "FileHandler":
        """获取文件处理器"""
        return self._file_handler
    
    @property
    def text_history_manager(self) -> "TextHistoryManager":
        """获取文本历史管理器（使用全局单例）"""
        if self._text_history_manager is None:
            # 使用全局单例，确保所有组件使用同一个实例
            from app.core.text_history import get_text_history_manager
            self._text_history_manager = get_text_history_manager()
        return self._text_history_manager
    
    @property
    def websocket_manager(self) -> "WebSocketManager":
        """获取 WebSocket 管理器（延迟创建）"""
        if self._websocket_manager is None:
            from app.server.websocket_manager import WebSocketManager
            self._websocket_manager = WebSocketManager()
        return self._websocket_manager
    
    def set_text_history_manager(self, manager: "TextHistoryManager") -> None:
        """设置文本历史管理器"""
        self._text_history_manager = manager
    
    def set_websocket_manager(self, manager: "WebSocketManager") -> None:
        """设置 WebSocket 管理器"""
        self._websocket_manager = manager
    
    def reset(self) -> None:
        """重置所有单例（测试用）"""
        self._text_history_manager = None
        self._websocket_manager = None


# 全局容器实例（用于向后兼容）
_container: AppContainer | None = None


def get_container() -> AppContainer:
    """
    获取全局容器实例
    
    Returns:
        AppContainer 实例
        
    Raises:
        RuntimeError: 如果容器未初始化
    """
    if _container is None:
        raise RuntimeError("AppContainer 未初始化，请先调用 init_container()")
    return _container


def init_container(
    config: "ConfigManager",
    file_handler: "FileHandler",
    text_history_manager: "TextHistoryManager | None" = None,
    websocket_manager: "WebSocketManager | None" = None,
) -> AppContainer:
    """
    初始化全局容器
    
    Args:
        config: 配置管理器
        file_handler: 文件处理器
        text_history_manager: 文本历史管理器（可选）
        websocket_manager: WebSocket 管理器（可选）
        
    Returns:
        初始化后的 AppContainer 实例
    """
    global _container
    _container = AppContainer(
        config=config,
        file_handler=file_handler,
        text_history_manager=text_history_manager,
        websocket_manager=websocket_manager,
    )
    logger.info("AppContainer 已初始化")
    return _container


def reset_container() -> None:
    """重置全局容器（测试用）"""
    global _container
    if _container is not None:
        _container.reset()
    _container = None
    logger.info("AppContainer 已重置")
