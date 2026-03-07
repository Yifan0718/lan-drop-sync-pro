# -*- coding: utf-8 -*-
"""
文件表格模型模块
"""

from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QAbstractTableModel, Qt

from app.core.file_handler import FileHandler


def format_file_size(size: int) -> str:
    """格式化文件大小显示"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


class FileTableModel(QAbstractTableModel):
    """
    文件列表表格模型
    """
    
    # 默认表头（会被主窗口更新）
    HEADERS = ["文件名", "大小", "修改时间"]
    
    def __init__(self, file_handler: FileHandler, parent=None, main_window=None) -> None:
        super().__init__(parent)
        self._file_handler = file_handler
        self._files: list[dict] = []
        self._main_window = main_window
        self.refresh()
    
    def set_headers(self, headers: list[str]) -> None:
        """设置表头"""
        self.HEADERS = headers
        # 通知视图更新表头
        self.headerDataChanged.emit(Qt.Orientation.Horizontal, 0, len(headers) - 1)
    
    def rowCount(self, parent=None) -> int:
        return len(self._files)
    
    def columnCount(self, parent=None) -> int:
        return len(self.HEADERS)
    
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        
        if role == Qt.ItemDataRole.DisplayRole:
            row = index.row()
            col = index.column()
            file_info = self._files[row]
            
            if col == 0:
                return file_info.get("name", "")
            elif col == 1:
                return format_file_size(file_info.get("size", 0))
            elif col == 2:
                return file_info.get("modified", "")
        
        return None
    
    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.HEADERS[section]
        return None
    
    def refresh(self) -> None:
        """刷新文件列表"""
        self.beginResetModel()
        self._files = self._file_handler.get_files_list()
        self.endResetModel()
    
    def get_file_at(self, row: int) -> dict | None:
        """获取指定行的文件信息"""
        if 0 <= row < len(self._files):
            return self._files[row]
        return None
    
    def get_file_path(self, row: int) -> Path | None:
        """获取指定行的文件路径"""
        file_info = self.get_file_at(row)
        if file_info:
            return self._file_handler.get_file_path(file_info["name"])
        return None
