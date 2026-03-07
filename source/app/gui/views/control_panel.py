# -*- coding: utf-8 -*-
"""
控制面板视图 - 服务器控制和访问地址
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ..constants import UIConstants

if TYPE_CHECKING:
    from ...core.config import ConfigManager
    from ..controllers.server_controller import ServerController

logger = logging.getLogger(__name__)


class ControlPanel(QWidget):
    """
    控制面板视图
    
    包含：
    - 服务器控制（IP选择、端口、启动/停止按钮）
    - 访问地址（URL显示、二维码、复制/打开按钮）
    - 连接状态显示
    """
    
    # 信号定义
    start_server_requested = pyqtSignal(str, int)    # host, port
    stop_server_requested = pyqtSignal()
    ip_changed = pyqtSignal(str)                     # selected_ip
    
    def __init__(
        self,
        config: "ConfigManager",
        server_controller: "ServerController",
        tr: Callable[[str], str],  # 翻译函数
        parent=None
    ) -> None:
        super().__init__(parent)
        
        self._config = config
        self._server_controller = server_controller
        self._tr = tr
        self._selected_ip: str = ""
        self._is_server_running = False
        
        self._init_ui()
        self._connect_signals()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # 服务器控制区域
        server_group = self._create_server_control()
        layout.addWidget(server_group)
        
        # 访问地址区域
        url_group = self._create_url_panel()
        layout.addWidget(url_group)
    
    def _create_server_control(self) -> QWidget:
        """创建服务器控制区域"""
        group = QGroupBox(self._tr("server_control"))
        layout = QHBoxLayout(group)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # IP 选择
        self._ip_label = QLabel(self._tr("ip_address"))
        self._ip_combo = QComboBox()
        self._ip_combo.setMinimumWidth(150)
        self._ip_combo.setToolTip(self._tr("select_ip"))
        
        # 端口输入
        self._port_label = QLabel(self._tr("port"))
        self._port_spin = QLineEdit("8000")
        self._port_spin.setMaximumWidth(80)
        self._port_spin.setToolTip(self._tr("port_tooltip"))
        
        # 启动/停止按钮
        self._start_btn = QPushButton(self._tr("start_server"))
        self._start_btn.setMinimumWidth(100)
        self._start_btn.clicked.connect(self._on_toggle_server)
        
        # 状态指示灯
        self._status_label = QLabel()
        self._status_label.setFixedSize(20, 20)
        self._status_label.setStyleSheet("""
            QLabel {
                background-color: #dc3545;
                border-radius: 10px;
            }
        """)
        self._status_label.setToolTip(self._tr("server_status"))
        
        # 添加到布局
        layout.addWidget(self._ip_label)
        layout.addWidget(self._ip_combo)
        layout.addWidget(self._port_label)
        layout.addWidget(self._port_spin)
        layout.addWidget(self._start_btn)
        layout.addWidget(self._status_label)
        layout.addStretch()
        
        # 下载目录
        self._dir_label = QLabel(self._tr("download_dir"))
        self._dir_edit = QLineEdit()
        self._dir_edit.setReadOnly(True)
        self._dir_edit.setMinimumWidth(200)
        
        self._dir_btn = QPushButton(self._tr("change_dir"))
        
        layout.addWidget(self._dir_label)
        layout.addWidget(self._dir_edit)
        layout.addWidget(self._dir_btn)
        
        return group
    
    def _create_url_panel(self) -> QWidget:
        """创建访问地址区域"""
        group = QGroupBox(self._tr("access_url"))
        layout = QHBoxLayout(group)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 二维码显示区域
        self._qr_label = QLabel()
        self._qr_label.setFixedSize(UIConstants.QR_CODE_SIZE, UIConstants.QR_CODE_SIZE)
        self._qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._qr_label.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
        self._qr_label.setToolTip(self._tr("scan_qr"))
        
        # 访问地址
        url_layout = QVBoxLayout()
        
        self._url_label = QLabel(self._tr("visit_url"))
        self._url_label.setStyleSheet("font-weight: bold;")
        
        self._url_display = QLineEdit()
        self._url_display.setReadOnly(True)
        self._url_display.setMinimumWidth(250)
        self._url_display.setStyleSheet("""
            QLineEdit {
                background-color: #f5f5f5;
                padding: 5px;
                border-radius: 4px;
            }
        """)
        
        self._copy_url_btn = QPushButton(self._tr("copy_url"))
        self._copy_url_btn.clicked.connect(self._copy_url)
        
        self._open_browser_btn = QPushButton(self._tr("open_browser"))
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
        
        return group
    
    def _connect_signals(self) -> None:
        """连接信号"""
        # IP 选择变化
        self._ip_combo.currentTextChanged.connect(self._on_ip_changed)
        
        # 服务器控制器信号
        self._server_controller.server_started.connect(self._on_server_started)
        self._server_controller.server_stopped.connect(self._on_server_stopped)
        self._server_controller.port_changed.connect(self._on_port_changed)
    
    def _on_toggle_server(self) -> None:
        """切换服务器状态"""
        if self._is_server_running:
            self.stop_server_requested.emit()
        else:
            host = self._ip_combo.currentText() or "0.0.0.0"
            try:
                port = int(self._port_spin.text() or 8000)
                if not (1 <= port <= 65535):
                    raise ValueError(self._tr("port_range_error"))
            except ValueError as e:
                self._start_btn.setEnabled(True)
                return
            
            self._start_btn.setEnabled(False)
            self.start_server_requested.emit(host, port)
    
    def _on_ip_changed(self, ip: str) -> None:
        """IP 选择变化"""
        self._selected_ip = ip
        self._config.set("selected_ip", ip)
        self._update_url_display()
        self.ip_changed.emit(ip)
    
    def _on_server_started(self, host: str, port: int) -> None:
        """服务器启动成功"""
        self._is_server_running = True
        self._update_server_status()
        self._update_url_display()
    
    def _on_server_stopped(self) -> None:
        """服务器已停止"""
        self._is_server_running = False
        self._update_server_status()
    
    def _on_port_changed(self, new_port: int) -> None:
        """端口变化"""
        self._port_spin.setText(str(new_port))
        self._update_url_display()
    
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
            
            # 禁用配置更改
            self._ip_combo.setEnabled(False)
            self._port_spin.setEnabled(False)
        else:
            self._status_label.setStyleSheet("""
                QLabel {
                    background-color: #dc3545;
                    border-radius: 10px;
                }
            """)
            self._start_btn.setText(self._tr("start_server"))
            self._start_btn.setEnabled(True)
            
            # 启用配置更改
            self._ip_combo.setEnabled(True)
            self._port_spin.setEnabled(True)
    
    def _update_url_display(self) -> None:
        """更新 URL 显示"""
        if self._selected_ip and self._is_server_running:
            port = self._server_controller.get_actual_port()
            url = f"http://{self._selected_ip}:{port}"
            self._url_display.setText(url)
            self._generate_qr_code(url)
        else:
            self._url_display.setText(self._tr("server_not_started"))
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
            
            from PyQt6.QtGui import QPixmap
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)
            
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.read())
            self._qr_label.setPixmap(pixmap.scaled(
                UIConstants.QR_CODE_DISPLAY_SIZE,
                UIConstants.QR_CODE_DISPLAY_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
            
        except ImportError:
            self._qr_label.setText(self._tr("install_qrcode"))
        except Exception as e:
            logger.error(f"生成二维码失败: {e}")
            self._qr_label.setText(self._tr("qr_failed"))
    
    def _copy_url(self) -> None:
        """复制 URL"""
        from PyQt6.QtWidgets import QApplication
        url = self._url_display.text()
        if url and url != self._tr("server_not_started"):
            QApplication.clipboard().setText(url)
    
    def _open_in_browser(self) -> None:
        """在浏览器中打开"""
        from PyQt6.QtCore import QUrl
        url = self._url_display.text()
        if url and url != self._tr("server_not_started"):
            QDesktopServices.openUrl(QUrl(url))
    
    def refresh_ip_list(self, ips: list[str]) -> None:
        """刷新 IP 列表"""
        current_ip = self._config.get("selected_ip")
        
        self._ip_combo.clear()
        self._ip_combo.addItems(ips)
        
        # 恢复之前选择的 IP
        if current_ip and current_ip in ips:
            self._ip_combo.setCurrentText(current_ip)
        elif ips:
            self._selected_ip = ips[0]
    
    def set_download_dir(self, path: str) -> None:
        """设置下载目录显示"""
        self._dir_edit.setText(path)
    
    def get_port(self) -> int:
        """获取当前端口"""
        return int(self._port_spin.text() or 8000)
    
    def on_dir_btn_clicked(self, callback: Callable) -> None:
        """设置目录更改回调"""
        self._dir_btn.clicked.connect(callback)
