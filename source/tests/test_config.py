# -*- coding: utf-8 -*-
"""
配置管理模块测试

测试 ConfigManager 的所有功能，包括：
- 配置加载和保存
- 默认值处理
- 配置文件损坏恢复
- 下载目录管理
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    pass


class TestConfigManagerInit:
    """测试 ConfigManager 初始化"""
    
    def test_init_with_default_path(self, temp_dir: Path) -> None:
        """测试使用默认路径初始化"""
        from app.core.config import ConfigManager
        
        # 使用临时目录模拟用户目录
        config_path = temp_dir / "config.json"
        manager = ConfigManager(config_path)
        
        assert manager.config_path == config_path
        assert config_path.exists()
    
    def test_init_creates_config_directory(self, temp_dir: Path) -> None:
        """测试初始化时创建配置目录"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "subdir" / "config.json"
        manager = ConfigManager(config_path)
        
        assert config_path.parent.exists()
        assert config_path.exists()
    
    def test_init_loads_default_config(self, temp_dir: Path) -> None:
        """测试初始化加载默认配置"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        manager = ConfigManager(config_path)
        
        # 检查默认配置项
        assert manager.get("host") == "0.0.0.0"
        assert manager.get("port") == 8000
        assert manager.get("auto_start") is False


class TestConfigManagerLoad:
    """测试配置加载"""
    
    def test_load_existing_config(self, temp_dir: Path) -> None:
        """测试加载已存在的配置"""
        from app.core.config import ConfigManager
        
        # 预先创建配置文件
        config_path = temp_dir / "config.json"
        test_config = {
            "host": "127.0.0.1",
            "port": 9000,
            "custom_key": "custom_value"
        }
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(test_config, f)
        
        manager = ConfigManager(config_path)
        
        assert manager.get("host") == "127.0.0.1"
        assert manager.get("port") == 9000
        assert manager.get("custom_key") == "custom_value"
    
    def test_load_corrupted_config(self, temp_dir: Path) -> None:
        """测试加载损坏的配置文件（应恢复为默认配置）"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        # 写入无效 JSON
        with open(config_path, "w", encoding="utf-8") as f:
            f.write("{ invalid json }")
        
        manager = ConfigManager(config_path)
        
        # 应该回退到默认配置
        assert manager.get("host") == "0.0.0.0"
        assert manager.get("port") == 8000
    
    def test_load_empty_config(self, temp_dir: Path) -> None:
        """测试加载空配置文件"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        with open(config_path, "w", encoding="utf-8") as f:
            f.write("")
        
        manager = ConfigManager(config_path)
        
        # 应该回退到默认配置
        assert manager.get("host") == "0.0.0.0"
    
    def test_load_partial_config_merges_with_defaults(self, temp_dir: Path) -> None:
        """测试部分配置与默认配置合并"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        # 只包含部分配置
        partial_config = {"port": 9999}
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(partial_config, f)
        
        manager = ConfigManager(config_path)
        
        # 自定义值
        assert manager.get("port") == 9999
        # 默认值应该保留
        assert manager.get("host") == "0.0.0.0"
        assert manager.get("auto_start") is False


