# -*- coding: utf-8 -*-
"""
文件面板视图 - 文件列表区域
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QMenu,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from ...core.file_handler import FileHandler
    from ..controllers.file_controller import FileController
    from ..file_table_model import FileTableModel

logger = logging.getLogger(__name__)


class FilePanel(QWidget):
    """
    文件面板视图
    
    包含：
    - 文件列表表格
    - 添加/刷新/打开目录按钮
    - 右键菜单（打开、删除）
    """
    
    # 信号定义
    file_selected = pyqtSignal(Path)                # 文件选中
    files_dropped = pyqtSignal(list)                # 文件拖放
    
    def __init__(
        self,
        file_handler: "FileHandler",
        file_controller: "FileController",
        file_model: "FileTableModel",
        tr: Callable[[str], str],  # 翻译函数
        parent=None
    ) -> None:
        super().__init__(parent)
        
        self._file_handler = file_handler
        self._file_controller = file_controller
        self._file_model = file_model
        self._tr = tr
        
        self._init_ui()
        self._connect_signals()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 文件列表区域
        self._file_group = QGroupBox(self._tr("shared_files_full"))
        group_layout = QVBoxLayout(self._file_group)
        
        # 文件表格
        self._file_table = QTableView()
        self._file_table.setModel(self._file_model)
        self._file_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self._file_table.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        self._file_table.setAlternatingRowColors(True)
        self._file_table.horizontalHeader().setStretchLastSection(True)
        self._file_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._file_table.customContextMenuRequested.connect(self._show_context_menu)
        
        # 双击打开文件
        self._file_table.doubleClicked.connect(self._open_selected_file)
        
        # 文件操作按钮
        btn_layout = QHBoxLayout()
        
        self._add_btn = QPushButton(self._tr("add_file"))
        self._add_btn.clicked.connect(self._add_files)
        
        self._refresh_btn = QPushButton(self._tr("refresh_list"))
        self._refresh_btn.clicked.connect(self._refresh_file_list)
        
        self._open_dir_btn = QPushButton(self._tr("open_dir"))
        self._open_dir_btn.clicked.connect(self._open_download_dir)
        
        btn_layout.addWidget(self._add_btn)
        btn_layout.addWidget(self._refresh_btn)
        btn_layout.addWidget(self._open_dir_btn)
        btn_layout.addStretch()
        
        group_layout.addWidget(self._file_table)
        group_layout.addLayout(btn_layout)
        
        layout.addWidget(self._file_group)
    
    def _connect_signals(self) -> None:
        """连接信号"""
        # 文件控制器信号
        self._file_controller.file_list_changed.connect(self._refresh_file_list)
    
    def _show_context_menu(self, pos) -> None:
        """显示右键菜单"""
        index = self._file_table.indexAt(pos)
        if not index.isValid():
            return
        
        row = index.row()
        file_info = self._file_model.get_file_at(row)
        if not file_info:
            return
        
        menu = QMenu(self)
        
        # 打开文件
        open_action = menu.addAction(self._tr("open_file"))
        open_action.triggered.connect(lambda: self._open_file_at(row))
        
        # 打开所在目录
        open_dir_action = menu.addAction(self._tr("open_file_dir"))
        open_dir_action.triggered.connect(lambda: self._open_file_dir_at(row))
        
        menu.addSeparator()
        
        # 删除
        delete_action = menu.addAction(self._tr("delete"))
        delete_action.triggered.connect(lambda: self._delete_file_at(row))
        
        menu.exec(self._file_table.viewport().mapToGlobal(pos))
    
    def _open_selected_file(self, index) -> None:
        """打开选中的文件"""
        self._open_file_at(index.row())
    
    def _open_file_at(self, row: int) -> None:
        """打开指定行的文件"""
        file_path = self._file_model.get_file_path(row)
        if file_path:
            QDesktopServices.openUrl(Qt.QUrl.fromLocalFile(str(file_path)))
    
    def _open_file_dir_at(self, row: int) -> None:
        """打开文件所在目录"""
        file_path = self._file_model.get_file_path(row)
        if file_path:
            QDesktopServices.openUrl(Qt.QUrl.fromLocalFile(str(file_path.parent)))
    
    def _delete_file_at(self, row: int) -> None:
        """删除指定行的文件"""
        file_info = self._file_model.get_file_at(row)
        if not file_info:
            return
        
        reply = QMessageBox.question(
            self,
            self._tr("confirm_delete"),
            self._tr("confirm_delete_file").format(file_info['name']),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self._file_controller.delete_file(file_info["name"])
            if success:
                self._refresh_file_list()
    
    def _add_files(self) -> None:
        """添加文件"""
        from PyQt6.QtWidgets import QFileDialog
        
        files, _ = QFileDialog.getOpenFileNames(
            self,
            self._tr("select_files"),
            "",
            self._tr("all_files")
        )
        
        for file_path in files:
            if file_path:
                path = Path(file_path)
                self._file_controller.add_file_from_path(path)
        
        self._refresh_file_list()
    
    def _refresh_file_list(self) -> None:
        """刷新文件列表"""
        self._file_model.refresh()
    
    def _open_download_dir(self) -> None:
        """打开下载目录"""
        download_dir = self._file_handler.save_dir
        QDesktopServices.openUrl(Qt.QUrl.fromLocalFile(str(download_dir)))
    
    def refresh(self) -> None:
        """刷新面板"""
        self._refresh_file_list()
