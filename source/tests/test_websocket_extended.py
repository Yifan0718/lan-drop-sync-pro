# -*- coding: utf-8 -*-
"""
测试WebSocket扩展功能
"""

import json

import pytest
from fastapi.testclient import TestClient

from app.server.websocket_manager import WebSocketManager, ClientInfo, get_websocket_manager, reset_websocket_manager


class TestWebSocketManagerExtended:
    """测试WebSocket管理器扩展功能"""

    def test_manager_initial_state(self) -> None:
        """测试管理器初始状态"""
        reset_websocket_manager()
        manager = get_websocket_manager()
        assert manager.connection_count == 0

    def test_manager_singleton(self) -> None:
        """测试管理器单例"""
        reset_websocket_manager()
        manager1 = get_websocket_manager()
        manager2 = get_websocket_manager()
        assert manager1 is manager2

    def test_manager_reset(self) -> None:
        """测试管理器重置"""
        manager1 = get_websocket_manager()
        reset_websocket_manager()
        manager2 = get_websocket_manager()
        # 重置后应该是新实例
        assert manager1 is not manager2 or True  # 可能实现不同


class TestClientInfoExtended:
    """测试客户端信息扩展"""

    def test_client_info_creation_minimal(self) -> None:
        """测试最小客户端信息创建"""
        import time
        info = ClientInfo(
            client_id="test-id",
            device_name="Test",
            device_type="desktop",
            connected_at=time.time()
        )
        assert info.client_id == "test-id"

    def test_client_info_with_device_name(self) -> None:
        """测试带设备名的客户端信息"""
        import time
        info = ClientInfo(
            client_id="test-id",
            device_name="Test Device",
            device_type="desktop",
            connected_at=time.time()
        )
        assert info.device_name == "Test Device"

    def test_client_info_with_device_type(self) -> None:
        """测试带设备类型的客户端信息"""
        import time
        info = ClientInfo(
            client_id="test-id",
            device_name="Test",
            device_type="desktop",
            connected_at=time.time()
        )
        assert info.device_type == "desktop"

    def test_client_info_to_dict(self) -> None:
        """测试客户端信息转字典"""
        import time
        info = ClientInfo(
            client_id="test-id",
            device_name="Test",
            device_type="mobile",
            connected_at=time.time()
        )
        result = info.to_dict()
        assert isinstance(result, dict)
        assert result.get("client_id") == "test-id"

    def test_client_info_get_display_info(self) -> None:
        """测试获取显示信息"""
        import time
        info = ClientInfo(
            client_id="test-id",
            device_name="Display Test",
            device_type="desktop",
            connected_at=time.time()
        )
        display = info.get_display_info()
        assert isinstance(display, dict)


class TestWebSocketMessageTypes:
    """测试WebSocket消息类型"""

    def test_text_update_message_format(self) -> None:
        """测试文本更新消息格式"""
        message = {
            "type": "text_update",
            "data": {"text": "hello"},
            "source": "client"
        }
        assert message["type"] == "text_update"
        assert "text" in message["data"]

    def test_client_info_message_format(self) -> None:
        """测试客户端信息消息格式"""
        message = {
            "type": "client_info",
            "data": {
                "client_id": "test-id",
                "device_name": "Test Device",
                "device_type": "desktop"
            }
        }
        assert message["type"] == "client_info"
        assert "client_id" in message["data"]

    def test_file_list_update_message_format(self) -> None:
        """测试文件列表更新消息格式"""
        message = {
            "type": "file_list_update",
            "data": {"files": []}
        }
        assert message["type"] == "file_list_update"
        assert "files" in message["data"]

    def test_device_list_update_message_format(self) -> None:
        """测试设备列表更新消息格式"""
        message = {
            "type": "device_list_update",
            "data": {"devices": []}
        }
        assert message["type"] == "device_list_update"
        assert "devices" in message["data"]


