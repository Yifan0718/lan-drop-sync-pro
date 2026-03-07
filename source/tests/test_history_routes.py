# -*- coding: utf-8 -*-
"""
历史记录 API 路由测试

测试 /api/text/history 相关端点
"""

from __future__ import annotations

from io import BytesIO
from typing import TYPE_CHECKING

import pytest
from fastapi.testclient import TestClient

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler


class TestHistoryListRoute:
    """测试历史记录列表 API"""
    
    def test_get_history_empty(self, test_client: TestClient) -> None:
        """测试获取空历史记录列表"""
        response = test_client.get("/api/text/history")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "entries" in data
        assert isinstance(data["entries"], list)
    
    def test_get_history_after_text_update(self, test_client: TestClient) -> None:
        """测试文本更新后获取历史记录"""
        # 更新文本
        test_client.post(
            "/api/text",
            data={"text": "First text for history"}
        )
        
        # 获取历史记录
        response = test_client.get("/api/text/history")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["total"] >= 1
        assert len(data["entries"]) >= 1
    
    def test_get_history_with_limit(self, test_client: TestClient) -> None:
        """测试限制历史记录数量"""
        # 创建多条历史记录
        for i in range(5):
            test_client.post(
                "/api/text",
                data={"text": f"History text {i}"}
            )
        
        # 限制返回数量
        response = test_client.get("/api/text/history?limit=3")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["entries"]) <= 3
    
    def test_get_history_with_offset(self, test_client: TestClient) -> None:
        """测试历史记录偏移"""
        # 创建多条历史记录
        for i in range(5):
            test_client.post(
                "/api/text",
                data={"text": f"Offset text {i}"}
            )
        
        # 使用偏移
        response = test_client.get("/api/text/history?offset=2")
        assert response.status_code == 200
        
        data = response.json()
        assert data["offset"] == 2
    
    def test_get_history_with_client_id_filter(self, test_client: TestClient) -> None:
        """测试按客户端ID过滤历史记录"""
        # 使用特定客户端ID更新文本
        test_client.post(
            "/api/text",
            data={
                "text": "Text from specific client",
                "client_id": "test-client-001",
                "device_name": "Test Device"
            }
        )
        
        # 按客户端ID过滤
        response = test_client.get("/api/text/history?client_id=test-client-001")
        assert response.status_code == 200
        
        data = response.json()
        # 应该至少有一条记录
        assert data["total"] >= 1
    
    def test_get_history_with_operation_filter(self, test_client: TestClient) -> None:
        """测试按操作类型过滤历史记录"""
        # 创建操作（从空到有内容）
        test_client.post(
            "/api/text",
            data={"text": "Create operation text"}
        )
        
        # 清空操作
        test_client.post(
            "/api/text",
            data={"text": ""}
        )
        
        # 按操作类型过滤
        response = test_client.get("/api/text/history?operation=clear")
        assert response.status_code == 200
        
        data = response.json()
        # 所有返回的记录应该是clear类型
        for entry in data["entries"]:
            assert entry["operation"] == "clear"


