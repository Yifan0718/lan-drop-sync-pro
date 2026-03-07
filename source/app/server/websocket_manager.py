# -*- coding: utf-8 -*-
"""
WebSocket 连接管理器 - 管理客户端连接和消息广播
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Callable

from .constants import MessageType

if TYPE_CHECKING:
    from fastapi import WebSocket

logger = logging.getLogger(__name__)


@dataclass
class ClientInfo:
    """
    客户端信息
    
    Attributes:
        client_id: 客户端唯一ID
        device_name: 设备名称
        device_type: 设备类型 (pc, phone, tablet, browser)
        connected_at: 连接时间戳
        websocket: WebSocket连接对象 (不序列化)
    """
    client_id: str
    device_name: str
    device_type: str
    connected_at: float
    websocket: WebSocket | None = None
    
    def to_dict(self, include_ws: bool = False) -> dict:
        """转换为字典"""
        result = {
            "client_id": self.client_id,
            "device_name": self.device_name,
            "device_type": self.device_type,
            "connected_at": self.connected_at,
        }
        if include_ws and self.websocket:
            result["websocket"] = self.websocket
        return result
    
    def get_display_info(self) -> dict:
        """获取用于显示的信息"""
        from datetime import datetime
        dt = datetime.fromtimestamp(self.connected_at)
        return {
            "client_id": self.client_id,
            "client_id_short": self.client_id[:12] + "..." if len(self.client_id) > 12 else self.client_id,
            "device_name": self.device_name,
            "device_type": self.device_type,
            "connected": True,  # 在 _client_info 中的设备都是在线的
            "connected_at": self.connected_at,
            "connected_time": dt.strftime("%H:%M:%S"),
            "connected_datetime": dt.strftime("%Y-%m-%d %H:%M:%S"),
        }


class WebSocketManager:
    """
    WebSocket 连接管理器
    
    管理所有活跃的 WebSocket 连接，支持消息广播和点对点发送。
    线程安全设计，支持异步操作。
    存储客户端详细信息，支持设备列表查询。
    """
    
    def __init__(self) -> None:
        """初始化 WebSocket 管理器"""
        self._connections: set[WebSocket] = set()
        self._client_info: dict[WebSocket, ClientInfo] = {}  # WebSocket -> ClientInfo映射
        self._lock = asyncio.Lock()
        self._on_get_old_text: Callable[[], str] | None = None  # 获取旧文本的回调
        
        # 回调函数
        self._on_text_received: Callable[[str], None] | None = None
        self._on_client_connected: Callable[[int], None] | None = None
        self._on_client_disconnected: Callable[[int], None] | None = None
        self._on_file_received: Callable[[dict], None] | None = None  # 收到文件时的回调
    
    def set_callbacks(
        self,
        on_text_received: Callable[[str], None] | None = None,
        on_client_connected: Callable[[int], None] | None = None,
        on_client_disconnected: Callable[[int], None] | None = None,
        on_get_old_text: Callable[[], str] | None = None,
        on_file_received: Callable[[dict], None] | None = None,
    ) -> None:
        """
        设置事件回调函数
        
        Args:
            on_text_received: 收到文本时的回调
            on_client_connected: 客户端连接时的回调
            on_client_disconnected: 客户端断开时的回调
            on_get_old_text: 获取旧文本的回调（用于历史记录）
            on_file_received: 收到文件时的回调（用于电脑端自动刷新文件列表）
        """
        # 只在参数不为 None 时才更新回调，避免覆盖已设置的回调
        if on_text_received is not None:
            self._on_text_received = on_text_received
        if on_client_connected is not None:
            self._on_client_connected = on_client_connected
        if on_client_disconnected is not None:
            self._on_client_disconnected = on_client_disconnected
        if on_get_old_text is not None:
            self._on_get_old_text = on_get_old_text
        if on_file_received is not None:
            self._on_file_received = on_file_received
    
    @property
    def connection_count(self) -> int:
        """获取当前连接数"""
        return len(self._connections)
    
    async def connect(
        self,
        websocket: WebSocket,
        client_id: str | None = None,
        device_name: str = "Unknown",
        device_type: str = "browser",
    ) -> None:
        """
        接受新的 WebSocket 连接
        
        Args:
            websocket: WebSocket 连接对象
            client_id: 客户端唯一ID
            device_name: 设备名称
            device_type: 设备类型
        """
        await websocket.accept()
        
        # 创建客户端信息
        info = ClientInfo(
            client_id=client_id or f"unknown_{id(websocket)}",
            device_name=device_name,
            device_type=device_type,
            connected_at=time.time(),
            websocket=websocket,
        )
        
        async with self._lock:
            self._connections.add(websocket)
            self._client_info[websocket] = info
            count = len(self._connections)
        
        logger.info(f"新的 WebSocket 连接: {info.device_name} ({info.client_id[:12]}...), 当前连接数: {count}")
        
        if self._on_client_connected:
            self._on_client_connected(count)
    
    async def disconnect(self, websocket: WebSocket) -> None:
        """
        断开 WebSocket 连接
        
        Args:
            websocket: 要断开的 WebSocket 连接
        """
        async with self._lock:
            self._connections.discard(websocket)
            # 获取断开连接的客户端信息（用于日志）
            info = self._client_info.pop(websocket, None)
            count = len(self._connections)
        
        if info:
            logger.info(f"WebSocket 断开: {info.device_name} ({info.client_id[:12]}...), 当前连接数: {count}")
        else:
            logger.info(f"WebSocket 断开，当前连接数: {count}")
        
        if self._on_client_disconnected:
            self._on_client_disconnected(count)
    
    def get_client_info(self, websocket: WebSocket) -> ClientInfo | None:
        """
        获取客户端信息
        
        Args:
            websocket: WebSocket 连接对象
            
        Returns:
            客户端信息，不存在则返回 None
        """
        return self._client_info.get(websocket)
    
    def get_client_info_by_id(self, client_id: str) -> ClientInfo | None:
        """
        通过客户端ID获取客户端信息
        
        Args:
            client_id: 客户端ID
            
        Returns:
            客户端信息，不存在则返回 None
        """
        for info in self._client_info.values():
            if info.client_id == client_id:
                return info
        return None
    
    def update_client_info(
        self,
        websocket: WebSocket,
        client_id: str | None = None,
        device_name: str | None = None,
        device_type: str | None = None,
    ) -> bool:
        """
        更新客户端信息
        
        Args:
            websocket: WebSocket 连接对象
            client_id: 客户端唯一ID
            device_name: 新的设备名称
            device_type: 新的设备类型
            
        Returns:
            是否更新成功
        """
        info = self._client_info.get(websocket)
        if info is None:
            return False
        
        if client_id is not None:
            info.client_id = client_id
        if device_name is not None:
            info.device_name = device_name
        if device_type is not None:
            info.device_type = device_type
        
        logger.info(f"更新客户端信息: {info.device_name} ({info.client_id[:12] if len(info.client_id) > 12 else info.client_id}...)")
        return True
    
    def get_all_clients(self) -> list[dict]:
        """
        获取所有已连接客户端的信息
        
        Returns:
            客户端信息列表
        """
        return [info.get_display_info() for info in self._client_info.values()]
    
    async def broadcast(self, message: dict) -> None:
        """
        向所有连接广播消息
        
        Args:
            message: 要广播的消息字典
        """
        if not self._connections:
            return
        
        message_json = json.dumps(message, ensure_ascii=False)
        disconnected = set()
        
        async with self._lock:
            connections = self._connections.copy()
        
        for connection in connections:
            try:
                await connection.send_text(message_json)
            except Exception as e:
                logger.warning(f"发送消息失败，将断开连接: {e}")
                disconnected.add(connection)
        
        # 清理断开的连接
        if disconnected:
            async with self._lock:
                self._connections -= disconnected
                for ws in disconnected:
                    self._client_info.pop(ws, None)
    
    async def send_text_update(self, text: str, source: str = "server", sender_id: str | None = None) -> None:
        """
        发送文本更新消息
        
        Args:
            text: 文本内容
            source: 来源标识
            sender_id: 发送者客户端ID
        """
        await self.broadcast({
            "type": MessageType.TEXT_UPDATE.value,
            "data": text,
            "source": source,
            "sender_id": sender_id,
        })
    
    async def send_file_update(self, files: list[dict]) -> None:
        """
        发送文件列表更新消息
        
        Args:
            files: 文件列表
        """
        await self.broadcast({
            "type": MessageType.FILE_LIST_UPDATE.value,
            "data": files,
        })
    
    async def send_device_list_update(self) -> None:
        """发送设备列表更新消息"""
        devices = self.get_all_clients()
        await self.broadcast({
            "type": MessageType.DEVICE_LIST_UPDATE.value,
            "data": devices,
        })
    
    async def send_notification(self, message: str, level: str = "info") -> None:
        """
        发送通知消息
        
        Args:
            message: 通知内容
            level: 通知级别 (info, warning, error, success)
        """
        await self.broadcast({
            "type": MessageType.NOTIFICATION.value,
            "data": {
                "message": message,
                "level": level,
            },
        })
    
    async def handle_message(self, websocket: WebSocket, message: str) -> None:
        """
        处理收到的 WebSocket 消息
        
        Args:
            websocket: 发送消息的 WebSocket 连接
            message: 消息内容
        """
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            msg_data = data.get("data")
            client_id = data.get("client_id")  # 获取客户端 ID
            
            # 获取客户端信息
            client_info = self.get_client_info(websocket)
            
            if msg_type == MessageType.TEXT_UPDATE.value:
                # 文本更新，广播给其他客户端并触发回调
                # 使用 sender_id 替代 source，让接收方知道是谁发送的
                await self.broadcast({
                    "type": MessageType.TEXT_UPDATE.value,
                    "data": msg_data,
                    "sender_id": client_id,  # 发送者的客户端 ID
                    "sender_name": client_info.device_name if client_info else "Unknown",
                })
                
                # 记录历史
                if client_info and self._on_get_old_text:
                    old_text = self._on_get_old_text()
                    if old_text != msg_data:  # 只有变化时才记录
                        from ..core.text_history import get_text_history_manager
                        history_manager = get_text_history_manager()
                        logger.info(f"记录历史: device={client_info.device_name}, client_id={client_info.client_id[:12]}...")
                        history_manager.add_entry(
                            old_text=old_text,
                            new_text=msg_data,
                            client_id=client_info.client_id,
                            device_name=client_info.device_name,
                            device_type=client_info.device_type,
                        )
                elif not client_info:
                    logger.warning(f"无法记录历史: client_info 为 None")
                elif not self._on_get_old_text:
                    logger.warning(f"无法记录历史: _on_get_old_text回调未设置")
                
                if self._on_text_received:
                    self._on_text_received(msg_data)
            
            elif msg_type == MessageType.CLIENT_INFO.value:
                # 客户端信息更新
                client_id = data.get("client_id")
                device_name = data.get("device_name", "Unknown")
                device_type = data.get("device_type", "browser")
                self.update_client_info(websocket, client_id, device_name, device_type)
                
                # 广播设备列表更新
                await self.send_device_list_update()
            
            elif msg_type == MessageType.PING.value:
                # 心跳响应
                await websocket.send_text(json.dumps({"type": MessageType.PONG.value}))
            
            else:
                logger.warning(f"未知的消息类型: {msg_type}")
                
        except json.JSONDecodeError:
            logger.warning(f"无效的 JSON 消息: {message[:100]}")
        except Exception as e:
            logger.error(f"处理消息失败: {e}")
    
    def get_connections_info(self) -> dict:
        """
        获取连接信息
        
        Returns:
            连接信息字典
        """
        return {
            "count": len(self._connections),
            "clients": self.get_all_clients(),
        }


# 全局单例实例
_manager_instance: WebSocketManager | None = None


def get_websocket_manager() -> WebSocketManager:
    """
    获取全局 WebSocket 管理器实例
    
    Returns:
        WebSocketManager 实例
    """
    global _manager_instance
    if _manager_instance is None:
        _manager_instance = WebSocketManager()
    return _manager_instance


def reset_websocket_manager() -> None:
    """重置全局 WebSocket 管理器实例（用于测试）"""
    global _manager_instance
    _manager_instance = None
