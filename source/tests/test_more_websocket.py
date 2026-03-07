# -*- coding: utf-8 -*-
"""测试更多 WebSocket"""

import pytest
import json
from fastapi.testclient import TestClient


class TestMoreWebSocket:
    """测试更多 WebSocket"""

    def test_websocket_connect(self, test_client: TestClient) -> None:
        """测试 WebSocket 连接"""
        with test_client.websocket_connect("/ws/text") as ws:
            msg = ws.receive_text()
            data = json.loads(msg)
            assert "type" in data

    def test_websocket_ping(self, test_client: TestClient) -> None:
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
                "text": "hello world"
            }))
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
            msg = ws.receive_text()
            data = json.loads(msg)
            assert data.get("type") == "device_list_update"

    def test_websocket_unicode_text(self, test_client: TestClient) -> None:
        """测试 WebSocket Unicode 文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": "中文测试"
            }))

    def test_websocket_empty_text(self, test_client: TestClient) -> None:
        """测试 WebSocket 空文本"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": ""
            }))


class TestMoreWebSocketInvalid:
    """测试更多 WebSocket 无效消息"""

    def test_websocket_invalid_json(self, test_client: TestClient) -> None:
        """测试 WebSocket 无效 JSON"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text("not json")
            # 不应该断开连接

    def test_websocket_unknown_type(self, test_client: TestClient) -> None:
        """测试 WebSocket 未知类型"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text(json.dumps({"type": "unknown_type"}))
            # 不应该断开连接

    def test_websocket_missing_type(self, test_client: TestClient) -> None:
        """测试 WebSocket 缺少类型"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 初始消息
            ws.send_text(json.dumps({"text": "no type"}))
            # 不应该断开连接


class TestMoreWebSocketDeviceTypes:
    """测试更多 WebSocket 设备类型"""

    def test_websocket_pc_device(self, test_client: TestClient) -> None:
        """测试 WebSocket PC 设备"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "PC",
                "device_type": "pc"
            }))

    def test_websocket_phone_device(self, test_client: TestClient) -> None:
        """测试 WebSocket 手机设备"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "Phone",
                "device_type": "phone"
            }))

    def test_websocket_tablet_device(self, test_client: TestClient) -> None:
        """测试 WebSocket 平板设备"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "Tablet",
                "device_type": "tablet"
            }))

    def test_websocket_browser_device(self, test_client: TestClient) -> None:
        """测试 WebSocket 浏览器设备"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text(json.dumps({
                "type": "client_info",
                "device_name": "Browser",
                "device_type": "browser"
            }))
