# -*- coding: utf-8 -*-
"""
测试API路由扩展功能
"""

import io

import pytest
from fastapi.testclient import TestClient


class TestTextRoutesExtended:
    """测试文本路由扩展"""

    def test_get_text_returns_dict(self, test_client: TestClient) -> None:
        """测试获取文本返回字典"""
        response = test_client.get("/api/text")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)
        assert "data" in response.json()

    def test_post_text_returns_success(self, test_client: TestClient) -> None:
        """测试更新文本返回成功"""
        response = test_client.post("/api/text", data={"text": "test content"})
        assert response.status_code == 200

    def test_post_empty_text(self, test_client: TestClient) -> None:
        """测试更新空文本（清空文本）"""
        response = test_client.post("/api/text", data={"text": ""})
        assert response.status_code == 200

    def test_post_unicode_text(self, test_client: TestClient) -> None:
        """测试更新Unicode文本"""
        response = test_client.post("/api/text", data={"text": "你好世界 🌍"})
        assert response.status_code == 200

    def test_post_long_text(self, test_client: TestClient) -> None:
        """测试更新长文本"""
        long_text = "x" * 100000
        response = test_client.post("/api/text", data={"text": long_text})
        assert response.status_code == 200

    def test_post_text_with_newlines(self, test_client: TestClient) -> None:
        """测试更新带换行的文本"""
        response = test_client.post("/api/text", data={"text": "line1\nline2\nline3"})
        assert response.status_code == 200

    def test_post_text_with_html(self, test_client: TestClient) -> None:
        """测试更新带HTML的文本"""
        response = test_client.post("/api/text", data={"text": "<script>alert('xss')</script>"})
        assert response.status_code == 200

    def test_text_persistence(self, test_client: TestClient) -> None:
        """测试文本持久化"""
        test_client.post("/api/text", data={"text": "persistent text"})
        response = test_client.get("/api/text")
        assert response.json().get("data") == "persistent text"


class TestFileRoutesExtended:
    """测试文件路由扩展"""

    def test_list_files_returns_dict(self, test_client: TestClient) -> None:
        """测试列出文件返回字典"""
        response = test_client.get("/api/files")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)
        assert "files" in response.json()

    def test_upload_file_returns_path(self, test_client: TestClient) -> None:
        """测试上传文件返回路径"""
        file_content = b"test file content"
        files = {"file": ("test.txt", io.BytesIO(file_content), "text/plain")}
        response = test_client.post("/api/files/upload", files=files)
        assert response.status_code == 200
        assert "saved_path" in response.json() or "files" in response.json()

    def test_upload_file_with_unicode_name(self, test_client: TestClient) -> None:
        """测试上传Unicode文件名"""
        file_content = b"unicode filename test"
        files = {"file": ("中文文件.txt", io.BytesIO(file_content), "text/plain")}
        response = test_client.post("/api/files/upload", files=files)
        assert response.status_code == 200

    def test_upload_empty_file(self, test_client: TestClient) -> None:
        """测试上传空文件"""
        files = {"file": ("empty.txt", io.BytesIO(b""), "text/plain")}
        response = test_client.post("/api/files/upload", files=files)
        assert response.status_code == 200

    def test_upload_large_file(self, test_client: TestClient) -> None:
        """测试上传大文件"""
        large_content = b"x" * (5 * 1024 * 1024)  # 5MB
        files = {"file": ("large.bin", io.BytesIO(large_content), "application/octet-stream")}
        response = test_client.post("/api/files/upload", files=files)
        assert response.status_code == 200

    def test_download_file_not_found(self, test_client: TestClient) -> None:
        """测试下载不存在的文件"""
        response = test_client.get("/api/files/download/nonexistent.txt")
        assert response.status_code == 404

    def test_delete_file_not_found(self, test_client: TestClient) -> None:
        """测试删除不存在的文件"""
        response = test_client.delete("/api/files/nonexistent.txt")
        assert response.status_code == 404


class TestDeviceRoutesExtended:
    """测试设备路由扩展"""

    def test_get_devices_returns_dict(self, test_client: TestClient) -> None:
        """测试获取设备返回字典"""
        response = test_client.get("/api/devices")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)
        assert "devices" in response.json()

    def test_get_my_device_id(self, test_client: TestClient) -> None:
        """测试获取本机设备ID"""
        response = test_client.get("/api/devices/my-id")
        assert response.status_code == 200
        assert "success" in response.json()


class TestHistoryRoutesExtended:
    """测试历史记录路由扩展"""

    def test_get_history_empty(self, test_client: TestClient) -> None:
        """测试获取空历史"""
        response = test_client.get("/api/text/history")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)
        assert "entries" in response.json()

    def test_get_history_with_limit(self, test_client: TestClient) -> None:
        """测试获取历史带限制"""
        response = test_client.get("/api/text/history?limit=10")
        assert response.status_code == 200

    def test_get_history_with_offset(self, test_client: TestClient) -> None:
        """测试获取历史带偏移"""
        response = test_client.get("/api/text/history?offset=0")
        assert response.status_code == 200

    def test_get_history_entry_not_found(self, test_client: TestClient) -> None:
        """测试获取不存在的历史条目"""
        response = test_client.get("/api/text/history/nonexistent-id")
        assert response.status_code == 404

    def test_restore_history_not_found(self, test_client: TestClient) -> None:
        """测试恢复不存在的历史"""
        response = test_client.post("/api/text/history/nonexistent-id/restore")
        assert response.status_code == 404


