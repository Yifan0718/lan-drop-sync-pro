# -*- coding: utf-8 -*-
"""测试边界条件"""

import pytest
from pathlib import Path


class TestEdgeCasesConfig:
    """测试配置边界条件"""

    def test_config_empty_key(self, config_manager) -> None:
        """测试空键"""
        value = config_manager.get("", default="default")
        assert value == "default"

    def test_config_special_key(self, config_manager) -> None:
        """测试特殊键"""
        config_manager.set("special!@#$%", "value")
        assert config_manager.get("special!@#$%") == "value"

    def test_config_numeric_key(self, config_manager) -> None:
        """测试数字键"""
        config_manager.set("123", "value")
        assert config_manager.get("123") == "value"

    def test_config_unicode_key(self, config_manager) -> None:
        """测试 Unicode 键"""
        config_manager.set("键", "值")
        assert config_manager.get("键") == "值"


class TestEdgeCasesFileHandler:
    """测试文件处理器边界条件"""

    def test_file_handler_empty_filename(self, file_handler, temp_dir: Path) -> None:
        """测试空文件名"""
        test_file = temp_dir / "empty.txt"
        test_file.write_text("")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None

    def test_file_handler_nonexistent_file(self, file_handler) -> None:
        """测试不存在的文件"""
        assert file_handler.file_exists("nonexistent.txt") is False

    def test_file_handler_delete_nonexistent(self, file_handler) -> None:
        """测试删除不存在的文件"""
        result = file_handler.delete_file("nonexistent.txt")
        assert result is False


class TestEdgeCasesTextHistory:
    """测试文本历史边界条件"""

    def test_text_history_empty_text(self, text_history_manager) -> None:
        """测试空文本"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="",
            client_id="test"
        )
        # 空文本变化应该返回 noop
        assert entry.operation == "noop"

    def test_text_history_same_text(self, text_history_manager) -> None:
        """测试相同文本"""
        entry = text_history_manager.add_entry(
            old_text="same",
            new_text="same",
            client_id="test"
        )
        # 相同文本应该返回 noop
        assert entry.operation == "noop"

    def test_text_history_long_text(self, text_history_manager) -> None:
        """测试长文本"""
        long_text = "a" * 10000
        entry = text_history_manager.add_entry(
            old_text="",
            new_text=long_text,
            client_id="test"
        )
        assert entry.new_text == long_text


class TestEdgeCasesNetwork:
    """测试网络边界条件"""

    def test_network_get_local_ips_not_empty(self) -> None:
        """测试获取本地 IP 不为空"""
        from app.core.network import get_local_ips
        ips = get_local_ips()
        assert len(ips) > 0

    def test_network_ips_are_strings(self) -> None:
        """测试 IP 是字符串"""
        from app.core.network import get_local_ips
        ips = get_local_ips()
        for ip in ips:
                assert isinstance(ip, str)


class TestEdgeCasesWebSocket:
    """测试 WebSocket 边界条件"""

    def test_websocket_empty_message(self, test_client) -> None:
        """测试空消息"""
        import json
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            ws.send_text("")
            # 不应该断开连接

    def test_websocket_large_message(self, test_client) -> None:
        """测试大消息"""
        import json
        with test_client.websocket_connect("/ws/text") as ws:
            ws.receive_text()
            large_text = "a" * 10000
            ws.send_text(json.dumps({
                "type": "text_update",
                "text": large_text
            }))


class TestEdgeCasesRoutes:
    """测试路由边界条件"""

    def test_route_invalid_method(self, test_client) -> None:
        """测试无效方法"""
        response = test_client.delete("/api/health")
        assert response.status_code == 405

    def test_route_invalid_path(self, test_client) -> None:
        """测试无效路径"""
        response = test_client.get("/api/nonexistent")
        assert response.status_code == 404

    def test_route_text_post_empty(self, test_client) -> None:
        """测试空文本 POST"""
        response = test_client.post("/api/text", json={"text": ""})
        assert response.status_code == 200


class TestEdgeCasesConcurrency:
    """测试并发边界条件"""

    def test_concurrent_config_reads(self, config_manager) -> None:
        """测试并发配置读取"""
        import threading
        
        config_manager.set("key", "value")
        results = []
        
        def read_config():
            try:
                value = config_manager.get("key")
                results.append(value)
            except Exception:
                pass
        
        threads = [threading.Thread(target=read_config) for _ in range(10)]
        for t in threads:
                t.start()
        for t in threads:
                t.join()
        
        assert len(results) == 10
        assert all(r == "value" for r in results)

    def test_concurrent_file_list_reads(self, file_handler) -> None:
        """测试并发文件列表读取"""
        import threading
        
        results = []
        
        def read_files():
            try:
                files = file_handler.get_files_list()
                results.append(files)
            except Exception:
                pass
        
        threads = [threading.Thread(target=read_files) for _ in range(5)]
        for t in threads:
                t.start()
        for t in threads:
                t.join()
        
        assert len(results) == 5
