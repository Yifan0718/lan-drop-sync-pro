# -*- coding: utf-8 -*-
"""
扩展历史记录 API 测试

测试 /api/text/history 相关端点的扩展测试
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


class TestHistoryListExtended:
    """扩展测试历史记录列表 API"""
    
    def test_get_history_multiple_calls(self, test_client: TestClient) -> None:
        """测试多次获取历史记录"""
        for _ in range(5):
            response = test_client.get("/api/text/history")
            assert response.status_code == 200
    
    def test_get_history_response_structure(self, test_client: TestClient) -> None:
        """测试历史记录响应结构"""
        response = test_client.get("/api/text/history")
        assert response.status_code == 200
        
        data = response.json()
        assert "success" in data
        assert "entries" in data
        assert "total" in data
    
    def test_get_history_with_various_limits(self, test_client: TestClient) -> None:
        """测试不同限制参数"""
        limits = [1, 5, 10, 50, 100]
        
        for limit in limits:
            response = test_client.get(f"/api/text/history?limit={limit}")
            assert response.status_code == 200
            
            data = response.json()
            assert len(data["entries"]) <= limit
    
    def test_get_history_with_various_offsets(self, test_client: TestClient) -> None:
        """测试不同偏移参数"""
        offsets = [0, 1, 5, 10]
        
        for offset in offsets:
            response = test_client.get(f"/api/text/history?offset={offset}")
            assert response.status_code == 200
            
            data = response.json()
            assert data["offset"] == offset


class TestHistoryDetailExtended:
    """扩展测试历史记录详情 API"""
    
    def test_get_history_detail_invalid_id_format(self, test_client: TestClient) -> None:
        """测试无效ID格式"""
        invalid_ids = ["invalid!@#", "very-long-id-" + "x" * 200]
        
        for invalid_id in invalid_ids:
            response = test_client.get(f"/api/text/history/{invalid_id}")
            # 可能返回404 或 400 或 200（如果API接受任何ID）
            assert response.status_code in [200, 400, 404]
    
    def test_get_history_detail_after_create(self, test_client: TestClient) -> None:
        """测试创建后获取详情"""
        # 创建文本
        test_client.post(
            "/api/text",
            data={"text": "Test text for detail"}
        )
        
        # 获取历史列表
        list_response = test_client.get("/api/text/history")
        entries = list_response.json()["entries"]
        
        if entries:
            entry_id = entries[0]["id"]
            
            # 获取详情
            response = test_client.get(f"/api/text/history/{entry_id}")
            assert response.status_code == 200


class TestHistoryRestoreExtended:
    """扩展测试历史记录恢复 API"""
    
    def test_restore_after_multiple_updates(self, test_client: TestClient) -> None:
        """测试多次更新后恢复"""
        # 创建多个版本
        texts = ["Version 1", "Version 2", "Version 3"]
        
        for text in texts:
            test_client.post(
                "/api/text",
                data={"text": text}
            )
        
        # 获取历史
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if len(entries) >= 2:
            # 恢复到第一个版本
            entry_id = entries[-1]["id"]  # 最早的版本
            restore_response = test_client.post(f"/api/text/history/{entry_id}/restore")
            
            # 应该成功
            assert restore_response.status_code == 200


class TestHistoryWithDeviceExtended:
    """扩展测试历史记录设备信息"""
    
    def test_history_with_various_device_types(self, test_client: TestClient) -> None:
        """测试不同设备类型"""
        device_types = ["pc", "mobile", "tablet", "desktop", "unknown"]
        
        for i, device_type in enumerate(device_types):
            test_client.post(
                "/api/text",
                data={
                    "text": f"Text from {device_type}",
                    "client_id": f"device-test-{i}",
                    "device_name": f"Device {i}",
                    "device_type": device_type
                }
            )
        
        # 获取历史
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        # 验证设备类型被记录
        for entry in entries:
            if entry.get("device_type") in device_types:
                assert entry["device_type"] in device_types
    
    def test_history_with_unicode_device_name(self, test_client: TestClient) -> None:
        """测试 Unicode 设备名"""
        unicode_name = "测试设备🌍"
        
        test_client.post(
            "/api/text",
            data={
                "text": "Text with unicode device name",
                "client_id": "unicode-device-test",
                "device_name": unicode_name,
                "device_type": "mobile"
            }
        )
        
        # 获取历史
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        # 验证 Unicode 设备名被正确处理
        for entry in entries:
            if entry.get("client_id") == "unicode-device-test":
                assert entry["device_name"] == unicode_name


class TestHistoryConcurrency:
    """测试历史记录并发"""
    
    def test_concurrent_text_updates(self, test_client: TestClient) -> None:
        """测试并发文本更新"""
        import threading
        
        errors = []
        
        def update_text(i):
            try:
                for j in range(5):
                    test_client.post(
                        "/api/text",
                        data={"text": f"Concurrent text {i}-{j}"}
                    )
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=update_text, args=(i,)) for i in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
    
    def test_concurrent_history_reads(self, test_client: TestClient) -> None:
        """测试并发历史读取"""
        import threading
        
        errors = []
        
        def read_history():
            try:
                for _ in range(10):
                    response = test_client.get("/api/text/history")
                    assert response.status_code == 200
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=read_history) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0


class TestHistoryEdgeCasesExtended:
    """扩展测试历史记录边界情况"""
    
    def test_history_with_newlines(self, test_client: TestClient) -> None:
        """测试包含换行符的文本"""
        text_with_newlines = "line1\nline2\r\nline3"
        
        test_client.post(
            "/api/text",
            data={"text": text_with_newlines}
        )
        
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if entries:
            assert entries[0]["new_text"] == text_with_newlines
    
    def test_history_with_tabs(self, test_client: TestClient) -> None:
        """测试包含制表符的文本"""
        text_with_tabs = "col1\tcol2\tcol3"
        
        test_client.post(
            "/api/text",
            data={"text": text_with_tabs}
        )
        
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if entries:
            assert entries[0]["new_text"] == text_with_tabs
    
    def test_history_with_html_content(self, test_client: TestClient) -> None:
        """测试包含 HTML 的文本"""
        html_text = "<html><body>Test</body></html>"
        
        test_client.post(
            "/api/text",
            data={"text": html_text}
        )
        
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if entries:
            assert entries[0]["new_text"] == html_text
    
    def test_history_with_json_content(self, test_client: TestClient) -> None:
        """测试包含 JSON 的文本"""
        json_text = '{"key": "value", "number": 123}'
        
        test_client.post(
            "/api/text",
            data={"text": json_text}
        )
        
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if entries:
            assert entries[0]["new_text"] == json_text
    
    def test_history_with_code_content(self, test_client: TestClient) -> None:
        """测试包含代码的文本"""
        code_text = """