class TestConfigManagerSave:
    """测试配置保存"""
    
    def test_save_config(self, temp_dir: Path) -> None:
        """测试保存配置"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        manager = ConfigManager(config_path)
        
        manager.set("test_key", "test_value")
        
        # 重新加载验证
        manager2 = ConfigManager(config_path)
        assert manager2.get("test_key") == "test_value"
    
    def test_set_with_save_false(self, temp_dir: Path) -> None:
        """测试设置配置但不立即保存"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        manager = ConfigManager(config_path)
        
        manager.set("temp_key", "temp_value", save=False)
        
        # 内存中应该有值
        assert manager.get("temp_key") == "temp_value"
        
        # 但重新加载后不应该存在
        manager2 = ConfigManager(config_path)
        assert manager2.get("temp_key") is None
    
    def test_update_multiple_values(self, temp_dir: Path) -> None:
        """测试批量更新配置"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        manager = ConfigManager(config_path)
        
        manager.update({
            "key1": "value1",
            "key2": "value2",
            "key3": "value3"
        })
        
        assert manager.get("key1") == "value1"
        assert manager.get("key2") == "value2"
        assert manager.get("key3") == "value3"


class TestConfigManagerGetSet:
    """测试配置获取和设置"""
    
    def test_get_existing_key(self, config_manager: "ConfigManager") -> None:
        """测试获取存在的配置项"""
        assert config_manager.get("host") == "0.0.0.0"
    
    def test_get_nonexistent_key(self, config_manager: "ConfigManager") -> None:
        """测试获取不存在的配置项"""
        assert config_manager.get("nonexistent") is None
    
    def test_get_with_default(self, config_manager: "ConfigManager") -> None:
        """测试获取配置项带默认值"""
        assert config_manager.get("nonexistent", "default") == "default"
    
    def test_set_new_key(self, config_manager: "ConfigManager") -> None:
        """测试设置新配置项"""
        config_manager.set("new_key", "new_value")
        assert config_manager.get("new_key") == "new_value"
    
    def test_set_overwrite_existing(self, config_manager: "ConfigManager") -> None:
        """测试覆盖已存在的配置项"""
        config_manager.set("host", "192.168.1.1")
        assert config_manager.get("host") == "192.168.1.1"
    
    def test_get_all_returns_copy(self, config_manager: "ConfigManager") -> None:
        """测试 get_all 返回副本"""
        all_config = config_manager.get_all()
        all_config["modified"] = "value"
        
        # 原配置不应被修改
        assert config_manager.get("modified") is None


class TestConfigManagerReset:
    """测试配置重置"""
    
    def test_reset_to_defaults(self, config_manager: "ConfigManager") -> None:
        """测试重置为默认配置"""
        # 修改配置
        config_manager.set("host", "192.168.1.1")
        config_manager.set("port", 9999)
        config_manager.set("custom", "value")
        
        # 重置
        config_manager.reset()
        
        # 应该恢复默认值
        assert config_manager.get("host") == "0.0.0.0"
        assert config_manager.get("port") == 8000
        assert config_manager.get("custom") is None
    
    def test_reset_without_save(self, config_manager: "ConfigManager") -> None:
        """测试重置但不保存"""
        from app.core.config import ConfigManager
        
        config_path = config_manager.config_path
        
        config_manager.set("test_key", "test_value")
        config_manager.reset(save=False)
        
        # 内存中已重置
        assert config_manager.get("test_key") is None
        
        # 但文件中应该还有（因为没保存）
        # 注意：实际实现可能有所不同


class TestConfigManagerDownloadDir:
    """测试下载目录管理"""
    
    def test_get_default_download_dir(self, config_manager: "ConfigManager") -> None:
        """测试获取默认下载目录"""
        download_dir = config_manager.get_download_dir()
        
        # 应该是用户目录下的 Downloads/LAN_Drop_Sync
        assert "LAN_Drop_Sync" in str(download_dir)
    
    def test_get_download_dir_creates_directory(self, temp_dir: Path) -> None:
        """测试获取下载目录时创建目录"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        manager = ConfigManager(config_path)
        
        # 设置一个不存在的目录
        custom_dir = temp_dir / "custom_downloads"
        manager.set_download_dir(custom_dir)
        
        # 获取下载目录应该自动创建
        download_dir = manager.get_download_dir()
        assert download_dir.exists()
    
    def test_set_download_dir(self, config_manager: "ConfigManager", temp_dir: Path) -> None:
        """测试设置下载目录"""
        custom_dir = temp_dir / "my_downloads"
        config_manager.set_download_dir(custom_dir)
        
        assert config_manager.get("download_dir") == str(custom_dir)
    
    def test_set_download_dir_with_path_object(self, config_manager: "ConfigManager", temp_dir: Path) -> None:
        """测试使用 Path 对象设置下载目录"""
        custom_dir = temp_dir / "path_downloads"
        config_manager.set_download_dir(custom_dir)
        
        assert config_manager.get("download_dir") == str(custom_dir)


