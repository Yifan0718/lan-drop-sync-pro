# -*- coding: utf-8 -*-
"""
WebSocket 测试
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from fastapi.testclient import TestClient

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler


class TestWebSocketConnection:
    """测试 WebSocket 连接"""
    
    def test_websocket_connect(self, test_client: TestClient) -> None:
        """测试 WebSocket 连接"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 连接成功
            pass
    
    def test_websocket_receive_initial_text(self, test_client: TestClient) -> None:
        """测试连接后接收初始文本"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始文本消息
            message = websocket.receive_text()
            data = json.loads(message)
            
            assert data["type"] == "text_update"
            assert "data" in data
            assert data["source"] == "init"
    
    def test_websocket_ping_pong(self, test_client: TestClient) -> None:
        """测试心跳"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始消息
            websocket.receive_text()
            
            # 发送 ping
            websocket.send_text(json.dumps({"type": "ping"}))
            
            # 接收 pong
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["type"] == "pong"


class TestWebSocketTextSync:
    """测试 WebSocket 文本同步"""
    
    def test_send_text_update(self, test_client: TestClient) -> None:
        """测试发送文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始消息
            websocket.receive_text()
            
            # 发送文本更新
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": "Hello from WebSocket"
            }))
            
            # 接收广播的消息
            response = websocket.receive_text()
            data = json.loads(response)
            
            assert data["type"] == "text_update"
            assert data["data"] == "Hello from WebSocket"
            assert "sender_id" in data  # 消息应包含发送者ID
    
    def test_text_update_via_api_reflects_in_websocket(
        self, 
        test_client: TestClient
    ) -> None:
        """测试通过 API 更新文本反映到 WebSocket"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始消息
            websocket.receive_text()
            
            # 通过 API 更新文本
            test_client.post(
                "/api/text",
                data={"text": "Updated via API"}
            )
            
            # WebSocket 应该收到更新
            response = websocket.receive_text()
            data = json.loads(response)
            
            assert data["type"] == "text_update"
            assert data["data"] == "Updated via API"


class TestWebSocketManager:
    """测试 WebSocket 管理器"""
    
    def test_manager_initialization(self) -> None:
        """测试管理器初始化"""
        from app.server.websocket_manager import WebSocketManager, reset_websocket_manager
        
        # 重置以确保干净状态
        reset_websocket_manager()
        
        manager = WebSocketManager()
        assert manager.connection_count == 0
    
    def test_connection_count(self, test_client: TestClient) -> None:
        """测试连接计数"""
        from app.server.app import get_app_ws_manager
        
        manager = get_app_ws_manager()
        initial_count = manager.connection_count
        
        with test_client.websocket_connect("/ws/text"):
            # 连接后计数增加
            assert manager.connection_count == initial_count + 1
        
        # 断开后计数恢复
        # 注意：断开可能需要一点时间处理
        import time
        time.sleep(0.1)
    
    def test_multiple_connections(self, test_client: TestClient) -> None:
        """测试多个连接"""
        from app.server.app import get_app_ws_manager
        
        manager = get_app_ws_manager()
        
        with test_client.websocket_connect("/ws/text") as ws1:
            count1 = manager.connection_count
            
            with test_client.websocket_connect("/ws/text") as ws2:
                count2 = manager.connection_count
                
                assert count2 > count1


class TestWebSocketBroadcast:
    """测试 WebSocket 广播"""
    
    def test_broadcast_to_multiple_clients(self, test_client: TestClient) -> None:
        """测试广播到多个客户端"""
        with test_client.websocket_connect("/ws/text") as ws1:
            # 接收初始消息
            ws1.receive_text()
            
            with test_client.websocket_connect("/ws/text") as ws2:
                # 接收初始消息
                ws2.receive_text()
                
                # 从 ws1 发送更新
                ws1.send_text(json.dumps({
                    "type": "text_update",
                    "data": "Broadcast message"
                }))
                
                # ws2 应该收到广播
                response = ws2.receive_text()
                data = json.loads(response)
                
                assert data["type"] == "text_update"
                assert data["data"] == "Broadcast message"


