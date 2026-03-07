# -*- coding: utf-8 -*-
"""测试更多路由"""

import pytest
from fastapi.testclient import TestClient


class TestMoreRoutes:
    """测试更多路由"""

    def test_index_returns_200(self, test_client: TestClient) -> None:
        """测试首页返回 200"""
        response = test_client.get("/")
        assert response.status_code == 200

    def test_index_contains_html(self, test_client: TestClient) -> None:
        """测试首页包含 HTML"""
        response = test_client.get("/")
        assert "text/html" in response.headers.get("content-type", "")

    def test_config_returns_200(self, test_client: TestClient) -> None:
        """测试配置返回 200"""
        response = test_client.get("/api/config")
        assert response.status_code == 200

    def test_ips_returns_200(self, test_client: TestClient) -> None:
        """测试 IP 返回 200"""
        response = test_client.get("/api/ips")
        assert response.status_code == 200

    def test_health_returns_200(self, test_client: TestClient) -> None:
        """测试健康检查返回 200"""
        response = test_client.get("/api/health")
        assert response.status_code == 200

    def test_devices_returns_200(self, test_client: TestClient) -> None:
        """测试设备返回 200"""
        response = test_client.get("/api/devices")
        assert response.status_code == 200

    def test_text_get_returns_200(self, test_client: TestClient) -> None:
        """测试文本 GET 返回 200"""
        response = test_client.get("/api/text")
        assert response.status_code == 200

    def test_text_post_returns_200(self, test_client: TestClient) -> None:
        """测试文本 POST 返回 200"""
        response = test_client.post("/api/text", json={"text": "test"})
        assert response.status_code == 200

    def test_files_list_returns_200(self, test_client: TestClient) -> None:
        """测试文件列表返回 200"""
        response = test_client.get("/api/files")
        assert response.status_code == 200


class TestMoreTextRoutes:
    """测试更多文本路由"""

    def test_text_post_unicode(self, test_client: TestClient) -> None:
        """测试文本 POST Unicode"""
        response = test_client.post("/api/text", json={"text": "中文测试"})
        assert response.status_code == 200

    def test_text_post_empty(self, test_client: TestClient) -> None:
        """测试文本 POST 空"""
        response = test_client.post("/api/text", json={"text": ""})
        assert response.status_code == 200

    def test_text_post_long(self, test_client: TestClient) -> None:
        """测试文本 POST 长内容"""
        long_text = "a" * 10000
        response = test_client.post("/api/text", json={"text": long_text})
        assert response.status_code == 200

    def test_text_post_newlines(self, test_client: TestClient) -> None:
        """测试文本 POST 换行符"""
        response = test_client.post("/api/text", json={"text": "line1\nline2"})
        assert response.status_code == 200

    def test_text_post_tabs(self, test_client: TestClient) -> None:
        """测试文本 POST 制表符"""
        response = test_client.post("/api/text", json={"text": "col1\tcol2"})
        assert response.status_code == 200


class TestMoreHealthRoutes:
    """测试更多健康路由"""

    def test_health_multiple_calls(self, test_client: TestClient) -> None:
        """测试健康检查多次调用"""
        for _ in range(5):
            response = test_client.get("/api/health")
            assert response.status_code == 200


class TestMoreConfigRoutes:
    """测试更多配置路由"""

    def test_config_multiple_calls(self, test_client: TestClient) -> None:
        """测试配置多次调用"""
        for _ in range(5):
            response = test_client.get("/api/config")
            assert response.status_code == 200


class TestMoreIPsRoutes:
    """测试更多 IP 路由"""

    def test_ips_multiple_calls(self, test_client: TestClient) -> None:
        """测试 IP 多次调用"""
        for _ in range(5):
            response = test_client.get("/api/ips")
            assert response.status_code == 200


class TestMoreDevicesRoutes:
    """测试更多设备路由"""

    def test_devices_multiple_calls(self, test_client: TestClient) -> None:
        """测试设备多次调用"""
        for _ in range(5):
            response = test_client.get("/api/devices")
            assert response.status_code == 200


class TestMoreFilesRoutes:
    """测试更多文件路由"""

    def test_files_multiple_calls(self, test_client: TestClient) -> None:
        """测试文件多次调用"""
        for _ in range(5):
            response = test_client.get("/api/files")
            assert response.status_code == 200