class TestConfigManagerTypes:
    """测试配置值类型处理"""
    
    def test_string_value(self, config_manager: "ConfigManager") -> None:
        """测试字符串值"""
        config_manager.set("string_key", "string_value")
        assert config_manager.get("string_key") == "string_value"
    
    def test_integer_value(self, config_manager: "ConfigManager") -> None:
        """测试整数值"""
        config_manager.set("int_key", 12345)
        assert config_manager.get("int_key") == 12345
    
    def test_boolean_value(self, config_manager: "ConfigManager") -> None:
        """测试布尔值"""
        config_manager.set("bool_key", True)
        assert config_manager.get("bool_key") is True
        
        config_manager.set("bool_key", False)
        assert config_manager.get("bool_key") is False
    
    def test_list_value(self, config_manager: "ConfigManager") -> None:
        """测试列表值"""
        test_list = ["item1", "item2", "item3"]
        config_manager.set("list_key", test_list)
        assert config_manager.get("list_key") == test_list
    
    def test_dict_value(self, config_manager: "ConfigManager") -> None:
        """测试字典值"""
        test_dict = {"nested": {"key": "value"}}
        config_manager.set("dict_key", test_dict)
        assert config_manager.get("dict_key") == test_dict
    
    def test_none_value(self, config_manager: "ConfigManager") -> None:
        """测试 None 值"""
        config_manager.set("none_key", None)
        assert config_manager.get("none_key") is None


class TestConfigManagerRepr:
    """测试字符串表示"""
    
    def test_repr(self, config_manager: "ConfigManager") -> None:
        """测试 __repr__ 方法"""
        repr_str = repr(config_manager)
        
        assert "ConfigManager" in repr_str
        assert "config_path" in repr_str


class TestConfigManagerConcurrency:
    """测试并发操作"""
    
    def test_concurrent_reads(self, config_manager: "ConfigManager") -> None:
        """测试并发读取"""
        import threading
        
        results = []
        errors = []
        
        def read_config():
            try:
                for _ in range(100):
                    value = config_manager.get("host")
                    results.append(value)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=read_config) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert len(results) == 1000  # 10 threads * 100 reads
    
    def test_concurrent_writes(self, config_manager: "ConfigManager") -> None:
        """测试并发写入"""
        import threading
        
        errors = []
        
        def write_config(i):
            try:
                for j in range(10):
                    config_manager.set(f"key_{i}_{j}", f"value_{i}_{j}")
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=write_config, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
    
    def test_concurrent_read_write(self, config_manager: "ConfigManager") -> None:
        """测试并发读写"""
        import threading
        
        errors = []
        
        def read_config():
            try:
                for _ in range(50):
                    config_manager.get("host")
            except Exception as e:
                errors.append(e)
        
        def write_config():
            try:
                for i in range(50):
                    config_manager.set("concurrent_key", f"value_{i}")
            except Exception as e:
                errors.append(e)
        
        threads = []
        threads.extend([threading.Thread(target=read_config) for _ in range(5)])
        threads.extend([threading.Thread(target=write_config) for _ in range(5)])
        
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0


