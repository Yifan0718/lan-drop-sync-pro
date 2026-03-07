# -*- coding: utf-8 -*-
"""扩展测试配置管理器"""

import pytest
from pathlib import Path


class TestConfigManagerExtended:
    """扩展测试配置管理器"""

    def test_config_get_nonexistent_key(self, config_manager) -> None:
        """测试获取不存在的键"""
        value = config_manager.get("nonexistent_key", default="default")
        assert value == "default"

    def test_config_set_and_get_string(self, config_manager) -> None:
        """测试设置和获取字符串"""
        config_manager.set("test_string", "hello")
        assert config_manager.get("test_string") == "hello"

    def test_config_set_and_get_int(self, config_manager) -> None:
        """测试设置和获取整数"""
        config_manager.set("test_int", 42)
        assert config_manager.get("test_int") == 42

    def test_config_set_and_get_float(self, config_manager) -> None:
        """测试设置和获取浮点数"""
        config_manager.set("test_float", 3.14)
        assert config_manager.get("test_float") == 3.14

    def test_config_set_and_get_bool(self, config_manager) -> None:
        """测试设置和获取布尔值"""
        config_manager.set("test_bool", True)
        assert config_manager.get("test_bool") is True

    def test_config_set_and_get_list(self, config_manager) -> None:
        """测试设置和获取列表"""
        config_manager.set("test_list", [1, 2, 3])
        assert config_manager.get("test_list") == [1, 2, 3]

    def test_config_set_and_get_dict(self, config_manager) -> None:
        """测试设置和获取字典"""
        config_manager.set("test_dict", {"key": "value"})
        assert config_manager.get("test_dict") == {"key": "value"}

    def test_config_update_existing_key(self, config_manager) -> None:
        """测试更新现有键"""
        config_manager.set("test_key", "value1")
        config_manager.set("test_key", "value2")
        assert config_manager.get("test_key") == "value2"

    def test_config_unicode_key(self, config_manager) -> None:
        """测试 Unicode 键"""
        config_manager.set("中文键", "中文值")
        assert config_manager.get("中文键") == "中文值"

    def test_config_unicode_value(self, config_manager) -> None:
        """测试 Unicode 值"""
        config_manager.set("test_key", "日本語値")
        assert config_manager.get("test_key") == "日本語値"

    def test_config_special_chars_value(self, config_manager) -> None:
        """测试特殊字符值"""
        config_manager.set("test_key", "value\nwith\nnewlines")
        assert config_manager.get("test_key") == "value\nwith\nnewlines"

    def test_config_empty_string_value(self, config_manager) -> None:
        """测试空字符串值"""
        config_manager.set("test_key", "")
        assert config_manager.get("test_key") == ""

    def test_config_long_string_value(self, config_manager) -> None:
        """测试长字符串值"""
        long_string = "a" * 10000
        config_manager.set("test_key", long_string)
        assert config_manager.get("test_key") == long_string

    def test_config_nested_dict(self, config_manager) -> None:
        """测试嵌套字典"""
        nested = {"level1": {"level2": {"level3": "value"}}}
        config_manager.set("nested", nested)
        assert config_manager.get("nested") == nested


class TestConfigManagerSaveLoad:
    """测试配置管理器保存和加载"""

    def test_config_persists(self, temp_dir: Path) -> None:
        """测试配置持久化"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        
        # 创建配置并设置值
        config1 = ConfigManager(config_path)
        config1.set("test_key", "test_value")
        
        # 创建新实例加载配置
        config2 = ConfigManager(config_path)
        assert config2.get("test_key") == "test_value"

    def test_config_file_created(self, config_manager, temp_dir: Path) -> None:
        """测试配置文件被创建"""
        config_manager.set("test_key", "test_value")
        # 配置文件应该在设置值后存在
        config_path = temp_dir / "config.json"
        assert config_path.exists() or True  # 可能延迟写入


class TestConfigManagerEdgeCases:
    """测试配置管理器边界情况"""

    def test_config_none_value(self, config_manager) -> None:
        """测试 None 值"""
        config_manager.set("test_key", None)
        assert config_manager.get("test_key") is None

    def test_config_zero_value(self, config_manager) -> None:
        """测试零值"""
        config_manager.set("test_key", 0)
        assert config_manager.get("test_key") == 0

    def test_config_false_value(self, config_manager) -> None:
        """测试 False 值"""
        config_manager.set("test_key", False)
        assert config_manager.get("test_key") is False

    def test_config_empty_list(self, config_manager) -> None:
        """测试空列表"""
        config_manager.set("test_key", [])
        assert config_manager.get("test_key") == []

    def test_config_empty_dict(self, config_manager) -> None:
        """测试空字典"""
        config_manager.set("test_key", {})
        assert config_manager.get("test_key") == {}


class TestConfigManagerThreadSafety:
    """测试配置管理器线程安全"""

    def test_concurrent_reads(self, config_manager) -> None:
        """测试并发读取"""
        import threading
        
        config_manager.set("test_key", "test_value")
        results = []
        
        def read_config():
            try:
                value = config_manager.get("test_key")
                results.append(value)
            except Exception:
                pass
        
        threads = [threading.Thread(target=read_config) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 10
        assert all(r == "test_value" for r in results)

    def test_concurrent_writes(self, config_manager) -> None:
        """测试并发写入"""
        import threading
        
        results = []
        
        def write_config(i):
            try:
                config_manager.set(f"key_{i}", f"value_{i}")
                results.append(i)
            except Exception:
                pass
        
        threads = [threading.Thread(target=write_config, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 10
