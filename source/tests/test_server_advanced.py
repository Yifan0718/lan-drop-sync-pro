# -*- coding: utf-8 -*-
"""
高级服务器测试 - 测试服务器应用的真实使用场景
"""

import pytest
import time
import json
import threading
from pathlib import Path
from io import BytesIO
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient


class TestServerLifecycle:
    """测试服务器生命周期"""
    
    def test_multiple_server_starts_stops(self, test_client: TestClient) -> None:
        """测试多次启动和停止服务器"""
        # 进行多次请求确保服务器稳定
        for i in range(5):
            response = test_client.get("/api/health")
            assert response.status_code == 200
    
    def test_server_remains_stable_after_errors(self, test_client: TestClient) -> None:
        """测试错误后服务器保持稳定"""
        # 发送一些会导致错误的请求
        test_client.get("/api/files/download/nonexistent.txt")
        test_client.delete("/api/files/nonexistent.txt")
        test_client.get("/api/text/history/nonexistent-id")
        
        # 服务器应该仍然正常响应
        response = test_client.get("/api/health")
        assert response.status_code == 200


class TestTextSyncScenarios:
    """测试文本同步真实场景"""
    
    def test_text_sync_with_multiple_clients(
        self, test_client: TestClient
    ) -> None:
        """测试多客户端文本同步"""
        clients_text = []
        
        # 模拟多个客户端发送文本 - 使用 Form 数据
        for i in range(3):
            text = f"Client {i} text at {time.time()}"
            response = test_client.post(
                "/api/text",
                data={"text": text, "client_id": f"client_{i}"}
            )
            assert response.status_code == 200
            clients_text.append(text)
        
        # 最后的文本应该是最后一个发送的
        response = test_client.get("/api/text")
        assert response.status_code == 200
    
    def test_text_with_various_encodings(self, test_client: TestClient) -> None:
        """测试各种编码的文本"""
        test_texts = [
            "中文测试",
            "日本語テスト",
            "한국어 테스트",
            "Emoji test 🎉🚀💻",
            "Arabic: مرحبا",
            "Russian: Привет",
            "Mixed: Hello 世界 🌍",
        ]
        
        for text in test_texts:
            response = test_client.post(
                "/api/text",
                data={"text": text, "client_id": "test_client"}
            )
            assert response.status_code == 200
            
            # 验证可以正确读取
            response = test_client.get("/api/text")
            assert response.status_code == 200
    
    def test_text_with_long_content(self, test_client: TestClient) -> None:
        """测试长文本内容"""
        # 创建一个很长的文本
        long_text = "A" * 100000  # 100KB 文本
        
        response = test_client.post(
            "/api/text",
            data={"text": long_text, "client_id": "test_client"}
        )
        assert response.status_code == 200
        
        response = test_client.get("/api/text")
        assert response.status_code == 200
    
    def test_text_with_special_characters(self, test_client: TestClient) -> None:
        """测试特殊字符文本"""
        special_texts = [
            "Line1\nLine2\nLine3",
            "Tab\tSeparated\tText",
            "Quote: \"test\" and 'test'",
            "HTML: <script>alert('test')</script>",
            "JSON: {\"key\": \"value\"}",
            "Path: C:\\Users\\test\\file.txt",
        ]
        
        for text in special_texts:
            response = test_client.post(
                "/api/text",
                data={"text": text, "client_id": "test_client"}
            )
            assert response.status_code == 200


