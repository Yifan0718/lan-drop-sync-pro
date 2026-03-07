# -*- coding: utf-8 -*-
"""
文本面板视图 - 文本同步区域
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QApplication,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from ..controllers.text_controller import TextController

logger = logging.getLogger(__name__)


class TextPanel(QWidget):
    """
    文本面板视图
    
    包含：
    - 文本编辑区域
    - 字符计数
    - 清空/复制按钮
    """
    
    # 信号定义
    text_changed = pyqtSignal(str)              # 文本内容变化
    
    def __init__(
        self,
        text_controller: "TextController",
        tr: Callable[[str], str],  # 翻译函数
        parent=None
    ) -> None:
        super().__init__(parent)
        
        self._text_controller = text_controller
        self._tr = tr
        self._is_external_update = False  # 标记是否为外部更新
        
        self._init_ui()
        self._connect_signals()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 文本同步区域
        self._text_group = QGroupBox(self._tr("shared_text_full"))
        group_layout = QVBoxLayout(self._text_group)
        
        # 文本编辑框
        self._text_edit = QPlainTextEdit()
        self._text_edit.setPlaceholderText(self._tr("text_placeholder"))
        self._text_edit.textChanged.connect(self._on_text_changed)
        
        # 文本操作按钮
        btn_layout = QHBoxLayout()
        
        self._clear_btn = QPushButton(self._tr("clear"))
        self._clear_btn.clicked.connect(self._clear_text)
        
        self._copy_btn = QPushButton(self._tr("copy"))
        self._copy_btn.clicked.connect(self._copy_text)
        
        self._char_count_label = QLabel("0 " + self._tr("chars"))
        
        btn_layout.addWidget(self._clear_btn)
        btn_layout.addWidget(self._copy_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self._char_count_label)
        
        group_layout.addWidget(self._text_edit)
        group_layout.addLayout(btn_layout)
        
        layout.addWidget(self._text_group)
    
    def _connect_signals(self) -> None:
        """连接信号"""
        # 监听控制器的文本更新信号
        self._text_controller.text_updated.connect(self._on_external_text_update)
    
    def _on_text_changed(self) -> None:
        """文本变化处理"""
        if self._is_external_update:
            return
        
        text = self._text_edit.toPlainText()
        self._update_char_count()
        
        # 通知控制器
        self._text_controller.update_text(text, "pc_gui")
        self.text_changed.emit(text)
    
    def _on_external_text_update(self, text: str) -> None:
        """外部文本更新（来自 WebSocket）"""
        self._is_external_update = True
        self._text_edit.setPlainText(text)
        self._update_char_count()
        self._is_external_update = False
    
    def _update_char_count(self) -> None:
        """更新字符计数"""
        count = len(self._text_edit.toPlainText())
        self._char_count_label.setText(f"{count} {self._tr('chars')}")
    
    def _clear_text(self) -> None:
        """清空文本"""
        if self._text_edit.toPlainText():
            self._text_edit.clear()
            self._text_controller.clear_text()
    
    def _copy_text(self) -> None:
        """复制文本"""
        text = self._text_edit.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
    
    def set_text(self, text: str) -> None:
        """设置文本（不触发信号）"""
        self._is_external_update = True
        self._text_edit.setPlainText(text)
        self._update_char_count()
        self._is_external_update = False
    
    def get_text(self) -> str:
        """获取当前文本"""
        return self._text_edit.toPlainText()