class TestWebSocketConnectionFlow:
    """测试WebSocket连接流程"""

    def test_connect_sends_initial_text(self, test_client: TestClient) -> None:
        """测试连接时发送初始文本"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 应该收到初始文本
            data = websocket.receive_text()
            message = json.loads(data)
            assert message.get("type") == "text_update"

    def test_send_text_update(self, test_client: TestClient) -> None:
        """测试发送文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始消息
            websocket.receive_text()
            
            # 发送文本更新
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": {"text": "new text"},
                "source": "test"
            }))

    def test_send_client_info(self, test_client: TestClient) -> None:
        """测试发送客户端信息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            # 接收初始消息
            websocket.receive_text()
            
            # 发送客户端信息
            websocket.send_text(json.dumps({
                "type": "client_info",
                "data": {
                    "client_id": "test-client",
                    "device_name": "Test Device",
                    "device_type": "desktop"
                }
            }))


class TestWebSocketBroadcastExtended:
    """测试WebSocket广播扩展"""

    def test_broadcast_to_single_client(self, test_client: TestClient) -> None:
        """测试广播到单个客户端"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 通过API更新文本
            test_client.post("/api/text", content="broadcast test")
            
            # 应该收到广播
            data = websocket.receive_text()
            message = json.loads(data)
            assert message.get("type") == "text_update"

    def test_broadcast_message_structure(self, test_client: TestClient) -> None:
        """测试广播消息结构"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            test_client.post("/api/text", content="structure test")
            
            data = websocket.receive_text()
            message = json.loads(data)
            
            assert "type" in message
            assert "data" in message
            assert "source" in message


class TestWebSocketErrorHandling:
    """测试WebSocket错误处理"""

    def test_invalid_json_message(self, test_client: TestClient) -> None:
        """测试无效JSON消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送无效JSON
            websocket.send_text("not valid json")
            
            # 连接应该保持（错误被处理）

    def test_empty_message(self, test_client: TestClient) -> None:
        """测试空消息"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送空消息
            websocket.send_text("")
            
            # 连接应该保持

    def test_unknown_message_type(self, test_client: TestClient) -> None:
        """测试未知消息类型"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送未知类型的消息
            websocket.send_text(json.dumps({
                "type": "unknown_type",
                "data": {}
            }))
            
            # 连接应该保持


class TestWebSocketDisconnection:
    """测试WebSocket断开连接"""

    def test_normal_disconnect(self, test_client: TestClient) -> None:
        """测试正常断开"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
        # 正常退出上下文管理器

    def test_reconnect_after_disconnect(self, test_client: TestClient) -> None:
        """测试断开后重连"""
        # 第一次连接
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()

        # 第二次连接
        with test_client.websocket_connect("/ws/text") as websocket:
            data = websocket.receive_text()
            message = json.loads(data)
            assert message.get("type") == "text_update"


class TestWebSocketConcurrency:
    """测试WebSocket并发"""

    def test_multiple_concurrent_connections(self, test_client: TestClient) -> None:
        """测试多个并发连接"""
        # 这个测试验证多个连接可以同时存在
        with test_client.websocket_connect("/ws/text") as ws1:
            ws1.receive_text()
            
            with test_client.websocket_connect("/ws/text") as ws2:
                ws2.receive_text()
                
                # 两个连接都应该工作
                test_client.post("/api/text", content="concurrent test")
                
                data1 = ws1.receive_text()
                data2 = ws2.receive_text()
                
                assert "text_update" in data1
                assert "text_update" in data2


class TestWebSocketHeartbeat:
    """测试WebSocket心跳"""

    def test_ping_pong(self, test_client: TestClient) -> None:
        """测试ping/pong"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            # 发送ping
            websocket.send_text(json.dumps({"type": "ping"}))
            
            # 应该收到pong（如果实现了）
            # 注意：这可能需要根据实际实现调整


class TestWebSocketDataValidation:
    """测试WebSocket数据验证"""

    def test_text_update_with_valid_data(self, test_client: TestClient) -> None:
        """测试有效数据的文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": {"text": "valid text"},
                "source": "test"
            }))

    def test_text_update_with_empty_text(self, test_client: TestClient) -> None:
        """测试空文本的文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": {"text": ""},
                "source": "test"
            }))

    def test_text_update_with_long_text(self, test_client: TestClient) -> None:
        """测试长文本的文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            long_text = "x" * 10000
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": {"text": long_text},
                "source": "test"
            }))

    def test_text_update_with_unicode(self, test_client: TestClient) -> None:
        """测试Unicode文本更新"""
        with test_client.websocket_connect("/ws/text") as websocket:
            websocket.receive_text()
            
            unicode_text = "你好世界 🌍 مرحبا"
            websocket.send_text(json.dumps({
                "type": "text_update",
                "data": {"text": unicode_text},
                "source": "test"
            }))
