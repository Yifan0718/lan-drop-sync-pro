# -*- coding: utf-8 -*-
"""边界情况和异常处理测试模块

测试各种边界情况和异常处理，"""
from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler
    from app.core.text_history import TextHistoryManager


class TestTextEdgeCases:
    """测试文本相关边界情况"""
    
    def test_empty_text(self, test_client: TestClient) -> None:
        """测试空文本 - API 支持空文本用于清空内容"""
        # API 现在接受空字符串（用于清空文本）
        response = test_client.post("/api/text", data={"text": ""})
        assert response.status_code == 200
        
        # 验证文本被清空
        response = test_client.get("/api/text")
        assert response.json()["data"] == ""
        
        # 测试发送空格
        response = test_client.post("/api/text", data={"text": " "})
        assert response.status_code == 200
        
        response = test_client.get("/api/text")
        assert response.json()["data"] == " "
    
    def test_very_long_text(self, test_client: TestClient) -> None:
        """测试超长文本"""
        long_text = "a" * 1000000  # 1MB 文本
        response = test_client.post("/api/text", data={"text": long_text})
        assert response.status_code == 200
        
        response = test_client.get("/api/text")
        assert len(response.json()["data"]) == 1000000
    
    def test_unicode_text(self, test_client: TestClient) -> None:
        """测试 Unicode 文本"""
        unicode_text = "你好世界 🌍🎉\n\t特殊字符：©®™"
        response = test_client.post("/api/text", data={"text": unicode_text})
        assert response.status_code == 200
        
        response = test_client.get("/api/text")
        assert response.json()["data"] == unicode_text
    
    def test_text_with_newlines(self, test_client: TestClient) -> None:
        """测试包含换行的文本"""
        text = "Line 1\nLine 2\r\nLine 3"
        response = test_client.post("/api/text", data={"text": text})
        assert response.status_code == 200


class TestFileEdgeCases:
    """测试文件相关边界情况"""
    
    def test_empty_file_upload(self, test_client: TestClient) -> None:
        """测试空文件上传"""
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("empty.txt", b"", "text/plain")}
        )
        assert response.status_code == 200
    
    def test_file_with_special_filename(self, test_client: TestClient, temp_dir: Path) -> None:
        """测试特殊文件名"""
        special_names = [
            "file with spaces.txt",
            "file_with_underscore.txt",
            "UPPERCASE.TXT",
        ]
        
        for name in special_names:
            response = test_client.post(
                "/api/files/upload",
                files={"file": (name, b"content", "text/plain")}
            )
            assert response.status_code in [200, 400, 500]
    
    def test_duplicate_filename(self, test_client: TestClient) -> None:
        """测试重复文件名"""
        # 第一次上传
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("duplicate.txt", b"first", "text/plain")}
        )
        assert response.status_code == 200
        
        # 第二次上传同名文件
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("duplicate.txt", b"second", "text/plain")}
        )
        assert response.status_code == 200
    
    def test_download_nonexistent_file(self, test_client: TestClient) -> None:
        """测试下载不存在的文件"""
        response = test_client.get("/api/files/download/nonexistent_file.txt")
        assert response.status_code == 404
    
    def test_delete_nonexistent_file(self, test_client: TestClient) -> None:
        """测试删除不存在的文件"""
        response = test_client.delete("/api/files/nonexistent_file.txt")
        assert response.status_code in [404, 200]


class TestDeviceEdgeCases:
    """测试设备相关边界情况"""
    
    def test_device_with_empty_client_id(self, test_client: TestClient) -> None:
        """测试空客户端 ID"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_json({
                "type": "client_info",
                "data": {
                    "client_id": "",
                    "device_name": "Test Device",
                    "device_type": "desktop"
                }
            })
            # 应该优雅处理
    
    def test_device_with_very_long_id(self, test_client: TestClient) -> None:
        """测试超长客户端 ID"""
        long_id = "a" * 10000
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_json({
                "type": "client_info",
                "data": {
                    "client_id": long_id,
                    "device_name": "Test Device",
                    "device_type": "desktop"
                }
            })
            # 应该优雅处理


class TestHistoryEdgeCases:
    """测试历史记录边界情况"""
    
    def test_history_with_limit_zero(self, test_client: TestClient) -> None:
        """测试限制为 0 的历史记录 - API 验证要求 limit >= 1"""
        # API 定义: limit: int = Query(default=50, ge=1, le=100)
        # ge=1 表示 limit 必须 >= 1，所以 limit=0 返回 422 是正确行为
        response = test_client.get("/api/text/history?limit=0")
        assert response.status_code == 422  # 验证错误
        
        # 测试 limit=1 是最小有效值
        response = test_client.get("/api/text/history?limit=1")
        assert response.status_code == 200
    
    def test_history_with_negative_limit(self, test_client: TestClient) -> None:
        """测试负数限制"""
        response = test_client.get("/api/text/history?limit=-1")
        assert response.status_code in [200, 400, 422]
    
    def test_restore_nonexistent_history(self, test_client: TestClient) -> None:
        """测试恢复不存在的历史记录"""
        response = test_client.post("/api/text/history/nonexistent-id/restore")
        assert response.status_code == 404
    
    def test_get_nonexistent_history_detail(self, test_client: TestClient) -> None:
        """测试获取不存在的历史详情"""
        response = test_client.get("/api/text/history/nonexistent-id")
        assert response.status_code == 404


class TestWebSocketEdgeCases:
    """测试 WebSocket 边界情况"""
    
    def test_empty_message(self, test_client: TestClient) -> None:
        """测试空消息"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text("")
            # 应该优雅处理
    
    def test_message_with_missing_type(self, test_client: TestClient) -> None:
        """测试缺少类型的消息"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_json({"data": {"text": "no type"}})
            # 应该优雅处理
    
    def test_ping_pong(self, test_client: TestClient) -> None:
        """测试心跳"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_json({"type": "ping"})
            msg = ws.receive_text()
            data = json.loads(msg)
            assert data.get("type") == "pong"


class TestConfigEdgeCases:
    """测试配置边界情况"""
    
    def test_config_with_none_value(
        self, config_manager: "ConfigManager"
    ) -> None:
        """测试 None 值"""
        config_manager.set("null_key", None)
        assert config_manager.get("null_key") is None
    
    def test_config_with_complex_object(
        self, config_manager: "ConfigManager"
    ) -> None:
        """测试复杂对象"""
        complex_obj = {
            "nested": {
                "deeply": {
                    "nested": {
                        "value": [1, 2, 3, {"key": "value"}]
                    }
                }
            }
        }
        config_manager.set("complex", complex_obj)
        assert config_manager.get("complex") == complex_obj


class TestContentTypeHandling:
    """测试内容类型处理"""
    
    def test_file_upload_with_different_content_types(
        self, test_client: TestClient
    ) -> None:
        """测试不同内容类型的文件上传"""
        content_types = [
            "text/plain",
            "application/json",
            "application/octet-stream",
        ]
        
        for ct in content_types:
            response = test_client.post(
                "/api/files/upload",
                files={"file": (f"file_{ct.replace('/', '_')}", b"content", ct)}
            )
            assert response.status_code == 200
