# -*- coding: utf-8 -*-
"""
文本历史记录测试
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    pass


class TestTextHistoryEntry:
    """测试 TextHistoryEntry 数据类"""
    
    def test_create_entry(self) -> None:
        """测试创建历史记录条目"""
        from app.core.text_history import TextHistoryEntry
        
        entry = TextHistoryEntry(
            id="test-id-123",
            timestamp=1234567890.0,
            client_id="client-001",
            device_name="Test Device",
            device_type="pc",
            operation="update",
            old_text="Hello",
            new_text="Hello World",
            diff_summary="+6字符"
        )
        
        assert entry.id == "test-id-123"
        assert entry.client_id == "client-001"
        assert entry.device_name == "Test Device"
        assert entry.operation == "update"
        assert entry.old_text == "Hello"
        assert entry.new_text == "Hello World"
    
    def test_entry_to_dict(self) -> None:
        """测试条目转换为字典"""
        from app.core.text_history import TextHistoryEntry
        
        entry = TextHistoryEntry(
            id="test-id",
            timestamp=1234567890.0,
            client_id="client-001",
            device_name="Test",
            device_type="phone",
            operation="create",
            old_text="",
            new_text="New text",
            diff_summary="+8字符"
        )
        
        data = entry.to_dict()
        
        assert isinstance(data, dict)
        assert data["id"] == "test-id"
        assert data["device_name"] == "Test"
        assert data["new_text"] == "New text"
    
    def test_entry_from_dict(self) -> None:
        """测试从字典创建条目"""
        from app.core.text_history import TextHistoryEntry
        
        data = {
            "id": "from-dict-id",
            "timestamp": 1234567890.0,
            "client_id": "client-002",
            "device_name": "Browser",
            "device_type": "browser",
            "operation": "clear",
            "old_text": "Old content",
            "new_text": "",
            "diff_summary": "-11字符"
        }
        
        entry = TextHistoryEntry.from_dict(data)
        
        assert entry.id == "from-dict-id"
        assert entry.device_type == "browser"
        assert entry.operation == "clear"


class TestTextHistoryManager:
    """测试 TextHistoryManager"""
    
    @pytest.fixture
    def temp_config_dir(self, tmp_path: Path) -> Path:
        """创建临时配置目录"""
        config_dir = tmp_path / "test_config"
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir
    
    @pytest.fixture
    def history_manager(self, temp_config_dir: Path):
        """创建历史记录管理器"""
        from app.core.text_history import TextHistoryManager
        
        manager = TextHistoryManager(config_dir=temp_config_dir, max_entries=10)
        yield manager
        
        # 清理
        manager.clear_all()
    
    def test_init_creates_directory(self, tmp_path: Path) -> None:
        """测试初始化创建目录"""
        from app.core.text_history import TextHistoryManager
        
        config_dir = tmp_path / "new_config"
        manager = TextHistoryManager(config_dir=config_dir)
        
        assert config_dir.exists()
        manager.clear_all()
    
    def test_add_entry(self, history_manager) -> None:
        """测试添加历史记录"""
        entry = history_manager.add_entry(
            old_text="",
            new_text="First text",
            client_id="client-001",
            device_name="PC",
            device_type="pc"
        )
        
        assert entry.id != ""
        assert entry.operation == "create"
        assert entry.old_text == ""
        assert entry.new_text == "First text"
        assert entry.diff_summary == "+10字符"
    
    def test_add_update_entry(self, history_manager) -> None:
        """测试添加更新记录"""
        # 先创建
        history_manager.add_entry(
            old_text="",
            new_text="Initial",
            client_id="client-001",
            device_name="PC",
            device_type="pc"
        )
        
        # 再更新
        entry = history_manager.add_entry(
            old_text="Initial",
            new_text="Initial Updated",
            client_id="client-001",
            device_name="PC",
            device_type="pc"
        )
        
        assert entry.operation == "update"
        assert entry.old_text == "Initial"
        assert entry.new_text == "Initial Updated"
    
    def test_add_clear_entry(self, history_manager) -> None:
        """测试添加清空记录"""
        # 先创建
        history_manager.add_entry(
            old_text="",
            new_text="Text to clear",
            client_id="client-001",
            device_name="PC",
            device_type="pc"
        )
        
        # 再清空
        entry = history_manager.add_entry(
            old_text="Text to clear",
            new_text="",
            client_id="client-001",
            device_name="PC",
            device_type="pc"
        )
        
        assert entry.operation == "clear"
        assert entry.old_text == "Text to clear"
        assert entry.new_text == ""
    
    def test_get_entries_empty(self, history_manager) -> None:
        """测试获取空历史记录"""
        entries = history_manager.get_entries()
        assert entries == []
    
    def test_get_entries_with_data(self, history_manager) -> None:
        """测试获取有数据的历史记录"""
        history_manager.add_entry("", "Text 1", "client-001", "PC", "pc")
        history_manager.add_entry("Text 1", "Text 2", "client-001", "PC", "pc")
        
        entries = history_manager.get_entries()
        
        assert len(entries) == 2
        # 最新的在前面
        assert entries[0].new_text == "Text 2"
        assert entries[1].new_text == "Text 1"
    
    def test_get_entries_with_limit(self, history_manager) -> None:
        """测试限制获取数量"""
        for i in range(5):
            history_manager.add_entry(
                f"old_{i}", f"new_{i}", 
                "client-001", "PC", "pc"
            )
        
        entries = history_manager.get_entries(limit=3)
        
        assert len(entries) == 3
    
    def test_get_total_count(self, history_manager) -> None:
        """测试获取总数"""
        assert history_manager.get_total_count() == 0
        
        history_manager.add_entry("", "Text 1", "c1", "PC", "pc")
        assert history_manager.get_total_count() == 1
        
        history_manager.add_entry("Text 1", "Text 2", "c1", "PC", "pc")
        assert history_manager.get_total_count() == 2
    
    def test_clear_all(self, history_manager) -> None:
        """测试清空所有记录"""
        history_manager.add_entry("", "Text", "c1", "PC", "pc")
        history_manager.add_entry("Text", "More Text", "c1", "PC", "pc")
        
        assert history_manager.get_total_count() == 2
        
        history_manager.clear_all()
        
        assert history_manager.get_total_count() == 0
    
    def test_max_entries_limit(self, temp_config_dir: Path) -> None:
        """测试最大记录数限制"""
        from app.core.text_history import TextHistoryManager
        
        manager = TextHistoryManager(config_dir=temp_config_dir, max_entries=3)
        
        # 添加 5 条记录
        for i in range(5):
            manager.add_entry(f"old_{i}", f"new_{i}", "c1", "PC", "pc")
        
        # 应该只保留最新的 3 条
        assert manager.get_total_count() == 3
        
        # 最新的记录应该保留
        entries = manager.get_entries()
        assert entries[0].new_text == "new_4"
        
        manager.clear_all()
    
    def test_persistence(self, temp_config_dir: Path) -> None:
        """测试持久化存储"""
        from app.core.text_history import TextHistoryManager
        
        # 创建管理器并添加记录
        manager1 = TextHistoryManager(config_dir=temp_config_dir)
        manager1.add_entry("", "Persistent text", "c1", "PC", "pc")
        
        # 创建新的管理器实例
        manager2 = TextHistoryManager(config_dir=temp_config_dir)
        
        # 应该能加载之前的记录
        entries = manager2.get_entries()
        assert len(entries) == 1
        assert entries[0].new_text == "Persistent text"
        
        manager2.clear_all()
    


class TestTextHistoryDiffSummary:
    """测试差异摘要计算"""
    
    def test_diff_summary_addition(self) -> None:
        """测试添加字符的摘要"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("Hello", "Hello World")
        assert summary == "+6字符"
    
    def test_diff_summary_deletion(self) -> None:
        """测试删除字符的摘要"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("Hello World", "Hello")
        assert summary == "-6字符"
    
    def test_diff_summary_no_change_same_text(self) -> None:
        """测试相同文本的摘要"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("Hello", "Hello")
        assert summary == "无变化"
    
    def test_diff_summary_no_change_different_text(self) -> None:
        """测试长度相同但内容不同的摘要"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("Hello", "World")
        assert summary == "内容变化(长度不变)"


class TestTextHistoryOperation:
    """测试操作类型判断"""
    
    def test_operation_create(self) -> None:
        """测试创建操作"""
        from app.core.text_history import TextHistoryManager
        
        op = TextHistoryManager._determine_operation("", "New text")
        assert op == "create"
    
    def test_operation_clear(self) -> None:
        """测试清空操作"""
        from app.core.text_history import TextHistoryManager
        
        op = TextHistoryManager._determine_operation("Old text", "")
        assert op == "clear"
    
    def test_operation_update(self) -> None:
        """测试更新操作"""
        from app.core.text_history import TextHistoryManager
        
        op = TextHistoryManager._determine_operation("Old", "New")
        assert op == "update"
    
    def test_operation_both_empty(self) -> None:
        """测试双方都为空"""
        from app.core.text_history import TextHistoryManager
        
        op = TextHistoryManager._determine_operation("", "")
        assert op == "update"


class TestTextHistoryManagerSingleton:
    """测试单例模式"""
    
    def test_get_text_history_manager_returns_singleton(self, tmp_path: Path) -> None:
        """测试获取单例管理器"""
        from app.core.text_history import get_text_history_manager, reset_text_history_manager
        
        # 重置以确保干净状态
        reset_text_history_manager()
        
        manager1 = get_text_history_manager()
        manager2 = get_text_history_manager()
        
        assert manager1 is manager2
        
        # 清理
        manager1.clear_all()
        reset_text_history_manager()


class TestTextHistoryEntryExtended:
    """扩展测试 TextHistoryEntry"""
    
    def test_entry_with_unicode_content(self) -> None:
        """测试Unicode内容"""
        from app.core.text_history import TextHistoryEntry
        
        entry = TextHistoryEntry(
            id="unicode-test",
            timestamp=1234567890.0,
            client_id="client-001",
            device_name="中文设备",
            device_type="phone",
            operation="update",
            old_text="你好世界",
            new_text="你好宇宙🌍",
            diff_summary="+1字符"
        )
        
        assert entry.device_name == "中文设备"
        assert entry.old_text == "你好世界"
        assert entry.new_text == "你好宇宙🌍"
    
    def test_entry_with_long_text(self) -> None:
        """测试长文本"""
        from app.core.text_history import TextHistoryEntry
        
        long_text = "a" * 10000
        entry = TextHistoryEntry(
            id="long-text",
            timestamp=1234567890.0,
            client_id="client-001",
            device_name="PC",
            device_type="pc",
            operation="update",
            old_text="",
            new_text=long_text,
            diff_summary=f"+{len(long_text)}字符"
        )
        
        assert entry.new_text == long_text
    
    def test_entry_serialization_roundtrip(self) -> None:
        """测试序列化往返"""
        from app.core.text_history import TextHistoryEntry
        
        original = TextHistoryEntry(
            id="roundtrip",
            timestamp=1234567890.0,
            client_id="client-001",
            device_name="Test",
            device_type="browser",
            operation="update",
            old_text="Before",
            new_text="After",
            diff_summary="+1字符"
        )
        
        # 转换为字典再转回
        data = original.to_dict()
        restored = TextHistoryEntry.from_dict(data)
        
        assert restored.id == original.id
        assert restored.timestamp == original.timestamp
        assert restored.client_id == original.client_id
        assert restored.device_name == original.device_name
        assert restored.device_type == original.device_type
        assert restored.operation == original.operation
        assert restored.old_text == original.old_text
        assert restored.new_text == original.new_text
        assert restored.diff_summary == original.diff_summary


class TestTextHistoryManagerExtended:
    """扩展测试 TextHistoryManager"""
    
    @pytest.fixture
    def temp_config_dir(self, tmp_path: Path) -> Path:
        """创建临时配置目录"""
        config_dir = tmp_path / "test_config"
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir
    
    @pytest.fixture
    def history_manager(self, temp_config_dir: Path):
        """创建历史记录管理器"""
        from app.core.text_history import TextHistoryManager
        
        manager = TextHistoryManager(config_dir=temp_config_dir, max_entries=100)
        yield manager
        
        # 清理
        manager.clear_all()
    
    def test_get_entry_by_id(self, history_manager) -> None:
        """测试通过ID获取条目"""
        entry = history_manager.add_entry("", "Test text", "c1", "PC", "pc")
        
        retrieved = history_manager.get_entry(entry.id)
        
        assert retrieved is not None
        assert retrieved.id == entry.id
        assert retrieved.new_text == "Test text"
    
    def test_get_entry_by_nonexistent_id(self, history_manager) -> None:
        """测试获取不存在的ID"""
        retrieved = history_manager.get_entry("nonexistent-id")
        assert retrieved is None
    
    def test_get_entry_returns_correct_one(self, history_manager) -> None:
        """测试获取正确的条目"""
        # 添加多个版本
        entry1 = history_manager.add_entry("", "Version 1", "c1", "PC", "pc")
        entry2 = history_manager.add_entry("Version 1", "Version 2", "c1", "PC", "pc")
        entry3 = history_manager.add_entry("Version 2", "Version 3", "c1", "PC", "pc")
        
        # 获取特定条目
        retrieved = history_manager.get_entry(entry2.id)
        
        assert retrieved is not None
        assert retrieved.new_text == "Version 2"
    
    def test_entries_in_reverse_order(self, history_manager) -> None:
        """测试条目按时间倒序排列"""
        history_manager.add_entry("", "First", "c1", "PC", "pc")
        history_manager.add_entry("First", "Second", "c1", "PC", "pc")
        history_manager.add_entry("Second", "Third", "c1", "PC", "pc")
        
        entries = history_manager.get_entries()
        
        # 最新的应该在前面
        assert entries[0].new_text == "Third"
        assert entries[1].new_text == "Second"
        assert entries[2].new_text == "First"
    
    def test_get_entries_with_offset(self, history_manager) -> None:
        """测试带偏移量获取条目"""
        for i in range(10):
            history_manager.add_entry(f"old_{i}", f"new_{i}", "c1", "PC", "pc")
        
        # 获取第一页
        page1 = history_manager.get_entries(limit=5, offset=0)
        assert len(page1) == 5
        
        # 获取第二页
        page2 = history_manager.get_entries(limit=5, offset=5)
        assert len(page2) == 5
        
        # 确保不重叠
        page1_ids = {e.id for e in page1}
        page2_ids = {e.id for e in page2}
        assert page1_ids.isdisjoint(page2_ids)
    
    def test_multiple_clients(self, history_manager) -> None:
        """测试多客户端"""
        history_manager.add_entry("", "Client1 text", "client-1", "Phone", "phone")
        history_manager.add_entry("", "Client2 text", "client-2", "Tablet", "tablet")
        history_manager.add_entry("", "Client3 text", "client-3", "Browser", "browser")
        
        entries = history_manager.get_entries()
        assert len(entries) == 3
        
        client_ids = {e.client_id for e in entries}
        assert client_ids == {"client-1", "client-2", "client-3"}
    
    def test_device_types(self, history_manager) -> None:
        """测试不同设备类型"""
        device_types = ["pc", "phone", "tablet", "browser"]
        
        for dt in device_types:
            history_manager.add_entry("", f"Text from {dt}", "c1", dt, dt)
        
        entries = history_manager.get_entries()
        entry_device_types = {e.device_type for e in entries}
        
        assert entry_device_types == set(device_types)
    
    def test_concurrent_add_entries(self, history_manager) -> None:
        """测试并发添加条目"""
        import threading
        
        errors = []
        
        def add_entry(i):
            try:
                for j in range(10):
                    history_manager.add_entry(
                        f"old_{i}_{j}",
                        f"new_{i}_{j}",
                        f"client_{i}",
                        f"Device_{i}",
                        "pc"
                    )
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=add_entry, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        # 应该有50条记录
        assert history_manager.get_total_count() == 50


class TestTextHistoryDiffSummaryExtended:
    """扩展测试差异摘要计算"""
    
    def test_diff_summary_large_addition(self) -> None:
        """测试大量添加"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("", "a" * 1000)
        assert summary == "+1000字符"
    
    def test_diff_summary_large_deletion(self) -> None:
        """测试大量删除"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("a" * 1000, "")
        assert summary == "-1000字符"
    
    def test_diff_summary_mixed(self) -> None:
        """测试混合变化"""
        from app.core.text_history import TextHistoryManager
        
        # 长度从5变到10，净增5
        summary = TextHistoryManager._calculate_diff_summary("Hello", "Hello World")
        assert summary == "+6字符"
    
    def test_diff_summary_unicode(self) -> None:
        """测试Unicode字符"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("", "你好世界")
        assert summary == "+4字符"
    
    def test_diff_summary_emoji(self) -> None:
        """测试Emoji字符"""
        from app.core.text_history import TextHistoryManager
        
        summary = TextHistoryManager._calculate_diff_summary("", "😀🎉")
        assert summary == "+2字符"