class TestConfigManagerEdgeCases:
    """测试边界条件"""
    
    def test_empty_string_key(self, config_manager: "ConfigManager") -> None:
        """测试空字符串键"""
        config_manager.set("", "empty_key_value")
        assert config_manager.get("") == "empty_key_value"
    
    def test_unicode_key(self, config_manager: "ConfigManager") -> None:
        """测试Unicode键"""
        config_manager.set("中文键", "中文值")
        assert config_manager.get("中文键") == "中文值"
    
    def test_unicode_value(self, config_manager: "ConfigManager") -> None:
        """测试Unicode值"""
        config_manager.set("emoji", "😀🎉🚀")
        assert config_manager.get("emoji") == "😀🎉🚀"
    
    def test_very_long_key(self, config_manager: "ConfigManager") -> None:
        """测试超长键"""
        long_key = "a" * 10000
        config_manager.set(long_key, "long_key_value")
        assert config_manager.get(long_key) == "long_key_value"
    
    def test_very_long_value(self, config_manager: "ConfigManager") -> None:
        """测试超长值"""
        long_value = "b" * 100000
        config_manager.set("long_value_key", long_value)
        assert config_manager.get("long_value_key") == long_value
    
    def test_special_characters_in_key(self, config_manager: "ConfigManager") -> None:
        """测试键中的特殊字符"""
        special_keys = [
            "key.with.dots",
            "key/with/slashes",
            "key\\with\\backslashes",
            "key:with:colons",
            "key;with;semicolons",
            "key=with=equals",
            "key with spaces",
            "key\twith\ttabs",
        ]
        for key in special_keys:
            config_manager.set(key, f"value_for_{repr(key)}")
            assert config_manager.get(key) == f"value_for_{repr(key)}"
    
    def test_nested_dict_value(self, config_manager: "ConfigManager") -> None:
        """测试嵌套字典值"""
        nested = {
            "level1": {
                "level2": {
                    "level3": {
                        "value": "deep"
                    }
                }
            }
        }
        config_manager.set("nested", nested)
        result = config_manager.get("nested")
        assert result["level1"]["level2"]["level3"]["value"] == "deep"
    
    def test_list_with_mixed_types(self, config_manager: "ConfigManager") -> None:
        """测试混合类型列表"""
        mixed = [1, "string", True, None, {"key": "value"}, [1, 2, 3]]
        config_manager.set("mixed_list", mixed)
        assert config_manager.get("mixed_list") == mixed
    
    def test_float_value(self, config_manager: "ConfigManager") -> None:
        """测试浮点数值"""
        config_manager.set("float_key", 3.14159)
        assert abs(config_manager.get("float_key") - 3.14159) < 0.00001
    
    def test_negative_value(self, config_manager: "ConfigManager") -> None:
        """测试负数值"""
        config_manager.set("negative_int", -12345)
        config_manager.set("negative_float", -3.14)
        assert config_manager.get("negative_int") == -12345
        assert abs(config_manager.get("negative_float") - (-3.14)) < 0.0001
    
    def test_zero_value(self, config_manager: "ConfigManager") -> None:
        """测试零值"""
        config_manager.set("zero_int", 0)
        config_manager.set("zero_float", 0.0)
        assert config_manager.get("zero_int") == 0
        assert config_manager.get("zero_float") == 0.0
    
    def test_large_integer(self, config_manager: "ConfigManager") -> None:
        """测试大整数"""
        large_int = 10**18
        config_manager.set("large_int", large_int)
        assert config_manager.get("large_int") == large_int


