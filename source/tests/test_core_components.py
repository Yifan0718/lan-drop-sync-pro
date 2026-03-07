# -*- coding: utf-8 -*-
"""测试核心组件"""

import pytest
from pathlib import Path


class TestCoreComponents:
    """测试核心组件"""

    def test_import_config(self) -> None:
        """测试导入配置"""
        from app.core.config import ConfigManager
        assert ConfigManager is not None

    def test_import_file_handler(self) -> None:
        """测试导入文件处理器"""
        from app.core.file_handler import FileHandler
        assert FileHandler is not None

    def test_import_text_history(self) -> None:
        """测试导入文本历史"""
        from app.core.text_history import TextHistoryManager
        assert TextHistoryManager is not None

    def test_import_network(self) -> None:
        """测试导入网络"""
        from app.core import network
        assert network is not None


class TestConfigManagerBasic:
    """测试配置管理器基本功能"""

    def test_config_can_be_created(self, temp_dir: Path) -> None:
        """测试配置可以创建"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        assert config is not None

    def test_config_has_get_method(self, temp_dir: Path) -> None:
        """测试配置有获取方法"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        assert hasattr(config, "get")

    def test_config_has_set_method(self, temp_dir: Path) -> None:
        """测试配置有设置方法"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        assert hasattr(config, "set")

    def test_config_get_default(self, temp_dir: Path) -> None:
        """测试配置获取默认值"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        value = config.get("nonexistent", default="default")
        assert value == "default"

    def test_config_set_and_get(self, temp_dir: Path) -> None:
        """测试配置设置和获取"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        config.set("key", "value")
        assert config.get("key") == "value"

    def test_config_set_int(self, temp_dir: Path) -> None:
        """测试配置设置整数"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        config.set("int_key", 42)
        assert config.get("int_key") == 42

    def test_config_set_dict(self, temp_dir: Path) -> None:
        """测试配置设置字典"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        config.set("dict_key", {"nested": "value"})
        assert config.get("dict_key") == {"nested": "value"}

    def test_config_set_list(self, temp_dir: Path) -> None:
        """测试配置设置列表"""
        from app.core.config import ConfigManager
        config = ConfigManager(temp_dir / "config.json")
        config.set("list_key", [1, 2, 3])
        assert config.get("list_key") == [1, 2, 3]


class TestFileHandlerBasic:
    """测试文件处理器基本功能"""

    def test_file_handler_can_be_created(self, temp_dir: Path) -> None:
        """测试文件处理器可以创建"""
        from app.core.file_handler import FileHandler
        handler = FileHandler(temp_dir / "files")
        assert handler is not None

    def test_file_handler_has_save_method(self, temp_dir: Path) -> None:
        """测试文件处理器有保存方法"""
        from app.core.file_handler import FileHandler
        handler = FileHandler(temp_dir / "files")
        assert hasattr(handler, "save_file_from_path")

    def test_file_handler_has_delete_method(self, temp_dir: Path) -> None:
        """测试文件处理器有删除方法"""
        from app.core.file_handler import FileHandler
        handler = FileHandler(temp_dir / "files")
        assert hasattr(handler, "delete_file")

    def test_file_handler_has_list_method(self, temp_dir: Path) -> None:
        """测试文件处理器有列表方法"""
        from app.core.file_handler import FileHandler
        handler = FileHandler(temp_dir / "files")
        assert hasattr(handler, "get_files_list")

    def test_file_handler_has_exists_method(self, temp_dir: Path) -> None:
        """测试文件处理器有存在方法"""
        from app.core.file_handler import FileHandler
        handler = FileHandler(temp_dir / "files")
        assert hasattr(handler, "file_exists")

    def test_file_handler_initial_list_empty(self, temp_dir: Path) -> None:
        """测试文件处理器初始列表为空"""
        from app.core.file_handler import FileHandler
        handler = FileHandler(temp_dir / "files")
        files = handler.get_files_list()
        assert files == []

    def test_file_handler_delete_nonexistent(self, temp_dir: Path) -> None:
        """测试文件处理器删除不存在的文件"""
        from app.core.file_handler import FileHandler
        handler = FileHandler(temp_dir / "files")
        result = handler.delete_file("nonexistent.txt")
        assert result is False


class TestTextHistoryManagerBasic:
    """测试文本历史管理器基本功能"""

    def test_text_history_can_be_created(self, temp_dir: Path) -> None:
        """测试文本历史可以创建"""
        from app.core.text_history import TextHistoryManager, reset_text_history_manager
        reset_text_history_manager()
        manager = TextHistoryManager(config_dir=temp_dir)
        assert manager is not None

    def test_text_history_has_add_entry_method(self, temp_dir: Path) -> None:
        """测试文本历史有添加条目方法"""
        from app.core.text_history import TextHistoryManager, reset_text_history_manager
        reset_text_history_manager()
        manager = TextHistoryManager(config_dir=temp_dir)
        assert hasattr(manager, "add_entry")

    def test_text_history_has_get_entries_method(self, temp_dir: Path) -> None:
        """测试文本历史有获取条目方法"""
        from app.core.text_history import TextHistoryManager, reset_text_history_manager
        reset_text_history_manager()
        manager = TextHistoryManager(config_dir=temp_dir)
        assert hasattr(manager, "get_entries")

    def test_text_history_has_clear_method(self, temp_dir: Path) -> None:
        """测试文本历史有清空方法"""
        from app.core.text_history import TextHistoryManager, reset_text_history_manager
        reset_text_history_manager()
        manager = TextHistoryManager(config_dir=temp_dir)
        assert hasattr(manager, "clear_all")

    def test_text_history_initial_entries_empty(self, temp_dir: Path) -> None:
        """测试文本历史初始条目为空"""
        from app.core.text_history import TextHistoryManager, reset_text_history_manager
        reset_text_history_manager()
        manager = TextHistoryManager(config_dir=temp_dir)
        entries = manager.get_entries()
        assert entries == []


class TestNetworkFunctionsBasic:
    """测试网络函数基本功能"""

    def test_network_has_get_local_ips(self) -> None:
        """测试网络有获取本地 IP"""
        from app.core.network import get_local_ips
        assert callable(get_local_ips)

    def test_network_get_local_ips_returns_list(self) -> None:
        """测试网络获取本地 IP 返回列表"""
        from app.core.network import get_local_ips
        ips = get_local_ips()
        assert isinstance(ips, list)

    def test_network_get_local_ips_not_empty(self) -> None:
        """测试网络获取本地 IP 不为空"""
        from app.core.network import get_local_ips
        ips = get_local_ips()
        assert len(ips) > 0


class TestCoreModule:
    """测试核心模块"""

    def test_core_module_exists(self) -> None:
        """测试核心模块存在"""
        from app import core
        assert core is not None

    def test_core_has_config(self) -> None:
        """测试核心有配置"""
        from app.core import config
        assert config is not None

    def test_core_has_file_handler(self) -> None:
        """测试核心有文件处理器"""
        from app.core import file_handler
        assert file_handler is not None

    def test_core_has_text_history(self) -> None:
        """测试核心有文本历史"""
        from app.core import text_history
        assert text_history is not None

    def test_core_has_network(self) -> None:
        """测试核心有网络"""
        from app.core import network
        assert network is not None
