# -*- coding: utf-8 -*-
"""测试更多核心模块"""

import pytest
from pathlib import Path


class TestMoreConfig:
    """测试更多配置"""

    def test_config_set_get_string(self, config_manager) -> None:
        """测试配置设置和获取字符串"""
        config_manager.set("key1", "value1")
        assert config_manager.get("key1") == "value1"

    def test_config_set_get_int(self, config_manager) -> None:
        """测试配置设置和获取整数"""
        config_manager.set("key2", 42)
        assert config_manager.get("key2") == 42

    def test_config_set_get_dict(self, config_manager) -> None:
        """测试配置设置和获取字典"""
        config_manager.set("key3", {"nested": "value"})
        assert config_manager.get("key3") == {"nested": "value"}

    def test_config_set_get_list(self, config_manager) -> None:
        """测试配置设置和获取列表"""
        config_manager.set("key4", [1, 2, 3])
        assert config_manager.get("key4") == [1, 2, 3]

    def test_config_get_default(self, config_manager) -> None:
        """测试配置获取默认值"""
        value = config_manager.get("nonexistent", default="default")
        assert value == "default"

    def test_config_update_value(self, config_manager) -> None:
        """测试配置更新值"""
        config_manager.set("key", "value1")
        config_manager.set("key", "value2")
        assert config_manager.get("key") == "value2"


class TestMoreFileHandler:
    """测试更多文件处理器"""

    def test_file_handler_save_file(self, file_handler, temp_dir: Path) -> None:
        """测试文件处理器保存文件"""
        test_file = temp_dir / "test.txt"
        test_file.write_text("test content")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None

    def test_file_handler_get_files_list(self, file_handler) -> None:
        """测试文件处理器获取文件列表"""
        files = file_handler.get_files_list()
        assert isinstance(files, list)

    def test_file_handler_file_exists_false(self, file_handler) -> None:
        """测试文件处理器文件不存在"""
        assert file_handler.file_exists("nonexistent.txt") is False

    def test_file_handler_delete_nonexistent(self, file_handler) -> None:
        """测试文件处理器删除不存在的文件"""
        result = file_handler.delete_file("nonexistent.txt")
        assert result is False


class TestMoreTextHistory:
    """测试更多文本历史"""

    def test_text_history_add_entry(self, text_history_manager) -> None:
        """测试文本历史添加条目"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="hello",
            client_id="test"
        )
        assert entry is not None

    def test_text_history_get_entries(self, text_history_manager) -> None:
        """测试文本历史获取条目"""
        entries = text_history_manager.get_entries()
        assert isinstance(entries, list)

    def test_text_history_clear_all(self, text_history_manager) -> None:
        """测试文本历史清空所有"""
        text_history_manager.add_entry("", "test", "test")
        text_history_manager.clear_all()
        entries = text_history_manager.get_entries()
        assert len(entries) == 0


class TestMoreNetwork:
    """测试更多网络"""

    def test_network_get_local_ips(self) -> None:
        """测试网络获取本地 IP"""
        from app.core.network import get_local_ips
        ips = get_local_ips()
        assert isinstance(ips, list)
        assert len(ips) > 0

    def test_network_ips_are_strings(self) -> None:
        """测试网络 IP 是字符串"""
        from app.core.network import get_local_ips
        ips = get_local_ips()
        for ip in ips:
            assert isinstance(ip, str)
