# -*- coding: utf-8 -*-
"""
文件控制器 - 管理文件操作
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import QObject, pyqtSignal

if TYPE_CHECKING:
    from ...core.config import ConfigManager
    from ...core.file_handler import FileHandler
    from ...server.websocket_manager import WebSocketManager

logger = logging.getLogger(__name__)


class FileController(QObject):
    """
    文件操作控制器
    
    负责文件的上传、下载、删除和列表管理。
    从 MainWindow 中提取的文件相关逻辑。
    """
    
    # 信号定义
    file_list_changed = pyqtSignal()            # 文件列表变化
    file_operation_failed = pyqtSignal(str)     # 操作失败消息
    file_added = pyqtSignal(str)                # 文件添加成功
    file_deleted = pyqtSignal(str)              # 文件删除成功
    
    def __init__(
        self,
        file_handler: "FileHandler",
        ws_manager_provider: Callable[[], "WebSocketManager | None"] = None,
        event_loop_provider: Callable[[], asyncio.AbstractEventLoop | None] = None,
        parent=None
    ) -> None:
        """
        初始化文件控制器
        
        Args:
            file_handler: 文件处理器
            ws_manager_provider: WebSocket 管理器提供函数
            event_loop_provider: 事件循环提供函数
            parent: 父对象
        """
        super().__init__(parent)
        
        self._file_handler = file_handler
        self._get_ws_manager = ws_manager_provider
        self._get_event_loop = event_loop_provider
    
    def get_file_list(self) -> list[dict]:
        """获取文件列表"""
        return self._file_handler.get_files_list()
    
    def get_file_path(self, filename: str) -> Path | None:
        """获取文件路径"""
        return self._file_handler.get_file_path(filename)
    
    def file_exists(self, filename: str) -> bool:
        """检查文件是否存在"""
        return self._file_handler.file_exists(filename)
    
    def add_file_from_path(self, source_path: Path) -> bool:
        """
        从本地路径添加文件
        
        Args:
            source_path: 源文件路径
            
        Returns:
            是否添加成功
        """
        if not source_path.exists() or not source_path.is_file():
            logger.warning(f"源文件不存在: {source_path}")
            return False
        
        result = self._file_handler.save_file_from_path(source_path)
        
        if result:
            self.file_added.emit(source_path.name)
            self._broadcast_file_update()
            self.file_list_changed.emit()
            return True
        else:
            self.file_operation_failed.emit(f"添加文件失败: {source_path.name}")
            return False
    
    def delete_file(self, filename: str) -> bool:
        """
        删除文件
        
        Args:
            filename: 文件名
            
        Returns:
            是否删除成功
        """
        if not self._file_handler.file_exists(filename):
            logger.warning(f"文件不存在: {filename}")
            return False
        
        success = self._file_handler.delete_file(filename)
        
        if success:
            self.file_deleted.emit(filename)
            self._broadcast_file_update()
            self.file_list_changed.emit()
            return True
        else:
            self.file_operation_failed.emit(f"删除文件失败: {filename}")
            return False
    
    def clear_file_list(self) -> int:
        """
        清空文件列表（仅清除记录，不删除文件）
        
        Returns:
            清除的记录数量
        """
        files = self._file_handler.get_files_list()
        count = len(files)
        
        if count == 0:
            return 0
        
        # 清空元数据
        self._file_handler._files_metadata.clear()
        self._file_handler._save_file_list_state()
        
        self._broadcast_file_update()
        self.file_list_changed.emit()
        
        return count
    
    def delete_all_files(self) -> int:
        """
        删除所有文件（包括真实文件）
        
        Returns:
            删除的文件数量
        """
        count = self._file_handler.clear_all()
        
        if count > 0:
            self._broadcast_file_update()
            self.file_list_changed.emit()
        
        return count
    
    def refresh_file_list(self) -> None:
        """刷新文件列表"""
        self._file_handler.refresh()
        self.file_list_changed.emit()
    
    def rescan_files(self) -> None:
        """重新扫描磁盘文件"""
        self._file_handler.rescan()
        self._broadcast_file_update()
        self.file_list_changed.emit()
    
    def get_save_dir(self) -> Path:
        """获取保存目录"""
        return self._file_handler.save_dir
    
    def set_save_dir(self, new_dir: Path) -> None:
        """
        设置保存目录
        
        Args:
            new_dir: 新的保存目录
        """
        self._file_handler.set_save_dir(new_dir)
        self._broadcast_file_update()
        self.file_list_changed.emit()
    
    def _broadcast_file_update(self) -> None:
        """广播文件列表更新"""
        ws_manager = self._get_ws_manager() if self._get_ws_manager else None
        event_loop = self._get_event_loop() if self._get_event_loop else None
        
        if ws_manager is None or event_loop is None or not event_loop.is_running():
            return
        
        try:
            files = self._file_handler.get_files_list()
            asyncio.run_coroutine_threadsafe(
                ws_manager.send_file_update(files),
                event_loop
            )
        except Exception as e:
            logger.error(f"广播文件列表失败: {e}")
            self.file_operation_failed.emit(str(e))