class TestWebSocketInvalidMessages:
    """测试 WebSocket 无效消息处理"""
    
    def test_invalid_json(self, test_client: TestClient) -> None:
        """测试无效 JSON"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始消息
            websocket.receive_text()
            
            # 发送无效 JSON
            websocket.send_text("not valid json")
            
            # 连接应该仍然存活（服务器不应该断开）
            # 发送一个有效消息测试
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_unknown_message_type(self, test_client: TestClient) -> None:
        """测试未知消息类型"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始消息
            websocket.receive_text()
            
            # 发送未知类型
            websocket.send_text(json.dumps({
                "type": "unknown_type",
                "data": "some data"
            }))
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"


class TestClientInfo:
    """测试 ClientInfo 数据类"""
    
    def test_client_info_creation(self) -> None:
        """测试创建客户端信息"""
        from app.server.websocket_manager import ClientInfo
        
        info = ClientInfo(
            client_id="test-client-123",
            device_name="Test Device",
            device_type="mobile",
            connected_at=1234567890.0
        )
        
        assert info.client_id == "test-client-123"
        assert info.device_name == "Test Device"
        assert info.device_type == "mobile"
        assert info.connected_at == 1234567890.0
    
    def test_client_info_to_dict(self) -> None:
        """测试客户端信息转字典"""
        from app.server.websocket_manager import ClientInfo
        
        info = ClientInfo(
            client_id="test-client",
            device_name="Device",
            device_type="pc",
            connected_at=1234567890.0
        )
        
        data = info.to_dict()
        
        assert data["client_id"] == "test-client"
        assert data["device_name"] == "Device"
        assert data["device_type"] == "pc"
        assert "websocket" not in data  # 默认不包含
    
    def test_client_info_to_dict_with_websocket(self) -> None:
        """测试客户端信息转字典包含 websocket"""
        from app.server.websocket_manager import ClientInfo
        from unittest.mock import MagicMock
        
        mock_ws = MagicMock()
        info = ClientInfo(
            client_id="test-client",
            device_name="Device",
            device_type="browser",
            connected_at=1234567890.0,
            websocket=mock_ws
        )
        
        data = info.to_dict(include_ws=True)
        
        assert "websocket" in data
        assert data["websocket"] == mock_ws
    
    def test_client_info_get_display_info(self) -> None:
        """测试获取显示信息"""
        from app.server.websocket_manager import ClientInfo
        
        info = ClientInfo(
            client_id="very-long-client-id-12345678",
            device_name="Display Test",
            device_type="tablet",
            connected_at=1234567890.0
        )
        
        display = info.get_display_info()
        
        assert display["client_id"] == "very-long-client-id-12345678"
        assert "client_id_short" in display
        assert display["device_name"] == "Display Test"
        assert "connected_time" in display
        assert "connected_datetime" in display