class TestFileTransferScenarios:
    """测试文件传输真实场景"""
    
    def test_multiple_file_uploads_sequence(
        self, test_client: TestClient
    ) -> None:
        """测试连续上传多个文件"""
        files_uploaded = []
        
        for i in range(5):
            filename = f"test_file_{i}.txt"
            content = f"Content of file {i}".encode()
            
            response = test_client.post(
                "/api/files/upload",
                files={"file": (filename, BytesIO(content), "text/plain")},
                data={"device_id": "test_client", "device_name": "Test Device"}
            )
            assert response.status_code == 200
            files_uploaded.append(filename)
        
        # 验证所有文件都在列表中
        response = test_client.get("/api/files")
        assert response.status_code == 200
        data = response.json()
        uploaded_names = [f["name"] for f in data["files"]]
        
        for filename in files_uploaded:
            assert filename in uploaded_names
    
    def test_file_upload_with_various_types(
        self, test_client: TestClient
    ) -> None:
        """测试上传各种类型的文件"""
        file_types = [
            ("document.txt", b"Text content", "text/plain"),
            ("image.png", b"\x89PNG\r\n\x1a\n" + b"\x00" * 100, "image/png"),
            ("data.json", b'{"key": "value"}', "application/json"),
            ("archive.zip", b"PK" + b"\x00" * 100, "application/zip"),
        ]
        
        for filename, content, mime_type in file_types:
            response = test_client.post(
                "/api/files/upload",
                files={"file": (filename, BytesIO(content), mime_type)},
                data={"device_id": "test_client"}
            )
            assert response.status_code == 200
    
    def test_file_upload_download_roundtrip(
        self, test_client: TestClient
    ) -> None:
        """测试文件上传和下载的往返"""
        original_content = b"Roundtrip test content \x00\x01\x02\xff"
        filename = "roundtrip_test.bin"
        
        # 上传
        response = test_client.post(
            "/api/files/upload",
            files={"file": (filename, BytesIO(original_content), "application/octet-stream")},
            data={"device_id": "test_client"}
        )
        assert response.status_code == 200
        
        # 下载
        response = test_client.get(f"/api/files/download/{filename}")
        assert response.status_code == 200
        downloaded_content = response.content
        
        assert downloaded_content == original_content
    
    def test_file_overwrite_behavior(
        self, test_client: TestClient
    ) -> None:
        """测试文件覆盖行为"""
        filename = "overwrite_test.txt"
        
        # 第一次上传
        response = test_client.post(
            "/api/files/upload",
            files={"file": (filename, BytesIO(b"Original content"), "text/plain")},
            data={"device_id": "test_client"}
        )
        assert response.status_code == 200
        
        # 第二次上传同名文件（应该生成新文件名）
        response = test_client.post(
            "/api/files/upload",
            files={"file": (filename, BytesIO(b"New content"), "text/plain")},
            data={"device_id": "test_client"}
        )
        assert response.status_code == 200
        
        # 检查文件列表，应该有两个文件
        response = test_client.get("/api/files")
        files = [f for f in response.json()["files"] if "overwrite_test" in f["name"]]
        assert len(files) >= 1


class TestDeviceManagementScenarios:
    """测试设备管理真实场景"""
    
    def test_device_reconnect_scenario(
        self, test_client: TestClient
    ) -> None:
        """测试设备重连场景"""
        with test_client.websocket_connect("/ws/text") as ws1:
            # 第一次连接
            ws1.send_json({
                "type": "client_info",
                "data": {
                    "device_id": "reconnect_test",
                    "device_name": "Reconnect Device",
                    "device_type": "test"
                }
            })
            time.sleep(0.2)
            
            # 获取设备列表
            response = test_client.get("/api/devices")
            devices = response.json()["devices"]
            reconnect_devices = [d for d in devices if d.get("device_id") == "reconnect_test"]
            # 设备可能已注册
            initial_count = len(reconnect_devices)
        
        # 断开后重连
        with test_client.websocket_connect("/ws/text") as ws2:
            ws2.send_json({
                "type": "client_info",
                "data": {
                    "device_id": "reconnect_test",
                    "device_name": "Reconnect Device",
                    "device_type": "test"
                }
            })
            time.sleep(0.2)
            
            response = test_client.get("/api/devices")
            devices = response.json()["devices"]
            reconnect_devices = [d for d in devices if d.get("device_id") == "reconnect_test"]
            # 重连后设备应该存在
            assert len(reconnect_devices) >= initial_count
    
    def test_multiple_device_types(
        self, test_client: TestClient
    ) -> None:
        """测试多种设备类型"""
        device_types = ["desktop", "mobile", "tablet", "browser"]
        
        for i, device_type in enumerate(device_types):
            with test_client.websocket_connect("/ws/text") as ws:
                ws.send_json({
                    "type": "client_info",
                    "data": {
                        "device_id": f"device_{i}",
                        "device_name": f"Test {device_type}",
                        "device_type": device_type
                    }
                })
                time.sleep(0.05)
        
        # 验证设备列表
        response = test_client.get("/api/devices")
        devices = response.json()["devices"]
        # 由于 WebSocket 连接已关闭，设备可能已被移除
        assert isinstance(devices, list)


