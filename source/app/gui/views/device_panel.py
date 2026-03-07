# -*- coding: utf-8 -*-
"""
设备面板视图 - 已连接设备列表
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Callable

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QGroupBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from ..constants import UIConstants

if TYPE_CHECKING:
    from ..controllers.server_controller import ServerController

logger = logging.getLogger(__name__)


class DevicePanel(QWidget):
    """
    设备面板视图
    
    包含：
    - 已连接设备列表
    - 设备数量统计
    - 自动刷新
    """
    
    # 信号定义
    device_list_updated = pyqtSignal(list)          # 设备列表更新
    
    def __init__(
        self,
        server_controller: "ServerController",
        tr: Callable[[str], str],  # 翻译函数
        parent=None
    ) -> None:
        super().__init__(parent)
        
        self._server_controller = server_controller
        self._tr = tr
        
        # 刷新定时器
        self._refresh_timer = QTimer(self)
        self._refresh_timer.timeout.connect(self._refresh_device_list)
        
        self._init_ui()
    
    def _init_ui(self) -> None:
        """初始化 UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 设备列表区域
        self._conn_group = QGroupBox(self._tr("conn_devices"))
        group_layout = QVBoxLayout(self._conn_group)
        
        # 连接统计
        self._conn_count_label = QLabel(self._tr("connected_clients").format(0))
        self._conn_status_label = QLabel(self._tr("status_stopped"))
        
        # 设备列表显示
        self._device_list_content = QLabel(self._tr("no_devices"))
        self._device_list_content.setWordWrap(True)
        self._device_list_content.setStyleSheet("""
            QLabel {
                background-color: #f5f5f5;
                padding: 10px;
                border-radius: 4px;
                font-size: 12px;
                line-height: 1.6;
            }
        """)
        
        group_layout.addWidget(self._conn_count_label)
        group_layout.addWidget(self._conn_status_label)
        group_layout.addWidget(self._device_list_content)
        
        layout.addWidget(self._conn_group)
    
    def start_auto_refresh(self) -> None:
        """开始自动刷新"""
        self._refresh_timer.start(UIConstants.DEVICE_REFRESH_INTERVAL_MS)
        self._refresh_device_list()
    
    def stop_auto_refresh(self) -> None:
        """停止自动刷新"""
        self._refresh_timer.stop()
    
    def _refresh_device_list(self) -> None:
        """刷新设备列表"""
        if not self._server_controller.is_running():
            self._device_list_content.setText(self._tr("no_devices"))
            self._conn_count_label.setText(self._tr("connected_clients").format(0))
            return
        
        try:
            # 通过 API 获取设备列表
            import requests
            port = self._server_controller.get_actual_port()
            response = requests.get(f"http://127.0.0.1:{port}/api/devices", timeout=2)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    devices = result.get("devices", [])
                    self._update_device_display(devices)
                    self.device_list_updated.emit(devices)
                else:
                    self._device_list_content.setText(self._tr("get_device_list_failed"))
            else:
                self._device_list_content.setText(self._tr("get_device_list_failed"))
        except Exception as e:
            logger.debug(f"刷新设备列表失败: {e}")
            self._device_list_content.setText(self._tr("no_devices"))
    
    def _update_device_display(self, devices: list) -> None:
        """更新设备显示"""
        self._conn_count_label.setText(self._tr("connected_clients").format(len(devices)))
        
        if not devices:
            self._device_list_content.setText(self._tr("no_devices"))
            return
        
        device_lines = []
        for device in devices:
            device_name = device.get("device_name", "Unknown")
            device_type = device.get("device_type", "unknown")
            client_id = device.get("client_id", "")[:12]
            connected = "🟢" if device.get("connected") else "🔴"
            
            # 设备类型图标
            type_icon = self._get_device_type_icon(device_type)
            
            device_lines.append(
                f"{connected} {type_icon} {device_name} ({device_type})\n"
                f"   ID: {client_id}..."
            )
        
        self._device_list_content.setText("\n".join(device_lines))
    
    def _get_device_type_icon(self, device_type: str) -> str:
        """获取设备类型图标"""
        icons = {
            "pc": "🖥️",
            "desktop": "🖥️",
            "laptop": "💻",
            "mobile": "📱",
            "phone": "📱",
            "tablet": "📱",
            "browser": "🌐",
        }
        return icons.get(device_type.lower(), "📡")
    
    def update_status(self, is_running: bool) -> None:
        """更新服务器状态"""
        if is_running:
            self._conn_status_label.setText(self._tr("status_running"))
            self.start_auto_refresh()
        else:
            self._conn_status_label.setText(self._tr("status_stopped"))
            self.stop_auto_refresh()
            self._device_list_content.setText(self._tr("no_devices"))
            self._conn_count_label.setText(self._tr("connected_clients").format(0))
    
    def on_client_connected(self, count: int) -> None:
        """客户端连接回调"""
        self._conn_count_label.setText(self._tr("connected_clients").format(count))
        self._refresh_device_list()
    
    def on_client_disconnected(self, count: int) -> None:
        """客户端断开回调"""
        self._conn_count_label.setText(self._tr("connected_clients").format(count))
        self._refresh_device_list()