class TestTextHistoryPersistenceExtended:
    """扩展测试持久化"""
    
    def test_persistence_with_many_entries(self, tmp_path: Path) -> None:
        """测试大量条目的持久化"""
        from app.core.text_history import TextHistoryManager
        
        config_dir = tmp_path / "persistence_test"
        config_dir.mkdir()
        
        # 创建并添加大量条目
        manager1 = TextHistoryManager(config_dir=config_dir)
        for i in range(50):
            manager1.add_entry(f"old_{i}", f"new_{i}", f"client_{i}", f"Device_{i}", "pc")
        
        # 创建新实例加载
        manager2 = TextHistoryManager(config_dir=config_dir)
        
        assert manager2.get_total_count() == 50
        
        manager2.clear_all()
    
    def test_persistence_file_format(self, tmp_path: Path) -> None:
        """测试持久化文件格式"""
        import json
        from app.core.text_history import TextHistoryManager
        
        config_dir = tmp_path / "format_test"
        config_dir.mkdir()
        
        manager = TextHistoryManager(config_dir=config_dir)
        manager.add_entry("", "Test", "c1", "PC", "pc")
        
        # 读取文件
        history_file = config_dir / "text_history.json"
        with open(history_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        assert "version" in data
        assert "entries" in data
        assert isinstance(data["entries"], list)
        
        manager.clear_all()
    
    def test_persistence_with_unicode(self, tmp_path: Path) -> None:
        """测试Unicode内容的持久化"""
        from app.core.text_history import TextHistoryManager
        
        config_dir = tmp_path / "unicode_test"
        config_dir.mkdir()
        
        manager1 = TextHistoryManager(config_dir=config_dir)
        manager1.add_entry("", "中文测试🌍", "c1", "中文设备", "phone")
        
        manager2 = TextHistoryManager(config_dir=config_dir)
        entries = manager2.get_entries()
        
        assert len(entries) == 1
        assert entries[0].new_text == "中文测试🌍"
        assert entries[0].device_name == "中文设备"
        
        manager2.clear_all()


class TestTextHistoryEdgeCases:
    """测试边界条件"""
    
    @pytest.fixture
    def temp_config_dir(self, tmp_path: Path) -> Path:
        """创建临时配置目录"""
        config_dir = tmp_path / "edge_test"
        config_dir.mkdir(parents=True, exist_ok=True)
        return config_dir
    
    def test_empty_client_id(self, temp_config_dir: Path) -> None:
        """测试空客户端ID"""
        from app.core.text_history import TextHistoryManager
        
        manager = TextHistoryManager(config_dir=temp_config_dir)
        entry = manager.add_entry("", "Test", "", "PC", "pc")
        
        assert entry.client_id == ""
        
        manager.clear_all()
    
    def test_empty_device_name(self, temp_config_dir: Path) -> None:
        """测试空设备名"""
        from app.core.text_history import TextHistoryManager
        
        manager = TextHistoryManager(config_dir=temp_config_dir)
        entry = manager.add_entry("", "Test", "c1", "", "pc")
        
        assert entry.device_name == ""
        
        manager.clear_all()
    
    def test_very_long_device_name(self, temp_config_dir: Path) -> None:
        """测试超长设备名"""
        from app.core.text_history import TextHistoryManager
        
        long_name = "a" * 1000
        manager = TextHistoryManager(config_dir=temp_config_dir)
        entry = manager.add_entry("", "Test", "c1", long_name, "pc")
        
        assert entry.device_name == long_name
        
        manager.clear_all()
    
    def test_special_characters_in_text(self, temp_config_dir: Path) -> None:
        """测试文本中的特殊字符"""
        from app.core.text_history import TextHistoryManager
        
        special_text = "Line1\nLine2\tTabbed\r\nWindows\rMac"
        manager = TextHistoryManager(config_dir=temp_config_dir)
        entry = manager.add_entry("", special_text, "c1", "PC", "pc")
        
        assert entry.new_text == special_text
        
        manager.clear_all()
    
    def test_zero_max_entries(self, temp_config_dir: Path) -> None:
        """测试零最大记录数"""
        from app.core.text_history import TextHistoryManager
        
        # max_entries为0应该至少保留1条
        manager = TextHistoryManager(config_dir=temp_config_dir, max_entries=0)
        manager.add_entry("", "Test", "c1", "PC", "pc")
        
        # 行为由实现决定
        manager.clear_all()
    
    def test_negative_max_entries(self, temp_config_dir: Path) -> None:
        """测试负数最大记录数"""
        from app.core.text_history import TextHistoryManager
        
        # 负数max_entries的行为由实现决定
        manager = TextHistoryManager(config_dir=temp_config_dir, max_entries=-1)
        manager.add_entry("", "Test", "c1", "PC", "pc")
        
        manager.clear_all()