class TestWebSocketManagerAdvanced:
    """测试 WebSocket 管理器高级功能"""
    
    def test_set_callbacks(self) -> None:
        """测试设置回调函数"""
        from app.server.websocket_manager import WebSocketManager, reset_websocket_manager
        
        reset_websocket_manager()
        manager = WebSocketManager()
        
        # 设置回调
        on_text = lambda x: None
        on_connect = lambda x: None
        on_disconnect = lambda x: None
        on_get_old = lambda: "old text"
        
        manager.set_callbacks(
            on_text_received=on_text,
            on_client_connected=on_connect,
            on_client_disconnected=on_disconnect,
            on_get_old_text=on_get_old
        )
        
        assert manager._on_text_received == on_text
        assert manager._on_client_connected == on_connect
        assert manager._on_client_disconnected == on_disconnect
        assert manager._on_get_old_text == on_get_old
    
    def test_set_callbacks_partial(self) -> None:
        """测试部分设置回调函数"""
        from app.server.websocket_manager import WebSocketManager, reset_websocket_manager
        
        reset_websocket_manager()
        manager = WebSocketManager()
        
        # 先设置一个回调
        manager._on_text_received = lambda x: x
        
        # 只更新另一个回调
        manager.set_callbacks(on_client_connected=lambda x: x)
        
        # 原来的回调应该保留
        assert manager._on_text_received is not None
    
    def test_get_client_info_by_id(self, test_client: TestClient) -> None:
        """测试通过 ID 获取客户端信息"""
        from app.server.app import get_app_ws_manager
        import time
        
        manager = get_app_ws_manager()
        
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送客户端信息
            websocket.send_text(json.dumps({
                "type": "client_info",
                "client_id": "test-id-lookup",
                "device_name": "Lookup Test",
                "device_type": "pc"
            }))
            
            # 等待处理
            time.sleep(0.1)
            
            # 通过 ID 查找
            info = manager.get_client_info_by_id("test-id-lookup")
            assert info is not None
            assert info.device_name == "Lookup Test"
    
    def test_get_client_info_by_id_not_found(self) -> None:
        """测试通过 ID 获取不存在的客户端"""
        from app.server.websocket_manager import WebSocketManager, reset_websocket_manager
        
        reset_websocket_manager()
        manager = WebSocketManager()
        
        info = manager.get_client_info_by_id("nonexistent-id")
        assert info is None
    
    def test_update_client_info(self, test_client: TestClient) -> None:
        """测试更新客户端信息"""
        from app.server.app import get_app_ws_manager
        import time
        
        manager = get_app_ws_manager()
        
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送初始信息
            websocket.send_text(json.dumps({
                "type": "client_info",
                "client_id": "update-test-id",
                "device_name": "Original Name",
                "device_type": "browser"
            }))
            
            # 等待处理
            time.sleep(0.1)
            
            # 获取 websocket 对象
            info = manager.get_client_info_by_id("update-test-id")
            assert info is not None
            
            ws = info.websocket
            
            # 更新信息
            result = manager.update_client_info(
                ws,
                device_name="Updated Name",
                device_type="mobile"
            )
            
            assert result is True
            assert info.device_name == "Updated Name"
            assert info.device_type == "mobile"
    def test_update_client_info_nonexistent(self) -> None:
        """测试更新不存在的客户端信息"""
        from app.server.websocket_manager import WebSocketManager, reset_websocket_manager
        from unittest.mock import MagicMock
        
        reset_websocket_manager()
        manager = WebSocketManager()
        
        # 使用假的 websocket
        fake_ws = MagicMock()
        result = manager.update_client_info(fake_ws, device_name="Test")
        
        assert result is False
    
    def test_get_all_clients(self, test_client: TestClient) -> None:
        """测试获取所有客户端"""
        import time
        from app.server.app import get_app_ws_manager
        
        manager = get_app_ws_manager()
        
        with test_client.websocket_connect("/ws/text") as ws1:
            ws1.receive_text()
            ws1.send_text(json.dumps({
                "type": "client_info",
                "client_id": "client-1",
                "device_name": "Device 1",
                "device_type": "pc"
            }))
            time.sleep(0.1)  # 等待消息处理
            
            with test_client.websocket_connect("/ws/text") as ws2:
                ws2.receive_text()
                ws2.send_text(json.dumps({
                    "type": "client_info",
                    "client_id": "client-2",
                    "device_name": "Device 2",
                    "device_type": "mobile"
                }))
                time.sleep(0.1)  # 等待消息处理
                
                clients = manager.get_all_clients()
                
                # 应该至少有 2 个客户端
                assert len(clients) >= 2
                client_ids = [c["client_id"] for c in clients]
                # 检查至少有一个已注册的客户端
                assert "client-1" in client_ids or "client-2" in client_ids


class TestWebSocketMessageTypes:
    """测试各种 WebSocket 消息类型"""
    
    def test_client_info_message(self, test_client: TestClient) -> None:
        """测试客户端信息消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送客户端信息
            websocket.send_text(json.dumps({
                "type": "client_info",
                "client_id": "info-test-id",
                "device_name": "Info Test Device",
                "device_type": "tablet"
            }))
            
            # 可能会收到 device_list_update 消息，            # 消费它
            try:
                msg = websocket.receive_text()
                data = json.loads(msg)
                if data.get("type") == "device_list_update":
                    pass  # 消费这个消息
                else:
                    pass  # 其他消息也接受
            except:
                pass
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_text_update_with_client_id(self, test_client: TestClient) -> None:
        """测试带客户端 ID 的文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送带客户端 ID 的文本更新
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": "Text with client ID",
                "client_id": "sender-123"
            }))
            
            # 应该收到广播
            response = websocket.receive_text()
            data = json.loads(response)
            
            assert data["type"] == "text_update"
            assert data["data"] == "Text with client ID"