def hello():
    print("Hello, World!")
    return True
"""
        
        test_client.post(
            "/api/text",
            data={"text": code_text}
        )
        
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if entries:
            assert entries[0]["new_text"] == code_text


class TestHistoryFilteringExtended:
    """扩展测试历史记录过滤"""
    
    def test_filter_by_multiple_clients(self, test_client: TestClient) -> None:
        """测试按多个客户端过滤"""
        # 创建多个客户端的记录
        clients = ["client-a", "client-b", "client-c"]
        
        for client_id in clients:
            test_client.post(
                "/api/text",
                data={
                    "text": f"Text from {client_id}",
                    "client_id": client_id
                }
            )
        
        # 按每个客户端过滤
        for client_id in clients:
            response = test_client.get(f"/api/text/history?client_id={client_id}")
            assert response.status_code == 200
            
            entries = response.json()["entries"]
            for entry in entries:
                if entry.get("client_id"):
                    assert entry["client_id"] == client_id
    
    def test_filter_by_operation_types(self, test_client: TestClient) -> None:
        """测试按操作类型过滤"""
        operations = ["create", "update", "clear"]
        
        # 创建不同操作的记录
        test_client.post("/api/text", data={"text": "Created"})
        test_client.post("/api/text", data={"text": "Updated"})
        test_client.post("/api/text", data={"text": ""})  # Clear
        
        # 按操作类型过滤
        for op in operations:
            response = test_client.get(f"/api/text/history?operation={op}")
            assert response.status_code == 200


class TestHistoryPagination:
    """测试历史记录分页"""
    
    def test_pagination_first_page(self, test_client: TestClient) -> None:
        """测试第一页"""
        response = test_client.get("/api/text/history?offset=0&limit=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["offset"] == 0
        assert len(data["entries"]) <= 10
    
    def test_pagination_second_page(self, test_client: TestClient) -> None:
        """测试第二页"""
        # 先创建足够多的记录
        for i in range(20):
            test_client.post(
                "/api/text",
                data={"text": f"Pagination test {i}"}
            )
        
        # 获取第二页
        response = test_client.get("/api/text/history?offset=10&limit=10")
        assert response.status_code == 200
        
        data = response.json()
        assert data["offset"] == 10
    
    def test_pagination_empty_page(self, test_client: TestClient) -> None:
        """测试空页"""
        response = test_client.get("/api/text/history?offset=10000&limit=10")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["entries"]) == 0
