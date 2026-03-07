# -*- coding: utf-8 -*-
"""
PyQt6 主窗口 - LAN Drop & Sync Pro 图形用户界面
"""

from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from PyQt6.QtCore import (
    QAbstractTableModel,
    Qt,
    QThread,
    QTimer,
    QUrl,
    pyqtSignal,
    pyqtSlot,
)
from PyQt6.QtGui import QAction, QDesktopServices, QDragEnterEvent, QDropEvent, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QGroupBox,
    QProgressDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStatusBar,
    QTableView,
    QToolBar,
    QTreeView,
    QVBoxLayout,
    QWidget,
)

from ..core.config import ConfigManager
from ..core.file_handler import FileHandler, format_file_size
from ..core.network import get_local_ips
from ..core.text_history import TextHistoryManager, get_text_history_manager
from .server_thread import ServerThread

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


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


class MainWindow(QMainWindow):
    """
    LAN Drop & Sync Pro 主窗口
    
    提供图形界面用于管理局域网文件和文本同步服务。
    """
    
    def __init__(self, config: ConfigManager, file_handler: FileHandler) -> None:
        """
        初始化主窗口
        
        Args:
            config: 配置管理器
            file_handler: 文件处理器
        """
        super().__init__()
        
        self._config = config
        self._file_handler = file_handler
        self._server_thread: ServerThread | None = None
        self._is_server_running = False
        self._selected_ip: str = ""
        
        # 语言设置
        self._current_lang: str = self._config.get("gui_language", "zh")
        
        # 初始化 UI
        self._init_ui()
        self._init_connections()
        self._load_settings()
        
        # 设置接受拖拽
        self.setAcceptDrops(True)
        
        # 延迟刷新 IP 列表
        QTimer.singleShot(100, self._refresh_ip_list)
    
    def _init_ui(self) -> None:
        """初始化用户界面"""
        self.setWindowTitle("LAN Drop & Sync Pro")
        self.setMinimumSize(800, 600)
        self.resize(1000, 700)
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # 顶部控制面板
        control_panel = self._create_control_panel()
        main_layout.addWidget(control_panel)
        
        # 二维码和访问地址区域
        qr_panel = self._create_qr_panel()
        main_layout.addWidget(qr_panel)
        
        # 分割器：文本区和文件列表
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # 文本同步区域
        text_group = self._create_text_group()
        splitter.addWidget(text_group)
        
        # 文件列表区域
        file_group = self._create_file_group()
        splitter.addWidget(file_group)
        
        # 设置分割比例
        splitter.setSizes([300, 300])
        main_layout.addWidget(splitter, 1)
        
        # 状态栏
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_bar.showMessage("就绪")
        
        # 创建工具栏
        self._create_toolbar()
    
    def _create_control_panel(self) -> QWidget:
        """创建控制面板"""
        panel = QWidget()
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # IP 选择
        self._ip_label = QLabel("IP 地址:")
        self._ip_combo = QComboBox()
        self._ip_combo.setMinimumWidth(150)
        self._ip_combo.setToolTip("选择要绑定的 IP 地址")
        
        # 端口输入
        self._port_label = QLabel("端口:")
        self._port_spin = QLineEdit("8000")
        self._port_spin.setMaximumWidth(80)
        self._port_spin.setToolTip("服务端口号 (1-65535)")
        
        # 启动/停止按钮
        self._start_btn = QPushButton("启动服务")
        self._start_btn.setMinimumWidth(100)
        self._start_btn.clicked.connect(self._toggle_server)
        
        # 状态指示灯
        self._status_label = QLabel()
        self._status_label.setFixedSize(20, 20)
        self._status_label.setStyleSheet("""
            QLabel {
                background-color: #dc3545;
                border-radius: 10px;
            }
        """)
        self._status_label.setToolTip("服务状态")
        
        # 添加到布局
        layout.addWidget(self._ip_label)
        layout.addWidget(self._ip_combo)
        layout.addWidget(self._port_label)
        layout.addWidget(self._port_spin)
        layout.addWidget(self._start_btn)
        layout.addWidget(self._status_label)
        layout.addStretch()
        
        # 下载目录
        self._dir_label = QLabel("同步目录:")
        self._dir_edit = QLineEdit()
        self._dir_edit.setReadOnly(True)
        self._dir_edit.setMinimumWidth(200)
        
        self._dir_btn = QPushButton("更改目录")
        self._dir_btn.clicked.connect(self._change_download_dir)
        
        layout.addWidget(self._dir_label)
        layout.addWidget(self._dir_edit)
        layout.addWidget(self._dir_btn)
        
        return panel
    
    def _create_qr_panel(self) -> QWidget:
        """创建二维码面板"""
        panel = QWidget()
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 二维码显示区域
        self._qr_label = QLabel()
        self._qr_label.setFixedSize(120, 120)
        self._qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._qr_label.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        self._qr_label.setToolTip("扫描二维码访问")
        
        # 访问地址
        url_layout = QVBoxLayout()
        
        self._url_label = QLabel("访问地址:")
        self._url_label.setStyleSheet("font-weight: bold;")
        
        self._url_display = QLineEdit()
        self._url_display.setReadOnly(True)
        self._url_display.setMinimumWidth(250)
        # 使用系统默认样式，与"接受目录"一致
        
        self._copy_url_btn = QPushButton("复制地址")
        self._copy_url_btn.clicked.connect(self._copy_url)
        
        self._open_browser_btn = QPushButton("打开浏览器")
        self._open_browser_btn.clicked.connect(self._open_in_browser)
        
        url_buttons = QHBoxLayout()
        url_buttons.addWidget(self._copy_url_btn)
        url_buttons.addWidget(self._open_browser_btn)
        
        url_layout.addWidget(self._url_label)
        url_layout.addWidget(self._url_display)
        url_layout.addLayout(url_buttons)
        url_layout.addStretch()
        
        layout.addWidget(self._qr_label)
        layout.addLayout(url_layout)
        layout.addStretch()
        
        # 客户端连接信息和设备列表
        self._conn_group = QGroupBox("连接设备")
        conn_layout = QVBoxLayout(self._conn_group)
        
        self._conn_count_label = QLabel("已连接客户端: 0")
        self._conn_status_label = QLabel("状态: 未启动")
        
        # 设备列表
        self._device_list_widget = QWidget()
        device_list_layout = QVBoxLayout(self._device_list_widget)
        device_list_layout.setContentsMargins(0, 0, 0, 0)
        
        self._device_list_label = QLabel("已连接设备:")
        self._device_list_content = QLabel("暂无设备连接")
        self._device_list_content.setWordWrap(True)
        self._device_list_content.setStyleSheet("""
            QLabel {
                background-color: #f5f5f5;
                padding: 5px;
                border-radius: 4px;
                font-size: 11px;
            }
        """)
        
        device_list_layout.addWidget(self._device_list_label)
        device_list_layout.addWidget(self._device_list_content)
        
        conn_layout.addWidget(self._conn_count_label)
        conn_layout.addWidget(self._conn_status_label)
        conn_layout.addWidget(self._device_list_widget)
        
        # 设备列表刷新定时器
        self._device_refresh_timer = QTimer(self)
        self._device_refresh_timer.timeout.connect(self._refresh_device_list)
        
        layout.addWidget(self._conn_group)
        
        return panel
    
    def _create_text_group(self) -> QWidget:
        """创建文本同步区域"""
        self._text_group = QGroupBox("共享文本 (双向实时同步)")
        layout = QVBoxLayout(self._text_group)
        
        self._text_edit = QPlainTextEdit()
        self._text_edit.setPlaceholderText("在此输入文本，将自动同步到所有连接的设备...")
        self._text_edit.textChanged.connect(self._on_text_changed)
        
        # 文本操作按钮
        text_btn_layout = QHBoxLayout()
        
        self._clear_text_btn = QPushButton("清空")
        self._clear_text_btn.clicked.connect(self._clear_text)
        
        self._copy_text_btn = QPushButton("复制")
        self._copy_text_btn.clicked.connect(self._copy_text)
        
        self._char_count_label = QLabel("0 字符")
        
        text_btn_layout.addWidget(self._clear_text_btn)
        text_btn_layout.addWidget(self._copy_text_btn)
        text_btn_layout.addStretch()
        text_btn_layout.addWidget(self._char_count_label)
        
        layout.addWidget(self._text_edit)
        layout.addLayout(text_btn_layout)
        
        return self._text_group
    
    def _create_file_group(self) -> QWidget:
        """创建文件列表区域"""
        self._file_group = QGroupBox("共享文件 (拖拽文件到此处添加)")
        layout = QVBoxLayout(self._file_group)
        
        # 文件表格
        self._file_model = FileTableModel(self._file_handler, self)
        self._file_table = QTableView()
        self._file_table.setModel(self._file_model)
        self._file_table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self._file_table.setSelectionMode(QTableView.SelectionMode.SingleSelection)
        self._file_table.setAlternatingRowColors(True)
        self._file_table.horizontalHeader().setStretchLastSection(True)
        self._file_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._file_table.customContextMenuRequested.connect(self._show_file_context_menu)
        
        # 双击打开文件
        self._file_table.doubleClicked.connect(self._open_selected_file)
        
        # 文件操作按钮
        file_btn_layout = QHBoxLayout()
        
        self._add_file_btn = QPushButton(self._tr("add_file"))
        self._add_file_btn.clicked.connect(self._add_files)
        
        self._add_folder_btn = QPushButton(self._tr("add_folder"))
        self._add_folder_btn.clicked.connect(self._add_folder)
        
        self._refresh_files_btn = QPushButton(self._tr("refresh_list"))
        self._refresh_files_btn.clicked.connect(self._refresh_file_list)
        
        self._open_dir_btn = QPushButton(self._tr("open_dir"))
        self._open_dir_btn.clicked.connect(self._open_download_dir)
        
        file_btn_layout.addWidget(self._add_file_btn)
        file_btn_layout.addWidget(self._add_folder_btn)
        file_btn_layout.addWidget(self._refresh_files_btn)
        file_btn_layout.addWidget(self._open_dir_btn)
        file_btn_layout.addStretch()
        
        layout.addWidget(self._file_table)
        layout.addLayout(file_btn_layout)
        
        return self._file_group
    
    def _create_toolbar(self) -> None:
        """创建工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # 刷新 IP
        self._refresh_ip_action = QAction("🔄 刷新 IP", self)
        self._refresh_ip_action.setToolTip("刷新可用 IP 地址列表")
        self._refresh_ip_action.triggered.connect(self._refresh_ip_list)
        toolbar.addAction(self._refresh_ip_action)
        
        toolbar.addSeparator()
        
        # === 文本相关操作 ===
        # 历史记录
        self._history_action = QAction("📋 历史记录", self)
        self._history_action.setToolTip("查看文本修改历史记录（显示每次文本变更的内容）")
        self._history_action.triggered.connect(self._show_history_dialog)
        toolbar.addAction(self._history_action)
        
        # 清空文本历史
        self._clear_text_history_action = QAction("🗑 清空历史", self)
        self._clear_text_history_action.setToolTip("清空文本修改历史记录（不清空当前文本框内容，但会清空所有设备的历史记录）")
        self._clear_text_history_action.triggered.connect(self._clear_text_history)
        toolbar.addAction(self._clear_text_history_action)
        
        # 清空当前文本
        self._clear_current_text_action = QAction("🧹 清空文本", self)
        self._clear_current_text_action.setToolTip("清空当前文本框内容（会同步到所有设备）")
        self._clear_current_text_action.triggered.connect(self._clear_current_text)
        toolbar.addAction(self._clear_current_text_action)
        
        toolbar.addSeparator()
        
        # === 文件相关操作 ===
        # 加载文件夹（重新扫描磁盘文件）
        self._rescan_files_action = QAction("📂 加载文件夹", self)
        self._rescan_files_action.setToolTip("扫描下载目录中的所有文件并加载到列表中")
        self._rescan_files_action.triggered.connect(self._rescan_files)
        toolbar.addAction(self._rescan_files_action)
        
        # 清空文件列表（只清记录，不删除文件）
        self._clear_file_list_action = QAction("📋 清空列表", self)
        self._clear_file_list_action.setToolTip("只清除文件记录，不删除真实文件（文件仍保留在磁盘上）")
        self._clear_file_list_action.triggered.connect(self._clear_file_list)
        toolbar.addAction(self._clear_file_list_action)
        
        # 删除文件（删除真实文件）
        self._delete_files_action = QAction("🗑️ 删除文件", self)
        self._delete_files_action.setToolTip("删除当前列表中的所有文件（会删除真实文件，不可恢复！仅删除列表中显示的文件）")
        self._delete_files_action.triggered.connect(self._clear_all_files)
        toolbar.addAction(self._delete_files_action)
        
        toolbar.addSeparator()
        
        # === 系统相关操作 ===
        # 重置软件
        self._reset_action = QAction("⚠️ 重置软件", self)
        self._reset_action.setToolTip("清空所有记录和当前文本（文本历史+文件列表+当前文本框），但不删除真实文件")
        self._reset_action.triggered.connect(self._reset_software)
        toolbar.addAction(self._reset_action)
        
        toolbar.addSeparator()
        
        # === 语言切换 ===
        self._lang_action = QAction("🌐 EN" if self._current_lang == "zh" else "🌐 中文", self)
        self._lang_action.setToolTip("Switch Language / 切换语言")
        self._lang_action.triggered.connect(self._toggle_language)
        toolbar.addAction(self._lang_action)
    
    def _init_connections(self) -> None:
        """初始化信号连接"""
        # IP 选择变化
        self._ip_combo.currentTextChanged.connect(self._on_ip_changed)
    
    def _load_settings(self) -> None:
        """加载设置"""
        import base64
        
        # 恢复窗口几何
        geometry_b64 = self._config.get("window_geometry")
        if geometry_b64:
            try:
                geometry_data = base64.b64decode(geometry_b64.encode('utf-8'))
                self.restoreGeometry(geometry_data)
            except Exception:
                pass  # 忽略解码错误
        
        # 恢复窗口状态
        state_b64 = self._config.get("window_state")
        if state_b64:
            try:
                state_data = base64.b64decode(state_b64.encode('utf-8'))
                self.restoreState(state_data)
            except Exception:
                pass  # 忽略解码错误
        
        # 恢复下载目录
        download_dir = self._config.get_download_dir()
        self._dir_edit.setText(str(download_dir))
        
        # 恢复端口
        port = self._config.get("port", 8000)
        self._port_spin.setText(str(port))
        
        # 恢复文本
        text = self._config.get("last_text", "")
        self._text_edit.setPlainText(text)
        self._update_char_count()
    
    def _save_settings(self) -> None:
        """保存设置"""
        import base64
        
        # 将 bytes 转换为 base64 字符串以便 JSON 序列化
        geometry_data = self.saveGeometry().data()
        geometry_b64 = base64.b64encode(geometry_data).decode('utf-8') if geometry_data else ""
        self._config.set("window_geometry", geometry_b64, save=False)
        
        state_data = self.saveState().data()
        state_b64 = base64.b64encode(state_data).decode('utf-8') if state_data else ""
        self._config.set("window_state", state_b64, save=False)
        
        self._config.set("port", int(self._port_spin.text() or 8000), save=False)
        self._config.set("selected_ip", self._selected_ip, save=False)
        self._config.set("last_text", self._text_edit.toPlainText(), save=True)
    
    def _refresh_ip_list(self) -> None:
        """刷新 IP 地址列表"""
        current_ip = self._config.get("selected_ip")
        ips = get_local_ips()
        
        self._ip_combo.clear()
        self._ip_combo.addItems(ips)
        
        # 恢复之前选择的 IP
        if current_ip and current_ip in ips:
            self._ip_combo.setCurrentText(current_ip)
        elif ips:
            self._selected_ip = ips[0]
    
    def _on_ip_changed(self, ip: str) -> None:
        """IP 选择变化处理"""
        self._selected_ip = ip
        self._config.set("selected_ip", ip)
        self._update_url_display()
    
    def _update_url_display(self) -> None:
        """更新 URL 显示"""
        if self._selected_ip and self._is_server_running:
            port = self._server_thread.get_actual_port() if self._server_thread else int(self._port_spin.text() or 8000)
            url = f"http://{self._selected_ip}:{port}"
            self._url_display.setText(url)
            self._generate_qr_code(url)
        else:
            self._url_display.setText("服务未启动")
            self._qr_label.clear()
    
    def _generate_qr_code(self, url: str) -> None:
        """生成二维码"""
        try:
            import qrcode
            from io import BytesIO
            
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=2,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            # 转换为 QPixmap
            from PyQt6.QtGui import QPixmap
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)
            
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.read())
            self._qr_label.setPixmap(pixmap.scaled(
                110, 110,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
            
        except ImportError:
            self._qr_label.setText("安装 qrcode\n以显示二维码")
        except Exception as e:
            logger.error(f"生成二维码失败: {e}")
            self._qr_label.setText("二维码\n生成失败")
    
    def _toggle_server(self) -> None:
        """切换服务器状态"""
        if self._is_server_running:
            self._stop_server()
        else:
            self._start_server()
    
    def _start_server(self) -> None:
        """启动服务器"""
        if self._is_server_running:
            return
        
        # 获取配置
        host = self._ip_combo.currentText() or "0.0.0.0"
        try:
            port = int(self._port_spin.text() or 8000)
            if not (1 <= port <= 65535):
                raise ValueError(self._tr("port_range_error"))
        except ValueError as e:
            QMessageBox.warning(self, self._tr("port_error"), str(e))
            return
        
        # 创建并启动服务线程
        self._server_thread = ServerThread(self._config, self._file_handler)
        self._server_thread.set_host_port(host, port)
        
        # 连接信号
        self._server_thread.server_started.connect(self._on_server_started)
        self._server_thread.server_stopped.connect(self._on_server_stopped)
        self._server_thread.server_error.connect(self._on_server_error)
        self._server_thread.port_changed.connect(self._on_port_changed)
        self._server_thread.text_updated.connect(self._on_text_from_web)
        self._server_thread.client_connected.connect(self._on_client_connected)
        self._server_thread.client_disconnected.connect(self._on_client_disconnected)
        self._server_thread.file_received.connect(self._on_file_received)
        
        # 启动
        self._server_thread.start()
        
        # 更新 UI
        self._start_btn.setEnabled(False)
        self._status_bar.showMessage(self._tr("status_starting"))
    
    def _stop_server(self) -> None:
        """停止服务器"""
        if not self._is_server_running or not self._server_thread:
            return
        
        self._status_bar.showMessage(self._tr("status_stopping"))
        
        # 停止服务线程
        self._server_thread.stop()
        self._server_thread = None
        
        self._is_server_running = False
        self._update_server_status()
    
    @pyqtSlot(str, int)
    def _on_server_started(self, host: str, port: int) -> None:
        """服务器启动成功"""
        self._is_server_running = True
        self._update_server_status()
        self._update_url_display()
        
        self._status_bar.showMessage(self._tr("status_started").format(host, port))
    
    @pyqtSlot()
    def _on_server_stopped(self) -> None:
        """服务器已停止"""
        self._is_server_running = False
        self._update_server_status()
        self._status_bar.showMessage(self._tr("status_stopped"))
    
    @pyqtSlot(str)
    def _on_server_error(self, error: str) -> None:
        """服务器错误"""
        self._is_server_running = False
        self._update_server_status()
        QMessageBox.critical(self, self._tr("server_error"), self._tr("server_start_failed").format(error))
        self._status_bar.showMessage(self._tr("status_error").format(error))
    
    @pyqtSlot(int)
    def _on_port_changed(self, new_port: int) -> None:
        """端口变化"""
        self._port_spin.setText(str(new_port))
        self._config.set("port", new_port)
        self._update_url_display()
    
    @pyqtSlot(str)
    def _on_text_from_web(self, text: str) -> None:
        """来自 Web 的文本更新"""
        # 阻止信号以避免循环
        self._text_edit.blockSignals(True)
        self._text_edit.setPlainText(text)
        self._text_edit.blockSignals(False)
        self._update_char_count()
    
    @pyqtSlot(int)
    def _on_client_connected(self, count: int) -> None:
        """客户端连接"""
        self._conn_count_label.setText(self._tr("connected_clients").format(count))
    
    @pyqtSlot(int)
    def _on_client_disconnected(self, count: int) -> None:
        """客户端断开"""
        self._conn_count_label.setText(self._tr("connected_clients").format(count))
        self._refresh_device_list()
    
    @pyqtSlot(dict)
    def _on_file_received(self, file_info: dict) -> None:
        """
        收到文件时的回调（自动刷新文件列表）
        
        Args:
            file_info: 文件信息字典，包含 filename, saved_path, client_id, device_name
        """
        # 刷新文件列表
        self._refresh_file_list()
        # 显示状态栏提示
        filename = file_info.get("filename", "未知文件")
        device_name = file_info.get("device_name", "未知设备")
        self._status_bar.showMessage(f"收到文件: {filename} (来自 {device_name})")
    
    def _refresh_device_list(self) -> None:
        """刷新设备列表"""
        if not self._is_server_running or not self._server_thread:
            self._device_list_content.setText(self._tr("no_devices"))
            return
        
        try:
            # 通过 API 获取设备列表
            import requests
            port = self._server_thread.get_actual_port() if self._server_thread else 8000
            response = requests.get(f"http://127.0.0.1:{port}/api/devices", timeout=2)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    devices = result.get("devices", [])
                    if not devices:
                        self._device_list_content.setText(self._tr("no_devices"))
                    else:
                        device_lines = []
                        for device in devices:
                            device_name = device.get("device_name", "Unknown")
                            device_type = device.get("device_type", "unknown")
                            client_id = device.get("client_id", "")[:12]
                            connected = "🟢" if device.get("connected") else "🔴"
                            device_lines.append(f"{connected} {device_name} ({device_type})\n   ID: {client_id}...")
                        self._device_list_content.setText("\n".join(device_lines))
                else:
                    self._device_list_content.setText(self._tr("get_device_list_failed"))
            else:
                self._device_list_content.setText(self._tr("get_device_list_failed"))
        except Exception as e:
            logger.debug(f"刷新设备列表失败: {e}")
            self._device_list_content.setText(self._tr("no_devices"))
    
    def _update_server_status(self) -> None:
        """更新服务器状态显示"""
        if self._is_server_running:
            self._status_label.setStyleSheet("""
                QLabel {
                    background-color: #28a745;
                    border-radius: 10px;
                }
            """)
            self._start_btn.setText(self._tr("stop_server"))
            self._start_btn.setEnabled(True)
            self._conn_status_label.setText(self._tr("status_running"))
            
            # 禁用配置更改
            self._ip_combo.setEnabled(False)
            self._port_spin.setEnabled(False)
            
            # 启动设备列表刷新定时器（每3秒刷新一次）
            self._device_refresh_timer.start(3000)
            # 立即刷新一次
            self._refresh_device_list()
        else:
            self._status_label.setStyleSheet("""
                QLabel {
                    background-color: #dc3545;
                    border-radius: 10px;
                }
            """)
            self._start_btn.setText(self._tr("start_server"))
            self._start_btn.setEnabled(True)
            self._conn_status_label.setText(self._tr("status_stopped"))
            self._conn_count_label.setText(self._tr("connected_clients").format(0))
            
            # 启用配置更改
            self._ip_combo.setEnabled(True)
            self._port_spin.setEnabled(True)
            
            # 停止设备列表刷新定时器
            self._device_refresh_timer.stop()
            self._device_list_content.setText(self._tr("no_devices"))
    
    def _on_text_changed(self) -> None:
        """文本变化处理"""
        import asyncio
        
        text = self._text_edit.toPlainText()
        self._update_char_count()
        
        # 获取旧文本
        old_text = self._config.get("last_text", "")
        
        # 保存文本
        self._config.set("last_text", text)
        
        # 记录历史（如果有变化）
        if old_text != text:
            history_manager = get_text_history_manager()
            history_manager.add_entry(
                old_text=old_text,
                new_text=text,
                client_id="pc_gui",
                device_name="PC客户端",
                device_type="pc",
            )
        
        # 广播到 WebSocket 客户端
        if self._is_server_running and self._server_thread:
            try:
                # 获取 WebSocket 管理器并广播
                from ..server.websocket_manager import get_websocket_manager
                ws_manager = get_websocket_manager()
                # 使用 asyncio 运行广播
                loop = self._server_thread.get_event_loop()
                if loop and loop.is_running():
                    asyncio.run_coroutine_threadsafe(
                        ws_manager.send_text_update(text, sender_id="pc_gui"),
                        loop
                    )
            except Exception as e:
                logger.error(f"广播文本失败: {e}")
    
    def _broadcast_text_to_web(self, text: str) -> None:
        """
        广播文本到 Web 客户端
        
        通过调用服务线程中的方法来安全地广播文本。
        """
        import asyncio
        
        if self._is_server_running and self._server_thread:
            try:
                from ..server.websocket_manager import get_websocket_manager
                ws_manager = get_websocket_manager()
                loop = self._server_thread.get_event_loop()
                if loop and loop.is_running():
                    asyncio.run_coroutine_threadsafe(
                        ws_manager.send_text_update(text, sender_id="pc_gui"),
                        loop
                    )
            except Exception as e:
                logger.error(f"广播文本失败: {e}")
    
    def _update_char_count(self) -> None:
        """更新字符计数"""
        count = len(self._text_edit.toPlainText())
        self._char_count_label.setText(f"{count} 字符")
    
    def _clear_text(self) -> None:
        """清空文本"""
        if self._text_edit.toPlainText():
            reply = QMessageBox.question(
                self, "确认清空",
                "确定要清空共享文本吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._text_edit.clear()
    
    def _copy_text(self) -> None:
        """复制文本"""
        text = self._text_edit.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self._status_bar.showMessage("文本已复制到剪贴板")
    
    def _copy_url(self) -> None:
        """复制 URL"""
        url = self._url_display.text()
        if url and url != "服务未启动":
            QApplication.clipboard().setText(url)
            self._status_bar.showMessage("地址已复制到剪贴板")
    
    def _open_in_browser(self) -> None:
        """在浏览器中打开"""
        url = self._url_display.text()
        if url and url != "服务未启动":
            QDesktopServices.openUrl(QUrl(url))
    
    def _change_download_dir(self) -> None:
        """更改下载目录"""
        current_dir = self._config.get_download_dir()
        new_dir = QFileDialog.getExistingDirectory(
            self, "选择下载目录",
            str(current_dir),
            QFileDialog.Option.ShowDirsOnly
        )
        
        if new_dir:
            self._config.set_download_dir(new_dir)
            self._file_handler.set_save_dir(Path(new_dir))
            self._dir_edit.setText(new_dir)
            self._refresh_file_list()
            self._status_bar.showMessage(f"下载目录已更改为: {new_dir}")
    
    def _open_download_dir(self) -> None:
        """打开下载目录"""
        download_dir = self._config.get_download_dir()
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(download_dir)))
    
    def _refresh_file_list(self) -> None:
        """刷新文件列表（只刷新模型显示，不重新扫描磁盘）"""
        # 只刷新模型，不重新扫描磁盘
        # 这样清空文件列表后不会自动恢复旧文件
        self._file_model.refresh()
    
    def _add_files(self) -> None:
        """添加文件（支持进度显示和自动重试）"""
        from app.gui.constants import ProgressConstants
        from app.core.file_handler import format_file_size
        
        files, _ = QFileDialog.getOpenFileNames(
            self, self._tr("select_files"),
            "",
            self._tr("all_files")
        )
        
        if not files:
            return
        
        # 计算总大小
        total_size = sum(Path(f).stat().st_size for f in files if Path(f).exists())
        
        # 检查是否需要警告：总大小 > 500MB
        if total_size > ProgressConstants.SIZE_WARNING_THRESHOLD:
            size_str = format_file_size(total_size)
            reply = QMessageBox.question(
                self,
                self._tr("info"),
                self._tr("file_too_large").format(size_str),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        # 检查是否需要显示进度条：总大小 > 20MB
        show_progress = total_size > ProgressConstants.PROGRESS_SIZE_THRESHOLD
        
        # 创建进度对话框（仅当满足条件时显示）
        progress = None
        if show_progress:
            progress = QProgressDialog(self._tr("copying_files"), self._tr("cancel"), 0, len(files), self)
            progress.setWindowTitle(self._tr("copying_files"))
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setMinimumDuration(500)  # 500ms后才显示
        
        added_count = 0
        failed_files = []
        
        for i, file_path in enumerate(files):
            if file_path:
                if progress:
                    progress.setValue(i)
                    progress.setLabelText(f"{self._tr('copying')}: {Path(file_path).name}")
                    if progress.wasCanceled():
                        break
                    QApplication.processEvents()  # 处理UI事件
                
                path = Path(file_path)
                # 自动重试（最多3次）
                result = None
                for retry in range(3):
                    result = self._file_handler.save_file_from_path(path)
                    if result:
                        break
                
                if result:
                    added_count += 1
                else:
                    failed_files.append(path.name)
        
        if progress:
            progress.setValue(len(files))
        
        if added_count > 0:
            self._refresh_file_list()
            # 同步到网页端
            if hasattr(self, '_file_controller') and self._file_controller:
                self._file_controller._broadcast_file_update()
            
            msg = self._tr("files_added").format(added_count)
            if failed_files:
                msg += f" ({self._tr('failed')}: {len(failed_files)})"
            self._status_bar.showMessage(msg)
        elif failed_files:
            self._status_bar.showMessage(f"{self._tr('copy_failed')}: {', '.join(failed_files[:3])}")
    
    # 注意：警告阈值已移动到 ProgressConstants.SIZE_WARNING_THRESHOLD
    
    def _add_folder(self) -> None:
        """添加文件夹（压缩为ZIP后上传）"""
        import zipfile
        from datetime import datetime
        from app.gui.constants import ProgressConstants
        
        logger.info("_add_folder 方法被调用")
        
        # 1. 选择文件夹
        folder_path = QFileDialog.getExistingDirectory(
            self, self._tr("select_folder"), ""
        )
        
        logger.info(f"选择的文件夹路径: {folder_path}")
        
        if not folder_path:
            logger.info("用户取消了文件夹选择")
            return
        
        folder = Path(folder_path)
        folder_name = folder.name
        
        # 2. 收集所有文件
        files = [f for f in folder.rglob("*") if f.is_file()]
        logger.info(f"找到 {len(files)} 个文件")
        
        if not files:
            self._status_bar.showMessage(self._tr("folder_empty"))
            return
        
        # 3. 计算文件夹大小
        total_size = sum(f.stat().st_size for f in files)
        
        # 检查是否需要显示进度条：总大小 > 20MB 或 文件数 >10
        show_progress = (
            total_size > ProgressConstants.PROGRESS_SIZE_THRESHOLD or
            len(files) > ProgressConstants.PROGRESS_FILE_COUNT_THRESHOLD
        )
        
        # 警告大文件夹（500MB）
        if total_size > ProgressConstants.SIZE_WARNING_THRESHOLD:
            size_str = format_file_size(total_size)
            reply = QMessageBox.question(
                self,
                self._tr("info"),
                self._tr("folder_too_large").format(size_str),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        # 4. 创建进度对话框（仅当满足条件时显示）
        progress = None
        if show_progress:
            progress = QProgressDialog(
                self._tr("compressing_folder"),
                self._tr("cancel"),
                0, len(files), self
            )
            progress.setWindowTitle(self._tr("compressing_folder"))
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setMinimumDuration(0)  # 立即显示
        
        # 5. 创建ZIP文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"{folder_name}_{timestamp}.zip"
        zip_path = self._file_handler.save_dir / zip_filename
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for i, file_path in enumerate(files):
                    if progress:
                        if progress.wasCanceled():
                            zip_path.unlink(missing_ok=True)
                            return
                        progress.setValue(i)
                        progress.setLabelText(
                            self._tr("compressing_file").format(file_path.name)
                        )
                        QApplication.processEvents()
                    
                    # 计算相对路径
                    arcname = file_path.relative_to(folder)
                    zf.write(file_path, arcname)
            
            if progress:
                progress.setValue(len(files))
            
            # 6. 刷新文件列表
            self._refresh_file_list()
            
            # 7. 广播更新
            if hasattr(self, '_file_controller') and self._file_controller:
                self._file_controller._broadcast_file_update()
            
            # 8. 显示成功消息
            self._status_bar.showMessage(
                self._tr("folder_upload_complete").format(zip_filename, len(files))
            )
            
        except Exception as e:
            self._status_bar.showMessage(
                self._tr("folder_upload_failed").format(str(e))
            )
            if zip_path.exists():
                zip_path.unlink()
    
    def _process_folder_drop(self, folder: Path) -> bool:
        """处理拖拽的文件夹（压缩为ZIP）"""
        import zipfile
        from datetime import datetime
        from app.gui.constants import ProgressConstants
        
        logger.info(f"_process_folder_drop 被调用，文件夹: {folder}")
        
        folder_name = folder.name
        
        # 收集所有文件
        files = [f for f in folder.rglob("*") if f.is_file()]
        logger.info(f"找到 {len(files)} 个文件")
        
        if not files:
            logger.warning("文件夹为空")
            return False
        
        # 计算总大小
        total_size = sum(f.stat().st_size for f in files)
        
        # 警告大文件夹（500MB）
        if total_size > ProgressConstants.SIZE_WARNING_THRESHOLD:
            size_str = format_file_size(total_size)
            reply = QMessageBox.question(
                self,
                self._tr("info"),
                self._tr("folder_too_large").format(size_str),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return False
        
        # 检查是否需要显示进度条：总大小 > 20MB 或 文件数 >10
        show_progress = (
            total_size > ProgressConstants.PROGRESS_SIZE_THRESHOLD or
            len(files) > ProgressConstants.PROGRESS_FILE_COUNT_THRESHOLD
        )
        
        # 创建ZIP文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"{folder_name}_{timestamp}.zip"
        zip_path = self._file_handler.save_dir / zip_filename
        logger.info(f"创建ZIP文件: {zip_path}")
        
        # 创建进度对话框（仅当满足条件时显示）
        progress = None
        if show_progress:
            progress = QProgressDialog(
                self._tr("compressing_folder"),
                self._tr("cancel"),
                0, len(files), self
            )
            progress.setWindowTitle(self._tr("compressing_folder"))
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.setMinimumDuration(0)  # 立即显示
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                for i, file_path in enumerate(files):
                    if progress:
                        if progress.wasCanceled():
                            zip_path.unlink(missing_ok=True)
                            logger.info("用户取消了压缩")
                            return False
                        progress.setValue(i)
                        progress.setLabelText(
                            self._tr("compressing_file").format(file_path.name)
                        )
                        QApplication.processEvents()
                    
                    arcname = file_path.relative_to(folder)
                    zf.write(file_path, arcname)
            
            if progress:
                progress.setValue(len(files))
            
            logger.info(f"ZIP文件创建成功: {zip_filename}")
            
            # 关键修复：更新文件处理器的元数据
            self._file_handler._add_file_metadata(zip_path)
            self._file_handler._save_file_list_state()
            logger.info(f"已更新文件元数据: {zip_filename}")
            
            return True
        except Exception as e:
            logger.error(f"创建ZIP文件失败: {e}")
            if zip_path.exists():
                zip_path.unlink()
            return False
    
    def _show_file_context_menu(self, pos) -> None:
        """显示文件上下文菜单"""
        index = self._file_table.indexAt(pos)
        if not index.isValid():
            return
        
        row = index.row()
        file_info = self._file_model.get_file_at(row)
        if not file_info:
            return
        
        menu = QMenu(self)
        
        # 打开文件
        open_action = menu.addAction("打开文件")
        open_action.triggered.connect(lambda: self._open_file_at(row))
        
        # 打开所在目录
        open_dir_action = menu.addAction("打开所在目录")
        open_dir_action.triggered.connect(lambda: self._open_file_dir_at(row))
        
        menu.addSeparator()
        
        # 删除
        delete_action = menu.addAction("删除")
        delete_action.triggered.connect(lambda: self._delete_file_at(row))
        
        menu.exec(self._file_table.viewport().mapToGlobal(pos))
    
    def _open_selected_file(self, index) -> None:
        """打开选中的文件"""
        self._open_file_at(index.row())
    
    def _open_file_at(self, row: int) -> None:
        """打开指定行的文件"""
        file_path = self._file_model.get_file_path(row)
        if file_path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(file_path)))
    
    def _open_file_dir_at(self, row: int) -> None:
        """打开文件所在目录"""
        file_path = self._file_model.get_file_path(row)
        if file_path:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(file_path.parent)))
    
    def _delete_file_at(self, row: int) -> None:
        """删除指定行的文件"""
        file_info = self._file_model.get_file_at(row)
        if not file_info:
            return
        
        reply = QMessageBox.question(
            self, self._tr("confirm_delete"),
            self._tr("confirm_delete_file").format(file_info['name']),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self._file_handler.delete_file(file_info["name"])
            if success:
                self._refresh_file_list()
                # 同步到网页端
                if hasattr(self, '_file_controller') and self._file_controller:
                    self._file_controller._broadcast_file_update()
                self._status_bar.showMessage(self._tr("file_deleted").format(file_info['name']))
    
    def _clear_text_history(self) -> None:
        """清空文本历史记录"""
        history_manager = get_text_history_manager()
        count = history_manager.get_total_count()
        
        if count == 0:
            QMessageBox.information(self, self._tr("info"), self._tr("no_text_history"))
            return
        
        reply = QMessageBox.question(
            self, self._tr("confirm_clear"),
            self._tr("confirm_clear_history").format(count),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            history_manager.clear_all()
            self._status_bar.showMessage(self._tr("history_cleared").format(count))
    
    def _clear_current_text(self) -> None:
        """清空当前文本框内容"""
        current_text = self._text_edit.toPlainText()
        if not current_text:
            QMessageBox.information(self, self._tr("info"), self._tr("textbox_already_empty"))
            return
        
        reply = QMessageBox.question(
            self, self._tr("confirm_clear"),
            self._tr("confirm_clear_textbox"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self._text_edit.clear()
            # 触发文本变更，会自动同步到其他设备
            self._on_text_changed()
            self._status_bar.showMessage(self._tr("textbox_cleared"))
    
    def _rescan_files(self) -> None:
        """重新扫描下载目录中的所有文件并加载到列表中"""
        # 调用 file_handler 的 rescan 方法
        self._file_handler.rescan()
        # 刷新文件列表显示
        self._refresh_file_list()
        # 广播更新到网页端
        if hasattr(self, '_file_controller') and self._file_controller:
            self._file_controller._broadcast_file_update()
        # 显示提示
        files = self._file_handler.get_files_list()
        self._status_bar.showMessage(self._tr("files_loaded").format(len(files)))
    
    def _clear_file_list(self) -> None:
        """清空文件列表（只清除记录，不删除真实文件）"""
        files = self._file_handler.get_files_list()
        if not files:
            QMessageBox.information(self, self._tr("info"), self._tr("file_list_already_empty"))
            return
        
        reply = QMessageBox.question(
            self, self._tr("confirm_clear"),
            self._tr("confirm_clear_file_list").format(len(files)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 只清空元数据，不重新扫描目录
            self._file_handler._files_metadata.clear()
            self._file_handler._save_file_list_state()  # 保存清空后的状态
            self._file_model.refresh()
            # 同步到网页端
            if hasattr(self, '_file_controller') and self._file_controller:
                self._file_controller._broadcast_file_update()
            self._status_bar.showMessage(self._tr("file_list_cleared").format(len(files)))
    
    def _reset_software(self) -> None:
        """重置软件 - 清空所有记录和当前文本"""
        # 清空文本历史
        history_manager = get_text_history_manager()
        text_count = history_manager.get_total_count()
        
        # 清空文件列表（不删除真实文件）
        file_count = len(self._file_handler.get_files_list())
        
        # 当前文本框内容
        current_text = self._text_edit.toPlainText()
        has_current_text = bool(current_text)
        
        if text_count == 0 and file_count == 0 and not has_current_text:
            QMessageBox.information(self, self._tr("info"), self._tr("no_records_to_clear"))
            return
        
        # 构建确认消息
        items = []
        if text_count > 0:
            items.append(self._tr("reset_text_history").format(text_count))
        if file_count > 0:
            items.append(self._tr("reset_file_records").format(file_count))
        items.append(self._tr("reset_textbox"))
        
        reply = QMessageBox.question(
            self, self._tr("confirm_reset"),
            self._tr("confirm_reset_all").format(chr(10).join(items)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 清空文本历史
            history_manager.clear_all()
            
            # 清空文件列表（只清除记录，不删除文件）
            # 只清空元数据，不重新扫描目录
            self._file_handler._files_metadata.clear()
            self._file_model.refresh()
            
            # 清空当前文本框内容
            self._text_edit.clear()
            self._on_text_changed()  # 触发同步到其他设备
            
            # 清空配置中的last_text
            self._config.set("last_text", "")
            
            self._status_bar.showMessage(self._tr("software_reset"))
    
    # 界面翻译字典
    _I18N = {
        "zh": {
            # 窗口和分组标题
            "title": "LAN Drop & Sync Pro",
            "server_control": "服务器控制",
            "shared_files": "共享文件",
            "shared_text": "共享文本",
            "devices": "已连接设备",
            "conn_devices": "连接设备",
            # 服务器控制
            "start_server": "启动服务器",
            "stop_server": "停止服务器",
            "ip_address": "IP 地址:",
            "port": "端口:",
            "select_ip": "选择 IP:",
            "download_dir": "同步目录:",
            "change_dir": "更改目录",
            "browse": "浏览...",
            # 访问地址
            "visit_url": "访问地址:",
            "copy_url": "复制地址",
            "open_browser": "打开浏览器",
            # 文件操作
            "add_file": "添加文件",
            "refresh_list": "刷新列表",
            "open_dir": "打开目录",
            # 文本操作
            "chars": "字符",
            "clear": "清空",
            "copy": "复制",
            "shared_text_full": "共享文本 (双向实时同步)",
            "shared_files_full": "共享文件 (拖拽文件到此处添加)",
            "text_placeholder": "在此输入文本，将自动同步到所有连接的设备...",
            # 工具栏按钮
            "refresh_ip": "🔄 刷新 IP",
            "history": "📋 历史记录",
            "clear_history": "🗑 清空历史",
            "clear_text": "🧹 清空文本",
            "clear_list": "📋 清空列表",
            "delete_files": "🗑️ 删除文件",
            "reset_software": "⚠️ 重置软件",
            # 状态信息
            "connected_clients": "已连接客户端: {}",
            "no_devices": "暂无设备连接",
            "no_files": "没有文件可删除",
            "status_running": "状态: 运行中",
            "status_stopped": "状态: 未启动",
            "server_not_started": "服务未启动",
            "get_device_list_failed": "获取设备列表失败",
            # 确认对话框
            "confirm_delete": "确认删除",
            "confirm_reset": "确认重置",
            "confirm_clear": "确认清空",
            "confirm_exit": "确认退出",
            "confirm_restore": "确认恢复",
            "info": "提示",
            "port_error": "端口错误",
            "server_error": "服务错误",
            # 确认消息
            "confirm_clear_text": "确定要清空共享文本吗？",
            "confirm_delete_file": "确定要删除文件 \"{}\"吗？",
            "confirm_delete_all_files": "确定要删除当前列表中的所有 {} 个文件吗？\n\n⚠️ 此操作会永久删除真实文件，不可恢复！\n（仅删除列表中显示的文件）",
            "confirm_clear_history": "确定要清空所有 {} 条文本历史记录吗？\n此操作不可撤销！",
            "confirm_clear_textbox": "确定要清空当前文本框内容吗？\n此操作会同步到所有已连接的设备！",
            "confirm_clear_file_list": "确定要清空文件列表吗？\n\n共 {} 个文件记录\n\n⚠️ 此操作只会清除记录，不会删除真实文件！\n文件仍会保留在磁盘上。",
            "confirm_reset_all": "确定要清空所有记录并重置软件吗？\n\n{}\n\n⚠️ 此操作不会删除真实文件！\n⚠️ 同时会清空远程网页设备上的内容！",
            "confirm_exit_running": "服务正在运行，确定要退出吗？",
            "confirm_restore_version": "确定要恢复到 {} 在 {} 的版本吗？",
            # 提示消息
            "no_text_history": "没有文本历史记录可清空",
            "textbox_already_empty": "当前文本框已经是空的",
            "file_list_already_empty": "文件列表已经是空的",
            "no_records_to_clear": "没有记录可清空",
            "select_history_first": "请先选择一条历史记录",
            "port_range_error": "端口号必须在1-65535 之间",
            "server_start_failed": "服务启动失败: {}",
            # 状态栏消息
            "status_ready": "就绪",
            "status_starting": "正在启动服务...",
            "status_stopping": "正在停止服务...",
            "status_started": "服务已启动: {}:{}",
            "status_stopped": "服务已停止",
            "status_error": "服务错误: {}",
            "text_copied": "文本已复制到剪贴板",
            "url_copied": "地址已复制到剪贴板",
            "dir_changed": "下载目录已更改为: {}",
            "file_added": "已添加: {}",
            "file_add_failed": "添加失败: {}",
            "file_deleted": "已删除: {}",
            "history_cleared": "已清空 {} 条文本历史记录",
            "textbox_cleared": "已清空当前文本",
            "file_list_cleared": "已清空 {} 个文件记录（真实文件未删除）",
            "files_cleared": "已清空 {} 个文件",
            "software_reset": "软件已重置",
            "history_restored": "已恢复历史版本",
            "lang_switched": "语言已切换",
            # 二维码
            "install_qrcode": "安装 qrcode\n以显示二维码",
            "qrcode_failed": "二维码\n生成失败",
            # 表头
            "header_filename": "文件名",
            "header_size": "大小",
            "header_modified": "修改时间",
            # 历史记录
            "text_history": "文本历史",
            "history_count": "共 {} 条记录",
            "restore": "恢复",
            "cancel": "取消",
            # 语言切换
            "lang_switch": "🌐 EN",
            # 重置项目
            "reset_text_history": "- 文本历史: {} 条",
            "reset_file_records": "- 文件记录: {} 条",
            "reset_textbox": "- 当前文本框: 将被清空",
            # 文件夹上传
            "add_folder": "添加文件夹",
            "select_folder": "选择要共享的文件夹",
            "compressing_folder": "正在压缩文件夹...",
            "compressing_file": "正在压缩: {}",
            "folder_upload_complete": "文件夹已上传: {} ({} 个文件)",
            "folder_upload_failed": "文件夹上传失败: {}",
            "folder_empty": "文件夹为空",
            "folder_too_large": "文件夹大小为 {}，超过 500MB，是否继续？",
            "file_too_large": "文件大小为 {}，超过 500MB，是否继续？",
            "folders_and_files_added": "已添加: {} 个文件夹, {} 个文件",
        },
        "en": {
            # Window and group titles
            "title": "LAN Drop & Sync Pro",
            "server_control": "Server Control",
            "shared_files": "Shared Files",
            "shared_text": "Shared Text",
            "devices": "Connected Devices",
            "conn_devices": "Connected Devices",
            # Server control
            "start_server": "Start Server",
            "stop_server": "Stop Server",
            "ip_address": "IP Address:",
            "port": "Port:",
            "select_ip": "Select IP:",
            "download_dir": "Sync Dir:",
            "change_dir": "Change Dir",
            "browse": "Browse...",
            # Visit URL
            "visit_url": "Visit URL:",
            "copy_url": "Copy URL",
            "open_browser": "Open Browser",
            # File operations
            "add_file": "Add File",
            "refresh_list": "Refresh",
            "open_dir": "Open Folder",
            # Text operations
            "chars": "chars",
            "clear": "Clear",
            "copy": "Copy",
            "shared_text_full": "Shared Text (Real-time Bidirectional Sync)",
            "shared_files_full": "Shared Files (Drag and Drop to Add)",
            "text_placeholder": "Enter text here, it will sync to all connected devices...",
            # Toolbar buttons
            "refresh_ip": "🔄 Refresh IP",
            "history": "📋 History",
            "clear_history": "🗑 Clear History",
            "clear_text": "🧹 Clear Text",
            "clear_list": "📋 Clear List",
            "delete_files": "🗑️ Delete Files",
            "reset_software": "⚠️ Reset Software",
            # Status messages
            "connected_clients": "Connected clients: {}",
            "no_devices": "No devices connected",
            "no_files": "No files to delete",
            "status_running": "Status: Running",
            "status_stopped": "Status: Stopped",
            "server_not_started": "Server not started",
            "get_device_list_failed": "Failed to get device list",
            # Confirm dialogs
            "confirm_delete": "Confirm Delete",
            "confirm_reset": "Confirm Reset",
            "confirm_clear": "Confirm Clear",
            "confirm_exit": "Confirm Exit",
            "confirm_restore": "Confirm Restore",
            "info": "Info",
            "port_error": "Port Error",
            "server_error": "Server Error",
            # Confirm messages
            "confirm_clear_text": "Clear shared text?",
            "confirm_delete_file": "Delete file \"{}\"?",
            "confirm_delete_all_files": "Delete all {} files in the list?\n\n⚠️ This will permanently delete real files, cannot be undone!\n(Only files shown in the list)",
            "confirm_clear_history": "Clear all {} text history records?\nThis action cannot be undone!",
            "confirm_clear_textbox": "Clear current text box?\nThis will sync to all connected devices!",
            "confirm_clear_file_list": "Clear file list?\n\n{} file records\n\n⚠️ This only clears records, real files will remain on disk!",
            "confirm_reset_all": "Clear all records and reset software?\n\n{}\n\n⚠️ This will not delete real files!\n⚠️ This will also clear content on remote web devices!",
            "confirm_exit_running": "Server is running, exit anyway?",
            "confirm_restore_version": "Restore to version from {} at {}?",
            # Info messages
            "no_text_history": "No text history to clear",
            "textbox_already_empty": "Text box is already empty",
            "file_list_already_empty": "File list is already empty",
            "no_records_to_clear": "No records to clear",
            "select_history_first": "Please select a history entry first",
            "port_range_error": "Port must be between 1-65535",
            "server_start_failed": "Server start failed: {}",
            # Status bar messages
            "status_ready": "Ready",
            "status_starting": "Starting server...",
            "status_stopping": "Stopping server...",
            "status_started": "Server started: {}:{}",
            "status_stopped": "Server stopped",
            "status_error": "Server error: {}",
            "text_copied": "Text copied to clipboard",
            "url_copied": "URL copied to clipboard",
            "dir_changed": "Download directory changed to: {}",
            "file_added": "Added: {}",
            "file_add_failed": "Add failed: {}",
            "file_deleted": "Deleted: {}",
            "history_cleared": "Cleared {} text history records",
            "textbox_cleared": "Text box cleared",
            "file_list_cleared": "Cleared {} file records (real files not deleted)",
            "files_cleared": "Cleared {} files",
            "software_reset": "Software reset",
            "history_restored": "History version restored",
            "lang_switched": "Language switched",
            # QR Code
            "install_qrcode": "Install qrcode\nto show QR code",
            "qrcode_failed": "QR code\ngeneration failed",
            # Table headers
            "header_filename": "Filename",
            "header_size": "Size",
            "header_modified": "Modified",
            # History
            "text_history": "Text History",
            "history_count": "{} records total",
            "restore": "Restore",
            "cancel": "Cancel",
            # Language switch
            "lang_switch": "🌐 中文",
            # Reset items
            "reset_text_history": "- Text history: {} records",
            "reset_file_records": "- File records: {} records",
            "reset_textbox": "- Text box: will be cleared",
            # Folder upload
            "add_folder": "Add Folder",
            "select_folder": "Select folder to share",
            "compressing_folder": "Compressing folder...",
            "compressing_file": "Compressing: {}",
            "folder_upload_complete": "Folder uploaded: {} ({} files)",
            "folder_upload_failed": "Folder upload failed: {}",
            "folder_empty": "Folder is empty",
            "folder_too_large": "Folder size is {}, exceeding 500MB. Continue?",
            "file_too_large": "File size is {}, exceeding 500MB. Continue?",
            "folders_and_files_added": "Added: {} folders, {} files",
        }
    }
    
    def _tr(self, key: str) -> str:
        """获取翻译文本"""
        return self._I18N.get(self._current_lang, {}).get(key, key)
    
    def _toggle_language(self) -> None:
        """切换界面语言"""
        if self._current_lang == "zh":
            self._current_lang = "en"
        else:
            self._current_lang = "zh"
        
        # 保存语言设置
        self._config.set("gui_language", self._current_lang)
        
        # 更新界面语言
        self._update_ui_language()
        
        self._status_bar.showMessage(self._tr("lang_switched"))
    
    def _update_ui_language(self) -> None:
        """更新界面语言"""
        # 更新语言切换按钮
        self._lang_action.setText(self._tr("lang_switch"))
        
        # 更新窗口标题
        self.setWindowTitle(self._tr("title"))
        
        # 更新控制面板标签
        if hasattr(self, '_ip_label'):
            self._ip_label.setText(self._tr("ip_address"))
        if hasattr(self, '_port_label'):
            self._port_label.setText(self._tr("port"))
        if hasattr(self, '_dir_label'):
            self._dir_label.setText(self._tr("download_dir"))
        if hasattr(self, '_dir_btn'):
            self._dir_btn.setText(self._tr("change_dir"))
        
        # 更新服务器控制按钮
        if hasattr(self, '_start_btn'):
            if self._is_server_running:
                self._start_btn.setText(self._tr("stop_server"))
            else:
                self._start_btn.setText(self._tr("start_server"))
        
        # 更新二维码面板
        if hasattr(self, '_url_label'):
            self._url_label.setText(self._tr("visit_url"))
        if hasattr(self, '_copy_url_btn'):
            self._copy_url_btn.setText(self._tr("copy_url"))
        if hasattr(self, '_open_browser_btn'):
            self._open_browser_btn.setText(self._tr("open_browser"))
        if hasattr(self, '_conn_group'):
            self._conn_group.setTitle(self._tr("conn_devices"))
        
        # 更新连接状态标签
        if hasattr(self, '_conn_count_label'):
            count = 0
            if hasattr(self, '_server_thread') and self._server_thread:
                # 使用 hasattr 检查方法是否存在，避免崩溃
                if hasattr(self._server_thread, 'get_connection_count'):
                    count = self._server_thread.get_connection_count()
                elif hasattr(self._server_thread, '_ws_manager') and self._server_thread._ws_manager:
                    count = self._server_thread._ws_manager.connection_count
            self._conn_count_label.setText(self._tr("connected_clients").format(count))
        
        if hasattr(self, '_conn_status_label'):
            if self._is_server_running:
                self._conn_status_label.setText(self._tr("status_running"))
            else:
                self._conn_status_label.setText(self._tr("status_stopped"))
        
        # 更新设备列表标签
        if hasattr(self, '_device_list_label'):
            self._device_list_label.setText(self._tr("devices"))
        if hasattr(self, '_device_list_content'):
            self._device_list_content.setText(self._tr("no_devices"))
        
        # 更新文本同步区域
        if hasattr(self, '_text_group'):
            self._text_group.setTitle(self._tr("shared_text_full"))
        if hasattr(self, '_clear_text_btn'):
            self._clear_text_btn.setText(self._tr("clear"))
        if hasattr(self, '_copy_text_btn'):
            self._copy_text_btn.setText(self._tr("copy"))
        if hasattr(self, '_text_edit'):
            self._text_edit.setPlaceholderText(self._tr("text_placeholder"))
        
        # 更新文件列表区域
        if hasattr(self, '_file_group'):
            self._file_group.setTitle(self._tr("shared_files_full"))
        if hasattr(self, '_add_file_btn'):
            self._add_file_btn.setText(self._tr("add_file"))
        if hasattr(self, '_add_folder_btn'):
            self._add_folder_btn.setText(self._tr("add_folder"))
        if hasattr(self, '_refresh_files_btn'):
            self._refresh_files_btn.setText(self._tr("refresh_list"))
        if hasattr(self, '_open_dir_btn'):
            self._open_dir_btn.setText(self._tr("open_dir"))
        
        # 更新工具栏按钮
        if hasattr(self, '_refresh_ip_action'):
            self._refresh_ip_action.setText(self._tr("refresh_ip"))
        if hasattr(self, '_history_action'):
            self._history_action.setText(self._tr("history"))
        if hasattr(self, '_clear_text_history_action'):
            self._clear_text_history_action.setText(self._tr("clear_history"))
        if hasattr(self, '_clear_current_text_action'):
            self._clear_current_text_action.setText(self._tr("clear_text"))
        if hasattr(self, '_rescan_files_action'):
            self._rescan_files_action.setText(self._tr("rescan_files"))
        if hasattr(self, '_clear_file_list_action'):
            self._clear_file_list_action.setText(self._tr("clear_list"))
        if hasattr(self, '_delete_files_action'):
            self._delete_files_action.setText(self._tr("delete_files"))
        if hasattr(self, '_reset_action'):
            self._reset_action.setText(self._tr("reset_software"))
        
        # 更新表头
        if hasattr(self, '_file_model'):
            self._file_model.set_headers([
                self._tr("header_filename"),
                self._tr("header_size"),
                self._tr("header_modified")
            ])
        
        # 更新字符计数
        self._update_char_count()
        
        # 刷新界面
        self.repaint()
    
    def _clear_all_files(self) -> None:
        """删除所有文件（删除真实文件）"""
        files = self._file_handler.get_files_list()
        if not files:
            QMessageBox.information(self, self._tr("info"), self._tr("no_files"))
            return
        
        reply = QMessageBox.question(
            self, self._tr("confirm_delete"),
            self._tr("confirm_delete_all_files").format(len(files)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            count = self._file_handler.clear_all()
            self._refresh_file_list()
            # 同步到网页端
            if hasattr(self, '_file_controller') and self._file_controller:
                self._file_controller._broadcast_file_update()
            self._status_bar.showMessage(self._tr("files_cleared").format(count))
    
    # 拖拽支持
    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        """拖拽进入事件"""
        logger.debug(f"dragEnterEvent 触发，hasUrls: {event.mimeData().hasUrls()}")
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dragMoveEvent(self, event) -> None:
        """拖拽移动事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent) -> None:
        """拖拽放下事件 - 支持文件和文件夹"""
        from app.gui.constants import ProgressConstants
        
        logger.info("dropEvent 触发")
        mime_data = event.mimeData()
        if mime_data.hasUrls():
            urls = mime_data.urls()
            logger.info(f"拖拽了 {len(urls)} 个项目")
            
            # 分离文件和文件夹
            file_paths = []
            folder_paths = []
            
            for url in urls:
                file_path = url.toLocalFile()
                if file_path:
                    path = Path(file_path)
                    if path.is_file():
                        file_paths.append(path)
                    elif path.is_dir():
                        folder_paths.append(path)
            
            # 计算文件总大小
            file_total_size = sum(f.stat().st_size for f in file_paths if f.exists())
            
            # 计算文件夹总大小
            folder_total_size = 0
            for folder_path in folder_paths:
                folder_files = [f for f in folder_path.rglob("*") if f.is_file()]
                folder_total_size += sum(f.stat().st_size for f in folder_files)
            
            # 计算总大小（用于进度条显示判断）
            total_size = file_total_size + folder_total_size
            
            # 检查是否需要显示进度条
            show_progress = total_size > ProgressConstants.PROGRESS_SIZE_THRESHOLD
            
            # 创建进度对话框（仅当满足条件时显示）
            progress = None
            if show_progress and file_paths:
                progress = QProgressDialog(
                    self._tr("copying_files"),
                    self._tr("cancel"),
                    0, len(file_paths) + len(folder_paths), self
                )
                progress.setWindowTitle(self._tr("copying_files"))
                progress.setWindowModality(Qt.WindowModality.WindowModal)
                progress.setMinimumDuration(500)
            
            files_added = 0
            folders_added = 0
            current_index = 0
            
            # 处理文件
            for file_path in file_paths:
                # 检查单个文件是否需要警告（500MB）
                file_size = file_path.stat().st_size if file_path.exists() else 0
                if file_size > ProgressConstants.SIZE_WARNING_THRESHOLD:
                    size_str = format_file_size(file_size)
                    reply = QMessageBox.question(
                        self,
                        self._tr("info"),
                        self._tr("file_too_large").format(size_str),
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if reply != QMessageBox.StandardButton.Yes:
                        current_index += 1
                        continue
                
                if progress:
                    progress.setValue(current_index)
                    progress.setLabelText(f"{self._tr('copying')}: {file_path.name}")
                    if progress.wasCanceled():
                        break
                    QApplication.processEvents()
                
                logger.info(f"处理拖拽文件: {file_path}")
                result = self._file_handler.save_file_from_path(file_path)
                if result:
                    files_added += 1
                current_index += 1
            
            # 处理文件夹
            for folder_path in folder_paths:
                if progress:
                    progress.setValue(current_index)
                    progress.setLabelText(f"{self._tr('compressing_folder')}: {folder_path.name}")
                    if progress.wasCanceled():
                        break
                    QApplication.processEvents()
                
                logger.info(f"处理拖拽文件夹: {folder_path}")
                if self._process_folder_drop(folder_path):
                    folders_added += 1
                current_index += 1
            
            if progress:
                progress.setValue(len(file_paths) + len(folder_paths))
            
            # 刷新文件列表
            if files_added > 0 or folders_added > 0:
                self._refresh_file_list()
                
                # 广播更新
                if hasattr(self, '_file_controller') and self._file_controller:
                    self._file_controller._broadcast_file_update()
                
                # 显示状态消息
                self._status_bar.showMessage(
                    self._tr("folders_and_files_added").format(folders_added, files_added)
                )
        
        event.acceptProposedAction()
    
    def closeEvent(self, event) -> None:
        """窗口关闭事件"""
        # 保存设置
        self._save_settings()
        
        # 停止服务
        if self._server_thread and self._server_thread.isRunning():
            reply = QMessageBox.question(
                self, "确认退出",
                "服务正在运行，确定要退出吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
            
            self._server_thread.stop()
            self._server_thread.wait(5000)
        
        event.accept()
    
    def _show_history_dialog(self) -> None:
        """显示文本历史记录对话框"""
        from datetime import datetime
        
        # 获取历史记录管理器
        history_manager = get_text_history_manager()
        entries = history_manager.get_entries(limit=50)
        
        # 创建对话框
        dialog = QDialog(self)
        dialog.setWindowTitle("文本历史记录")
        dialog.setMinimumSize(700, 500)
        
        layout = QVBoxLayout(dialog)
        
        # 顶部信息
        info_label = QLabel(f"共 {history_manager.get_total_count()} 条历史记录")
        layout.addWidget(info_label)
        
        # 历史记录列表
        list_widget = QListWidget()
        list_widget.setAlternatingRowColors(True)
        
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
            list_widget.addItem(item)
        
        layout.addWidget(list_widget)
        
        # 详情区域
        details_group = QGroupBox("详情")
        details_layout = QVBoxLayout(details_group)
        details_text = QPlainTextEdit()
        details_text.setReadOnly(True)
        details_text.setMaximumHeight(150)
        details_layout.addWidget(details_text)
        layout.addWidget(details_group)
        
        # 按钮区域
        button_box = QDialogButtonBox()
        restore_btn = button_box.addButton("恢复此版本", QDialogButtonBox.ButtonRole.ActionRole)
        button_box.addButton("关闭", QDialogButtonBox.ButtonRole.RejectRole)
        layout.addWidget(button_box)
        
        # 当前选中的entry
        selected_entry = [None]
        
        def on_item_clicked(current: QListWidgetItem, previous: QListWidgetItem) -> None:
            """列表项选中事件"""
            entry_id = current.data(Qt.ItemDataRole.UserRole)
            entry = history_manager.get_entry(entry_id)
            selected_entry[0] = entry
            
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
                details_text.setPlainText(details)
        
        def on_restore() -> None:
            """恢复选中的版本"""
            entry = selected_entry[0]
            if entry is None:
                QMessageBox.warning(dialog, self._tr("info"), self._tr("select_history_first"))
                return
            
            reply = QMessageBox.question(
                dialog, "确认恢复",
                f"确定要恢复到 {entry.device_name} 在 {datetime.fromtimestamp(entry.timestamp).strftime('%H:%M:%S')} 的版本吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # 恢复文本
                self._text_edit.setPlainText(entry.new_text)
                self._status_bar.showMessage(f"已恢复历史版本")
                dialog.accept()
        
        # 连接信号
        list_widget.currentItemChanged.connect(on_item_clicked)
        restore_btn.clicked.connect(on_restore)
        button_box.rejected.connect(dialog.reject)
        
        dialog.exec()