class TestWebSocketConnectionExtended:
    """扩展测试 WebSocket 连接"""
    
    def test_websocket_reconnect(self, test_client: TestClient) -> None:
        """测试 WebSocket 重连"""
        # 第一次连接
        with test_client.websocket_connect("/ws/text") as ws1:
            ws1.receive_text()
            ws1.send_text(json.dumps({"type": "ping"}))
            response = ws1.receive_text()
            assert json.loads(response)["type"] == "pong"
        
        # 第二次连接
        with test_client.websocket_connect("/ws/text") as ws2:
            ws2.receive_text()
            ws2.send_text(json.dumps({"type": "ping"}))
            response = ws2.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_websocket_send_empty_message(self, test_client: TestClient) -> None:
        """测试发送空消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送空消息
            websocket.send_text("")
            
            # 连接可能关闭或忽略消息
            # 这里只测试不会崩溃
    
    def test_websocket_send_large_message(self, test_client: TestClient) -> None:
        """测试发送大消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送大文本
            large_text = "x" * 10000
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": large_text
            }))
            
            # 应该收到广播
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["type"] == "text_update"
            assert len(data["data"]) == 10000


class TestClientInfoExtended:
    """扩展测试客户端信息"""
    
    def _consume_device_list_update(self, websocket) -> None:
        """消费可能的 device_list_update 消息"""
        try:
            msg = websocket.receive_text()
            data = json.loads(msg)
            if data.get("type") != "device_list_update":
                # 如果不是 device_list_update，可能是其他消息
                pass
        except:
            pass
    
    def test_client_info_with_unicode_device_name(self, test_client: TestClient) -> None:
        """测试 Unicode 设备名称"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "type": "client_info",
                "client_id": "unicode-test",
                "device_name": "测试设备🌍",
                "device_type": "mobile"
            }))
            
            # 消费可能的 device_list_update
            self._consume_device_list_update(websocket)
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_client_info_with_empty_device_name(self, test_client: TestClient) -> None:
        """测试空设备名称"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "type": "client_info",
                "client_id": "empty-name-test",
                "device_name": "",
                "device_type": "desktop"
            }))
            
            # 消费可能的 device_list_update
            self._consume_device_list_update(websocket)
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_client_info_with_long_device_name(self, test_client: TestClient) -> None:
        """测试长设备名称"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            long_name = "a" * 500
            websocket.send_text(json.dumps({
                "type": "client_info",
                "client_id": "long-name-test",
                "device_name": long_name,
                "device_type": "desktop"
            }))
            
            # 消费可能的 device_list_update
            self._consume_device_list_update(websocket)
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_client_info_with_various_device_types(self, test_client: TestClient) -> None:
        """测试各种设备类型"""
        device_types = ["desktop", "mobile", "tablet", "unknown", "custom_type"]
        
        for device_type in device_types:
            with test_client.websocket_connect("/ws/text") as websocket:
                websocket.receive_text()
                
                websocket.send_text(json.dumps({
                    "type": "client_info",
                    "client_id": f"type-test-{device_type}",
                    "device_name": "Test Device",
                    "device_type": device_type
                }))
                
                # 消费可能的 device_list_update
                self._consume_device_list_update(websocket)
                
                websocket.send_text(json.dumps({"type": "ping"}))
                response = websocket.receive_text()
                assert json.loads(response)["type"] == "pong"


class TestWebSocketManagerExtended:
    """扩展测试 WebSocket 管理器"""
    
    def test_manager_get_all_clients_empty(self) -> None:
        """测试获取空客户端列表"""
        from app.server.websocket_manager import WebSocketManager
        
        manager = WebSocketManager()
        clients = manager.get_all_clients()
        assert clients == []
    
    def test_manager_get_client_info_by_id_empty(self) -> None:
        """测试获取不存在的客户端信息"""
        from app.server.websocket_manager import WebSocketManager
        
        manager = WebSocketManager()
        info = manager.get_client_info_by_id("nonexistent-id")
        assert info is None
    
    def test_manager_update_nonexistent_client(self) -> None:
        """测试更新不存在的客户端"""
        from app.server.websocket_manager import WebSocketManager
        
        manager = WebSocketManager()
        # 应该不会崩溃
        manager.update_client_info("nonexistent-id", device_name="Test")
    
    def test_manager_set_all_callbacks(self) -> None:
        """测试设置所有回调"""
        from app.server.websocket_manager import WebSocketManager
        
        manager = WebSocketManager()
        
        def on_text_received(text): pass
        def on_client_connected(count): pass
        def on_client_disconnected(count): pass
        def on_get_old_text(): return ""
        def on_file_received(file_info): pass
        
        manager.set_callbacks(
            on_text_received=on_text_received,
            on_client_connected=on_client_connected,
            on_client_disconnected=on_client_disconnected,
            on_get_old_text=on_get_old_text,
            on_file_received=on_file_received
        )
        
        # 回调应该已设置
        assert manager._on_text_received is not None
        assert manager._on_client_connected is not None
        assert manager._on_client_disconnected is not None
        assert manager._on_get_old_text is not None
        assert manager._on_file_received is not None


class TestWebSocketBroadcastExtended:
    """扩展测试 WebSocket 广播"""
    
    def test_broadcast_to_single_client(self, test_client: TestClient) -> None:
        """测试向单个客户端广播"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送文本更新会触发广播
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": "Single client broadcast"
            }))
            
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["type"] == "text_update"
    
    def test_broadcast_unicode_text(self, test_client: TestClient) -> None:
        """测试广播 Unicode 文本"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            unicode_text = "你好世界🌍Hello!"
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": unicode_text
            }))
            
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["data"] == unicode_text


class TestWebSocketMessageTypesExtended:
    """扩展测试 WebSocket 消息类型"""
    
    def test_multiple_ping_pong(self, test_client: TestClient) -> None:
        """测试多次心跳"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            for i in range(5):
                websocket.send_text(json.dumps({"type": "ping"}))
                response = websocket.receive_text()
                assert json.loads(response)["type"] == "pong"
    
    def test_text_update_with_special_characters(self, test_client: TestClient) -> None:
        """测试包含特殊字符的文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            special_text = "<html>&\"'\\n\\t</html>"
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": special_text
            }))
            
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["data"] == special_text
    
    def test_text_update_with_newlines(self, test_client: TestClient) -> None:
        """测试包含换行符的文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            multiline_text = "line1\nline2\r\nline3"
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": multiline_text
            }))
            
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["data"] == multiline_text
    
    def test_empty_text_update(self, test_client: TestClient) -> None:
        """测试空文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": ""
            }))
            
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["data"] == ""


class TestWebSocketInvalidMessagesExtended:
    """扩展测试无效消息处理"""
    
    def test_message_with_missing_type(self, test_client: TestClient) -> None:
        """测试缺少类型的消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "data": "some data"
            }))
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_message_with_unknown_type(self, test_client: TestClient) -> None:
        """测试未知类型的消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "type": "unknown_type",
                "data": "some data"
            }))
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_message_with_invalid_json_structure(self, test_client: TestClient) -> None:
        """测试无效 JSON 结构"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送 JSON 数组而不是对象
            websocket.send_text(json.dumps(["type", "ping"]))
            
            # 连接应该仍然存活
            websocket.send_text(json.dumps({"type": "ping"}))
            response = websocket.receive_text()
            assert json.loads(response)["type"] == "pong"
    
    def test_message_with_extra_fields(self, test_client: TestClient) -> None:
        """测试包含额外字段的消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": "test",
                "extra_field": "extra_value",
                "another_field": 123
            }))
            
            # 应该正常处理
            response = websocket.receive_text()
            data = json.loads(response)
            assert data["type"] == "text_update"