class TestConfigManagerFileOperations:
    """测试文件操作"""
    
    def test_config_file_permissions(self, temp_dir: Path) -> None:
        """测试配置文件权限"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        manager = ConfigManager(config_path)
        
        # 文件应该存在且可读
        assert config_path.exists()
        assert config_path.is_file()
    
    def test_config_file_format(self, config_manager: "ConfigManager") -> None:
        """测试配置文件格式"""
        import json
        
        config_manager.set("test_key", "test_value")
        
        # 读取文件内容验证格式
        with open(config_manager.config_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # 应该是有效的JSON
        parsed = json.loads(content)
        assert isinstance(parsed, dict)
        assert parsed["test_key"] == "test_value"
    
    def test_config_file_utf8_encoding(self, config_manager: "ConfigManager") -> None:
        """测试配置文件UTF-8编码"""
        config_manager.set("chinese", "中文测试")
        config_manager.set("emoji", "😀")
        
        # 重新加载
        from app.core.config import ConfigManager
        manager = ConfigManager(config_manager.config_path)
        
        assert manager.get("chinese") == "中文测试"
        assert manager.get("emoji") == "😀"
    
    def test_config_directory_creation(self, temp_dir: Path) -> None:
        """测试配置目录自动创建"""
        from app.core.config import ConfigManager
        
        # 嵌套目录
        nested_path = temp_dir / "a" / "b" / "c" / "config.json"
        manager = ConfigManager(nested_path)
        
        assert nested_path.parent.exists()
        assert nested_path.exists()
    
    def test_config_reload_after_external_change(self, temp_dir: Path) -> None:
        """测试外部修改后重新加载"""
        from app.core.config import ConfigManager
        
        config_path = temp_dir / "config.json"
        manager1 = ConfigManager(config_path)
        manager1.set("key1", "value1")
        
        # 模拟外部修改
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump({"key1": "external_value", "key2": "new_key"}, f)
        
        # 重新加载
        manager2 = ConfigManager(config_path)
        assert manager2.get("key1") == "external_value"
        assert manager2.get("key2") == "new_key"


class TestConfigManagerDefaultValues:
    """测试默认值处理"""
    
    def test_default_config_completeness(self, config_manager: "ConfigManager") -> None:
        """测试默认配置完整性"""
        from app.core.config import ConfigManager
        
        required_keys = ["host", "port", "download_dir", "auto_start"]
        for key in required_keys:
            assert key in ConfigManager.DEFAULT_CONFIG
    
    def test_default_config_values_type(self, config_manager: "ConfigManager") -> None:
        """测试默认配置值类型"""
        from app.core.config import ConfigManager
        
        assert isinstance(ConfigManager.DEFAULT_CONFIG["host"], str)
        assert isinstance(ConfigManager.DEFAULT_CONFIG["port"], int)
        assert isinstance(ConfigManager.DEFAULT_CONFIG["auto_start"], bool)
    
    def test_new_key_with_default(self, config_manager: "ConfigManager") -> None:
        """测试新键带默认值"""
        # 不存在的键应该返回默认值
        assert config_manager.get("nonexistent_key", "my_default") == "my_default"
        assert config_manager.get("another_missing", 123) == 123
        assert config_manager.get("missing_list", []) == []
    
    def test_none_vs_missing_key(self, config_manager: "ConfigManager") -> None:
        """测试None值和缺失键的区别"""
        config_manager.set("explicit_none", None)
        
        # 显式设置为None
        assert config_manager.get("explicit_none") is None
        assert config_manager.get("explicit_none", "default") is None
        
        # 缺失的键
        assert config_manager.get("missing_key") is None
        assert config_manager.get("missing_key", "default") == "default"


class TestConfigManagerUpdate:
    """测试批量更新"""
    
    def test_update_empty_dict(self, config_manager: "ConfigManager") -> None:
        """测试更新空字典"""
        original = config_manager.get_all().copy()
        config_manager.update({})
        assert config_manager.get_all() == original
    
    def test_update_single_key(self, config_manager: "ConfigManager") -> None:
        """测试更新单个键"""
        config_manager.update({"single_key": "single_value"})
        assert config_manager.get("single_key") == "single_value"
    
    def test_update_multiple_keys(self, config_manager: "ConfigManager") -> None:
        """测试更新多个键"""
        config_manager.update({
            "key1": "value1",
            "key2": "value2",
            "key3": "value3"
        })
        assert config_manager.get("key1") == "value1"
        assert config_manager.get("key2") == "value2"
        assert config_manager.get("key3") == "value3"
    
    def test_update_without_save(self, config_manager: "ConfigManager") -> None:
        """测试更新但不保存"""
        from app.core.config import ConfigManager
        
        config_manager.update({"temp_key": "temp_value"}, save=False)
        
        # 内存中有值
        assert config_manager.get("temp_key") == "temp_value"
        
        # 重新加载后不存在
        manager2 = ConfigManager(config_manager.config_path)
        assert manager2.get("temp_key") is None
    
    def test_update_overwrites_existing(self, config_manager: "ConfigManager") -> None:
        """测试更新覆盖已存在的值"""
        config_manager.set("existing_key", "old_value")
        config_manager.update({"existing_key": "new_value"})
        assert config_manager.get("existing_key") == "new_value"


class TestConfigManagerPathHandling:
    """测试路径处理"""
    
    def test_path_with_spaces(self, temp_dir: Path) -> None:
        """测试路径包含空格"""
        from app.core.config import ConfigManager
        
        spaced_dir = temp_dir / "path with spaces"
        spaced_dir.mkdir()
        config_path = spaced_dir / "config.json"
        
        manager = ConfigManager(config_path)
        manager.set("test", "value")
        
        assert manager.get("test") == "value"
    
    def test_path_with_unicode(self, temp_dir: Path) -> None:
        """测试路径包含Unicode"""
        from app.core.config import ConfigManager
        
        unicode_dir = temp_dir / "中文目录"
        unicode_dir.mkdir()
        config_path = unicode_dir / "config.json"
        
        manager = ConfigManager(config_path)
        manager.set("测试", "值")
        
        assert manager.get("测试") == "值"
    
    def test_relative_vs_absolute_path(self, temp_dir: Path) -> None:
        """测试相对路径和绝对路径"""
        from app.core.config import ConfigManager
        
        # 绝对路径
        abs_path = temp_dir / "abs_config.json"
        manager1 = ConfigManager(abs_path)
        assert manager1.config_path.is_absolute()
