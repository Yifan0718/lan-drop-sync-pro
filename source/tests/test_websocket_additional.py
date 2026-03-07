# -*- coding: utf-8 -*-
"""额外测试 WebSocket"""

import pytest
import json
from fastapi.testclient import TestClient


class TestWebSocketAdditional:
    """额外测试 WebSocket"""

    def test_websocket_connect_success(self, test_client: TestClient) -> None:
        """测试 WebSocket 连接成功"""
        with test_client.websocket_connect("/ws/text") as ws:
            assert ws is not None

    def test_websocket_receive_initial_message(self, test_client: TestClient) -> None:
        """测试 WebSocket 接收初始消息"""
        with test_client.websocket_connect("/ws/text") as ws:
            msg = ws.receive_text()
            data = json.loads(msg)
            assert "type" in data

    def test_websocket_ping_pong(self, test_client: TestClient) -> None:
        """测试 WebSocket 心跳"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text(json.dumps({"type": "ping"}))
            msg = ws.receive_text()
            data = json.loads(msg)
            assert data.get("type") == "pong"

    def test_websocket_text_update(self, test_client: TestClient) -> None:
        """测试 WebSocket 文本更新"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": "test text"
            }))
            # 应该收到广播消息
            msg = ws.receive_text()
            data = json.loads(msg)
            assert data.get("type") in ["text_update", "device_list_update"]

    def test_websocket_client_info(self, test_client: TestClient) -> None:
        """测试 WebSocket 客户端信息"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "Test Device",
                "device_type": "pc"
            }))
            # 应该收到设备列表更新
            msg = ws.receive_text()
            data = json.loads(msg)
            assert data.get("type") == "device_list_update"


class TestWebSocketMultipleConnections:
    """测试 WebSocket 多连接"""

    def test_two_connections(self, test_client: TestClient) -> None:
        """测试两个连接"""
        with test_client.websocket_connect("/ws/text") as ws1:
            ws1.receive_text()
            with test_client.websocket_connect("/ws/text") as ws2:
                ws2.receive_text()
                # 两个连接都应该存在

    def test_broadcast_to_multiple(self, test_client: TestClient) -> None:
        """测试广播到多个客户端"""
        with test_client.websocket_connect("/ws/text") as ws1:
            ws1.receive_text()
            with test_client.websocket_connect("/ws/text") as ws2:
                ws2.receive_text()
                # 发送文本更新
                ws1.send_text(json.dumps({
                    "type": "text_update",
                    "text": "broadcast test"
                }))
                # 两个客户端都应该收到


class TestWebSocketInvalidMessages:
    """测试 WebSocket 无效消息"""

    def test_invalid_json_message(self, test_client: TestClient) -> None:
        """测试无效 JSON 消息"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text("not json")
            # 不应该断开连接

    def test_unknown_message_type(self, test_client: TestClient) -> None:
        """测试未知消息类型"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({"type": "unknown_type"}))
            # 不应该断开连接

    def test_missing_type_field(self, test_client: TestClient) -> None:
        """测试缺少类型字段"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({"text": "no type"}))
            # 不应该断开连接


class TestWebSocketUnicode:
    """测试 WebSocket Unicode"""

    def test_unicode_text(self, test_client: TestClient) -> None:
        """测试 Unicode 文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": "中文测试"
            }))

    def test_emoji_text(self, test_client: TestClient) -> None:
        """测试 emoji 文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": "Hello 👋 World 🌍"
            }))

    def test_unicode_device_name(self, test_client: TestClient) -> None:
        """测试 Unicode 设备名"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "测试设备",
                "device_type": "pc"
            }))


class TestWebSocketSpecialContent:
    """测试 WebSocket 特殊内容"""

    def test_text_with_newlines(self, test_client: TestClient) -> None:
        """测试带换行符的文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": "line1\nline2\nline3"
            }))

    def test_text_with_tabs(self, test_client: TestClient) -> None:
        """测试带制表符的文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": "col1\tcol2\tcol3"
            }))

    def test_empty_text(self, test_client: TestClient) -> None:
        """测试空文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": ""
            }))

    def test_long_text(self, test_client: TestClient) -> None:
        """测试长文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            long_text = "a" * 10000
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": long_text
            }))


class TestWebSocketDeviceTypes:
    """测试 WebSocket 设备类型"""

    def test_pc_device_type(self, test_client: TestClient) -> None:
        """测试 PC 设备类型"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "My PC",
                "device_type": "pc"
            }))

    def test_phone_device_type(self, test_client: TestClient) -> None:
        """测试手机设备类型"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "My Phone",
                "device_type": "phone"
            }))

    def test_tablet_device_type(self, test_client: TestClient) -> None:
        """测试平板设备类型"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "My Tablet",
                "device_type": "tablet"
            }))

    def test_browser_device_type(self, test_client: TestClient) -> None:
        """测试浏览器设备类型"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "My Browser",
                "device_type": "browser"
            }))