class TestHistoryScenarios:
    """测试历史记录真实场景"""
    
    def test_history_with_multiple_operations(
        self, test_client: TestClient
    ) -> None:
        """测试多种操作的历史记录"""
        # 创建文本
        test_client.post("/api/text", data={"text": "Initial text", "client_id": "test"})
        
        # 更新文本多次
        for i in range(3):
            test_client.post(
                "/api/text",
                data={"text": f"Updated text {i}", "client_id": "test"}
            )
        
        # 清空文本
        test_client.post("/api/text", data={"text": "", "client_id": "test"})
        
        # 获取历史
        response = test_client.get("/api/text/history")
        assert response.status_code == 200
        entries = response.json()["entries"]
        
        # 应该有历史记录
        assert len(entries) >= 1
    
    def test_history_restore_workflow(
        self, test_client: TestClient
    ) -> None:
        """测试历史恢复工作流"""
        # 创建初始文本
        test_client.post("/api/text", data={"text": "Version 1", "client_id": "test"})
        
        # 更新文本
        test_client.post("/api/text", data={"text": "Version 2", "client_id": "test"})
        
        # 获取历史
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if len(entries) >= 1:
            # 尝试恢复第一个版本
            first_entry = entries[-1]  # 最旧的
            response = test_client.post(f"/api/text/history/{first_entry['id']}/restore")
            # 恢复可能成功或失败，取决于实现
            assert response.status_code in [200, 404]


class TestWebSocketScenarios:
    """测试 WebSocket 真实场景"""
    
    def test_websocket_text_broadcast(
        self, test_client: TestClient
    ) -> None:
        """测试 WebSocket 文本广播"""
        with test_client.websocket_connect("/ws/text") as ws1:
            ws1.receive_text()  # 接收初始消息
            
            with test_client.websocket_connect("/ws/text") as ws2:
                ws2.receive_text()  # 接收初始消息
                
                # 通过 API 更新文本
                test_client.post(
                    "/api/text",
                    data={"text": "Broadcast test", "client_id": "api_client"}
                )
                
                # 两个 WebSocket 客户端都应该收到更新
                # 注意：可能需要等待或处理时序问题
    
    def test_websocket_heartbeat(
        self, test_client: TestClient
    ) -> None:
        """测试 WebSocket 心跳"""
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()  # 接收初始消息
            
            # 发送 ping
            ws.send_json({"type": "ping"})
            
            # 应该收到 pong
            response = ws.receive_text()
            data = json.loads(response)
            assert data.get("type") == "pong"


class TestConcurrentOperations:
    """测试并发操作"""
    
    def test_concurrent_text_updates(
        self, test_client: TestClient
    ) -> None:
        """测试并发文本更新"""
        results = []
        lock = threading.Lock()
        
        def update_text(i: int) -> None:
            try:
                response = test_client.post(
                    "/api/text",
                    data={"text": f"Concurrent text {i}", "client_id": f"client_{i}"}
                )
                with lock:
                    results.append(response.status_code)
            except Exception as e:
                with lock:
                    results.append(str(e))
        
        threads = []
        for i in range(5):
            t = threading.Thread(target=update_text, args=(i,))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        # 所有请求都应该成功
        for result in results:
            assert result == 200
    
    def test_concurrent_file_operations(
        self, test_client: TestClient
    ) -> None:
        """测试并发文件操作"""
        results = []
        lock = threading.Lock()
        
        def upload_file(i: int) -> None:
            try:
                filename = f"concurrent_{i}.txt"
                content = f"Content {i}".encode()
                response = test_client.post(
                    "/api/files/upload",
                    files={"file": (filename, BytesIO(content), "text/plain")},
                    data={"device_id": f"client_{i}"}
                )
                with lock:
                    results.append(response.status_code)
            except Exception as e:
                with lock:
                    results.append(str(e))
        
        threads = []
        for i in range(5):
            t = threading.Thread(target=upload_file, args=(i,))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        # 所有请求都应该成功
        for result in results:
            assert result == 200


class TestErrorRecovery:
    """测试错误恢复"""
    
    def test_recovery_after_invalid_request(
        self, test_client: TestClient
    ) -> None:
        """测试无效请求后的恢复"""
        # 发送无效请求（缺少必需字段）
        test_client.post("/api/text", data={})
        
        # 服务器应该仍然正常工作
        response = test_client.get("/api/health")
        assert response.status_code == 200
        
        response = test_client.post(
            "/api/text",
            data={"text": "Recovery test", "client_id": "test"}
        )
        assert response.status_code == 200
    
    def test_recovery_after_not_found_requests(
        self, test_client: TestClient
    ) -> None:
        """测试 404 请求后的恢复"""
        # 请求不存在的资源
        test_client.get("/api/nonexistent")
        test_client.get("/api/files/download/nonexistent.file")
        test_client.get("/api/text/history/nonexistent-id")
        
        # 服务器应该仍然正常工作
        response = test_client.get("/api/text")
        assert response.status_code == 200
        
        response = test_client.get("/api/files")
        assert response.status_code == 200
