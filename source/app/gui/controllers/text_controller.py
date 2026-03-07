# -*- coding: utf-8 -*-
"""
文本控制器 - 管理文本同步和历史记录
"""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import QObject, pyqtSignal

if TYPE_CHECKING:
    from ...core.config import ConfigManager
    from ...core.text_history import TextHistoryManager
    from ...server.websocket_manager import WebSocketManager

logger = logging.getLogger(__name__)


class TextController(QObject):
    """
    文本同步控制器
    
    负责文本的同步、历史记录和广播。
    从 MainWindow 中提取的文本相关逻辑。
    """
    
    # 信号定义
    text_updated = pyqtSignal(str)              # 来自外部的文本更新
    text_sync_failed = pyqtSignal(str)          # 同步失败消息
    
    def __init__(
        self,
        config: "ConfigManager",
        history_manager: "TextHistoryManager",
        ws_manager_provider: Callable[[], "WebSocketManager | None"] = None,
        event_loop_provider: Callable[[], asyncio.AbstractEventLoop | None] = None,
        parent=None
    ) -> None:
        """
        初始化文本控制器
        
        Args:
            config: 配置管理器
            history_manager: 文本历史管理器
            ws_manager_provider: WebSocket 管理器提供函数（用于获取当前实例）
            event_loop_provider: 事件循环提供函数（用于获取当前事件循环）
            parent: 父对象
        """
        super().__init__(parent)
        
        self._config = config
        self._history_manager = history_manager
        self._get_ws_manager = ws_manager_provider
        self._get_event_loop = event_loop_provider
    
    def get_current_text(self) -> str:
        """获取当前文本"""
        return self._config.get("last_text", "")
    
    def update_text(self, text: str, source: str = "pc_gui") -> None:
        """
        更新文本（来自本地编辑）
        
        Args:
            text: 新文本内容
            source: 来源标识
        """
        old_text = self._config.get("last_text", "")
        
        # 保存文本
        self._config.set("last_text", text)
        
        # 记录历史（如果有变化）
        if old_text != text:
            self._record_history(old_text, text, source)
        
        # 广播到 WebSocket 客户端
        self._broadcast_text(text, source)
    
    def update_text_from_external(self, text: str) -> None:
        """
        更新文本（来自外部，如 WebSocket）
        
        Args:
            text: 新文本内容
        """
        old_text = self._config.get("last_text", "")
        
        # 保存文本
        self._config.set("last_text", text)
        
        # 记录历史（如果有变化）
        if old_text != text:
            self._record_history(old_text, text, "external")
        
        # 发射信号通知 UI 更新
        self.text_updated.emit(text)
    
    def clear_text(self) -> None:
        """清空当前文本"""
        self.update_text("", "pc_gui_clear")
    
    def _record_history(
        self,
        old_text: str,
        new_text: str,
        source: str
    ) -> None:
        """
        记录文本历史
        
        Args:
            old_text: 变更前文本
            new_text: 变更后文本
            source: 来源标识
        """
        # 根据 source 确定设备信息
        device_info = self._get_device_info(source)
        
        self._history_manager.add_entry(
            old_text=old_text,
            new_text=new_text,
            client_id=device_info["client_id"],
            device_name=device_info["device_name"],
            device_type=device_info["device_type"],
        )
    
    def _get_device_info(self, source: str) -> dict:
        """
        根据来源获取设备信息
        
        Args:
            source: 来源标识
            
        Returns:
            设备信息字典
        """
        # 默认设备信息
        return {
            "client_id": source or "pc_gui",
            "device_name": "PC客户端",
            "device_type": "pc",
        }
    
    def _broadcast_text(self, text: str, source: str) -> None:
        """
        广播文本到 WebSocket 客户端
        
        Args:
            text: 文本内容
            source: 来源标识
        """
        ws_manager = self._get_ws_manager() if self._get_ws_manager else None
        event_loop = self._get_event_loop() if self._get_event_loop else None
        
        if ws_manager is None or event_loop is None or not event_loop.is_running():
            return
        
        try:
            asyncio.run_coroutine_threadsafe(
                ws_manager.send_text_update(text, sender_id=source),
                event_loop
            )
        except Exception as e:
            logger.error(f"广播文本失败: {e}")
            self.text_sync_failed.emit(str(e))
    
    def restore_history_version(self, entry_id: str) -> str | None:
        """
        恢复历史版本
        
        Args:
            entry_id: 历史记录 ID
            
        Returns:
            恢复的文本内容，如果失败返回 None
        """
        entry = self._history_manager.get_entry(entry_id)
        if entry is None:
            return None
        
        old_text = self._config.get("last_text", "")
        new_text = entry.new_text
        
        # 更新文本
        self._config.set("last_text", new_text, save=True)
        
        # 记录此次恢复操作
        self._history_manager.add_entry(
            old_text=old_text,
            new_text=new_text,
            client_id="pc_gui",
            device_name="PC客户端 (恢复)",
            device_type="pc",
        )
        
        # 广播更新
        self._broadcast_text(new_text, "restore")
        
        return new_text
