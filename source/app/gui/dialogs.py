# -*- coding: utf-8 -*-
"""
对话框组件模块
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional,from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QGroupBox,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QVBoxLayout,
)
from PyQt6.QtCore import Qt

if TYPE_CHECKING:
    from app.core.text_history import TextHistoryEntry, TextHistoryManager


class TextHistoryDialog(QDialog):
    """文本历史记录对话框"""
    
    def __init__(
        self,
        history_manager: "TextHistoryManager",
        parent=None,
        text_edit: Optional[QPlainTextEdit] = None,
        status_bar: Optional[QLabel] = None,
        tr_func: callable = None
    ) -> None:
        super().__init__(parent)
        self._history_manager = history_manager
        self._text_edit = text_edit
        self._status_bar = status_bar
        self._tr = tr_func or (lambda x: x)
        self._selected_entry: Optional["TextHistoryEntry"] = None
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化UI"""
        self.setWindowTitle(self._tr("text_history"))
        self.setMinimumSize(700, 500)
        
        layout = QVBoxLayout(self)
        
        # 顶部信息
        total_count = self._history_manager.get_total_count()
        self._info_label = QLabel(self._tr("history_count").format(total_count))
        layout.addWidget(self._info_label)
        
        # 历史记录列表
        self._list_widget = QListWidget()
        self._list_widget.setAlternatingRowColors(True)
        
        entries = self._history_manager.get_entries(limit=50)
        for entry in entries:
            dt = datetime.fromtimestamp(entry.timestamp)
            time_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            
            # 操作类型中文映射
            op_map = {"create": "创建", "update": "更新", "clear": "清空", "noop": "无变化"}
            op_cn = op_map.get(entry.operation, entry.operation)
            
            # 设备类型图标映射
            device_icon = {"pc": "💻", "phone": "📱", "tablet": "📟", "browser": "🌐"}.get(
                entry.device_type, "❓"
            )
            
            # 文本摘要
            new_summary = entry.new_text[:80] + ("..." if len(entry.new_text) > 80 else "")
            if not new_summary:
                new_summary = "(空)"
            
            # 列表项文本
            item_text = f"[{time_str}] {op_cn} | {device_icon} {entry.device_name} | {entry.diff_summary} | \"{new_summary}\""
            
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, entry.id)  # 存储entry_id
            self._list_widget.addItem(item)
        
        layout.addWidget(self._list_widget)
        
        # 详情区域
        details_group = QGroupBox(self._tr("details"))
        details_layout = QVBoxLayout(details_group)
        self._details_text = QPlainTextEdit()
        self._details_text.setReadOnly(True)
        self._details_text.setMaximumHeight(150)
        details_layout.addWidget(self._details_text)
        layout.addWidget(details_group)
        
        # 按钮区域
        button_box = QDialogButtonBox()
        self._restore_btn = button_box.addButton(self._tr("restore"), QDialogButtonBox.ButtonRole.ActionRole)
        button_box.addButton(self._tr("cancel"), QDialogButtonBox.ButtonRole.RejectRole)
        layout.addWidget(button_box)
        
        # 连接信号
        self._list_widget.currentItemChanged.connect(self._on_item_clicked)
        self._restore_btn.clicked.connect(self._on_restore)
        button_box.rejected.connect(self.reject)
    
    def _on_item_clicked(self, current: QListWidgetItem, previous: QListWidgetItem) -> None:
        """列表项选中事件"""
        entry_id = current.data(Qt.ItemDataRole.UserRole)
        entry = self._history_manager.get_entry(entry_id)
        self._selected_entry = entry
        
        if entry:
            dt = datetime.fromtimestamp(entry.timestamp)
            details = f"""时间: {dt.strftime("%Y-%m-%d %H:%M:%S")}
操作: {entry.operation}
设备: {entry.device_name} ({entry.device_type})
设备ID: {entry.client_id[:16]}...
变更: {entry.diff_summary}

--- 旧文本 ({len(entry.old_text)} 字符) ---
{entry.old_text[:500]}{"..." if len(entry.old_text) > 500 else ""}

--- 新文本 ({len(entry.new_text)} 字符) ---
{entry.new_text[:500]}{"..." if len(entry.new_text) > 500 else ""}
"""
            self._details_text.setPlainText(details)
    
    def _on_restore(self) -> None:
        """恢复选中的版本"""
        if self._selected_entry is None:
            QMessageBox.warning(self, self._tr("info"), self._tr("select_history_first"))
            return
        
        reply = QMessageBox.question(
            self, self._tr("confirm_restore"),
            f"{self._tr('confirm_restore_version').format(
                self._selected_entry.device_name,
                datetime.fromtimestamp(self._selected_entry.timestamp).strftime('%H:%M:%S')
            )",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 恢复文本
            if self._text_edit:
                self._text_edit.setPlainText(self._selected_entry.new_text)
            if self._status_bar:
                self._status_bar.showMessage(self._tr("history_restored"))
            self.accept()
    
    def get_selected_entry(self) -> Optional["TextHistoryEntry"]:
        """获取选中的条目"""
        return self._selected_entry