class TestConfigRoutesExtended:
    """测试配置路由扩展"""

    def test_get_config_returns_dict(self, test_client: TestClient) -> None:
        """测试获取配置返回字典"""
        response = test_client.get("/api/config")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)


class TestHealthRoutesExtended:
    """测试健康检查路由扩展"""

    def test_health_check(self, test_client: TestClient) -> None:
        """测试健康检查"""
        response = test_client.get("/api/health")
        assert response.status_code == 200
        assert response.json().get("status") == "healthy"

    def test_health_check_returns_json(self, test_client: TestClient) -> None:
        """测试健康检查返回JSON"""
        response = test_client.get("/api/health")
        assert response.headers.get("content-type") == "application/json"


class TestIPRoutesExtended:
    """测试IP路由扩展"""

    def test_get_ips_returns_dict(self, test_client: TestClient) -> None:
        """测试获取IP返回字典"""
        response = test_client.get("/api/ips")
        assert response.status_code == 200
        assert isinstance(response.json(), dict)
        assert "data" in response.json()


class TestFileUploadWithDeviceInfo:
    """测试带设备信息的文件上传"""

    def test_upload_with_device_name(self, test_client: TestClient) -> None:
        """测试带设备名上传"""
        file_content = b"device info test"
        files = {"file": ("device.txt", io.BytesIO(file_content), "text/plain")}
        data = {"device_name": "Test Device"}
        response = test_client.post("/api/files/upload", files=files, data=data)
        assert response.status_code == 200

    def test_upload_with_device_type(self, test_client: TestClient) -> None:
        """测试带设备类型上传"""
        file_content = b"device type test"
        files = {"file": ("type.txt", io.BytesIO(file_content), "text/plain")}
        data = {"device_type": "desktop"}
        response = test_client.post("/api/files/upload", files=files, data=data)
        assert response.status_code == 200

    def test_upload_with_client_id(self, test_client: TestClient) -> None:
        """测试带客户端ID上传"""
        file_content = b"client id test"
        files = {"file": ("client.txt", io.BytesIO(file_content), "text/plain")}
        data = {"client_id": "test-client-123"}
        response = test_client.post("/api/files/upload", files=files, data=data)
        assert response.status_code == 200


class TestFileDownloadExtended:
    """测试文件下载扩展"""

    def test_download_file_content(self, test_client: TestClient) -> None:
        """测试下载文件内容"""
        # 先上传
        file_content = b"download test content"
        files = {"file": ("download.txt", io.BytesIO(file_content), "text/plain")}
        upload_response = test_client.post("/api/files/upload", files=files)
        assert upload_response.status_code == 200
        
        # 获取文件名
        result = upload_response.json()
        if "files" in result and len(result["files"]) > 0:
            filename = result["files"][0]["name"]
        else:
            filename = "download.txt"
        
        # 再下载
        download_response = test_client.get(f"/api/files/download/{filename}")
        assert download_response.status_code == 200
        assert download_response.content == file_content

    def test_download_file_headers(self, test_client: TestClient) -> None:
        """测试下载文件头"""
        # 先上传
        file_content = b"header test"
        files = {"file": ("header.txt", io.BytesIO(file_content), "text/plain")}
        upload_response = test_client.post("/api/files/upload", files=files)
        assert upload_response.status_code == 200
        
        # 获取文件名
        result = upload_response.json()
        if "files" in result and len(result["files"]) > 0:
            filename = result["files"][0]["name"]
        else:
            filename = "header.txt"
        
        # 检查头
        download_response = test_client.get(f"/api/files/download/{filename}")
        assert download_response.status_code == 200
        assert "content-disposition" in download_response.headers


class TestErrorHandlingExtended:
    """测试错误处理扩展"""

    def test_404_for_unknown_route(self, test_client: TestClient) -> None:
        """测试未知路由返回404"""
        response = test_client.get("/api/unknown")
        assert response.status_code == 404

    def test_method_not_allowed(self, test_client: TestClient) -> None:
        """测试方法不允许"""
        response = test_client.delete("/api/text")
        assert response.status_code == 405 or response.status_code == 404

    def test_invalid_json_body(self, test_client: TestClient) -> None:
        """测试无效JSON体"""
        response = test_client.post(
            "/api/text",
            content="not json",
            headers={"Content-Type": "application/json"}
        )
        # 文本API可能接受纯文本，所以检查状态码在合理范围内
        assert response.status_code in [200, 400, 422]