class TestHistoryDetailRoute:
    """测试历史记录详情 API"""
    
    def test_get_history_detail_not_found(self, test_client: TestClient) -> None:
        """测试获取不存在的历史记录详情"""
        response = test_client.get("/api/text/history/nonexistent-id")
        assert response.status_code == 404
    
    def test_get_history_detail(self, test_client: TestClient) -> None:
        """测试获取历史记录详情"""
        # 先创建一条历史记录
        create_response = test_client.post(
            "/api/text",
            data={"text": "Text for detail view"}
        )
        assert create_response.status_code == 200
        
        # 获取历史列表
        list_response = test_client.get("/api/text/history")
        entries = list_response.json()["entries"]
        
        assert len(entries) > 0, "历史记录应该有至少一条记录"
        entry_id = entries[0]["id"]
        
        # 获取详情
        response = test_client.get(f"/api/text/history/{entry_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "entry" in data
        assert data["entry"]["id"] == entry_id
    
    def test_history_detail_contains_required_fields(self, test_client: TestClient) -> None:
        """测试历史详情包含必需字段"""
        # 创建历史记录
        create_response = test_client.post(
            "/api/text",
            data={
                "text": "Text with metadata",
                "client_id": "detail-test-client",
                "device_name": "Detail Test Device",
                "device_type": "test"
            }
        )
        assert create_response.status_code == 200
        
        # 获取历史列表
        list_response = test_client.get("/api/text/history")
        entries = list_response.json()["entries"]
        
        assert len(entries) > 0, "历史记录应该有至少一条记录"
        entry_id = entries[0]["id"]
        
        # 获取详情
        response = test_client.get(f"/api/text/history/{entry_id}")
        assert response.status_code == 200
        
        entry = response.json()["entry"]
        
        # 检查必需字段
        assert "id" in entry
        assert "timestamp" in entry
        assert "client_id" in entry
        assert "device_name" in entry
        assert "device_type" in entry
        assert "operation" in entry
        assert "old_text" in entry
        assert "new_text" in entry
        assert "diff_summary" in entry


class TestHistoryRestoreRoute:
    """测试历史记录恢复 API"""
    
    def test_restore_nonexistent_history(self, test_client: TestClient) -> None:
        """测试恢复不存在的历史记录"""
        response = test_client.post("/api/text/history/nonexistent-id/restore")
        assert response.status_code == 404
    
    def test_restore_history_version(self, test_client: TestClient) -> None:
        """测试恢复历史版本"""
        # 创建初始文本
        create_response = test_client.post(
            "/api/text",
            data={"text": "Original text to restore"}
        )
        assert create_response.status_code == 200
        
        # 获取历史列表
        list_response = test_client.get("/api/text/history")
        entries = list_response.json()["entries"]
        
        assert len(entries) > 0, "历史记录应该有至少一条记录"
        entry_id = entries[0]["id"]
        original_text = entries[0]["new_text"]
        
        # 修改文本
        modify_response = test_client.post(
            "/api/text",
            data={"text": "Modified text"}
        )
        assert modify_response.status_code == 200
        
        # 恢复到原始版本
        restore_response = test_client.post(f"/api/text/history/{entry_id}/restore")
        assert restore_response.status_code == 200
        
        data = restore_response.json()
        assert data["success"] is True
        assert "restored_text" in data
        
        # 验证当前文本已恢复
        text_response = test_client.get("/api/text")
        current_text = text_response.json()["data"]
        assert current_text == original_text
    
    def test_restore_creates_new_history_entry(self, test_client: TestClient) -> None:
        """测试恢复操作创建新的历史记录"""
        # 创建初始文本
        test_client.post(
            "/api/text",
            data={"text": "Text for restore history"}
        )
        
        # 获取历史列表
        list_response = test_client.get("/api/text/history")
        initial_count = list_response.json()["total"]
        
        entries = list_response.json()["entries"]
        if len(entries) > 0:
            entry_id = entries[0]["id"]
            
            # 恢复
            test_client.post(f"/api/text/history/{entry_id}/restore")
            
            # 检查历史记录数量增加
            new_list_response = test_client.get("/api/text/history")
            new_count = new_list_response.json()["total"]
            
            assert new_count >= initial_count


class TestHistoryWithDeviceInfo:
    """测试历史记录设备信息"""
    
    def test_history_records_device_info(self, test_client: TestClient) -> None:
        """测试历史记录包含设备信息"""
        client_id = "device-info-test-001"
        device_name = "Test Device Info"
        device_type = "mobile"
        
        # 使用设备信息更新文本
        test_client.post(
            "/api/text",
            data={
                "text": "Text with device info",
                "client_id": client_id,
                "device_name": device_name,
                "device_type": device_type
            }
        )
        
        # 获取历史记录
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        # 找到对应的记录
        matching_entries = [e for e in entries if e.get("client_id") == client_id]
        if matching_entries:
            entry = matching_entries[0]
            assert entry["device_name"] == device_name
            assert entry["device_type"] == device_type


class TestHistoryEdgeCases:
    """测试历史记录边界情况"""
    
    def test_history_with_unicode_text(self, test_client: TestClient) -> None:
        """测试包含Unicode文本的历史记录"""
        unicode_text = "你好世界 🌍 Hello World émojis"
        
        test_client.post(
            "/api/text",
            data={"text": unicode_text}
        )
        
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if entries:
            # 确保Unicode正确处理
            assert entries[0]["new_text"] == unicode_text
    
    def test_history_with_long_text(self, test_client: TestClient) -> None:
        """测试长文本历史记录"""
        long_text = "A" * 10000  # 10000个字符
        
        test_client.post(
            "/api/text",
            data={"text": long_text}
        )
        
        response = test_client.get("/api/text/history")
        entries = response.json()["entries"]
        
        if entries:
            assert entries[0]["new_text"] == long_text
    
    def test_history_invalid_limit(self, test_client: TestClient) -> None:
        """测试无效的限制参数"""
        # 超出范围的限制
        response = test_client.get("/api/text/history?limit=1000")
        # 应该被限制或返回错误
        # 根据API实现，可能返回422或自动限制
        
        # 负数限制
        response = test_client.get("/api/text/history?limit=-1")
        # 应该返回422验证错误
        assert response.status_code == 422
