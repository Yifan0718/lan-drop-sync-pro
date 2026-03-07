# -*- coding: utf-8 -*-
"""扩展测试文本历史管理器"""

import pytest


class TestTextHistoryManagerExtended:
    """扩展测试文本历史管理器"""

    def test_add_entry(self, text_history_manager) -> None:
        """测试添加条目"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="test text",
            client_id="client1",
            device_name="Test Device",
            device_type="pc"
        )
        assert entry is not None
        assert entry.id != ""  # 有有效 ID

    def test_get_entries_empty(self, text_history_manager) -> None:
        """测试获取空条目列表"""
        entries = text_history_manager.get_entries()
        assert entries == []

    def test_get_entries_after_add(self, text_history_manager) -> None:
        """测试添加后获取条目"""
        text_history_manager.add_entry("", "text 1", "client1", "Device 1", "pc")
        text_history_manager.add_entry("text 1", "text 2", "client1", "Device 1", "pc")
        
        entries = text_history_manager.get_entries()
        assert len(entries) == 2

    def test_get_entries_with_limit(self, text_history_manager) -> None:
        """测试带限制获取条目"""
        for i in range(10):
            text_history_manager.add_entry(f"text {i}", f"text {i+1}", f"client{i%3}", "Device", "pc")
        
        entries = text_history_manager.get_entries(limit=5)
        assert len(entries) == 5

    def test_get_entries_with_offset(self, text_history_manager) -> None:
        """测试带偏移获取条目"""
        for i in range(10):
            text_history_manager.add_entry(f"text {i}", f"text {i+1}", "client1", "Device", "pc")
        
        entries = text_history_manager.get_entries(offset=5)
        assert len(entries) == 5

    def test_clear_all(self, text_history_manager) -> None:
        """测试清空所有条目"""
        text_history_manager.add_entry("", "text 1", "client1", "Device", "pc")
        text_history_manager.add_entry("text 1", "text 2", "client1", "Device", "pc")
        
        text_history_manager.clear_all()
        
        entries = text_history_manager.get_entries()
        assert len(entries) == 0


class TestTextHistoryManagerUnicode:
    """测试文本历史管理器 Unicode 支持"""

    def test_add_unicode_text(self, text_history_manager) -> None:
        """测试添加 Unicode 文本"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="中文文本",
            client_id="client1",
            device_name="测试设备",
            device_type="pc"
        )
        assert entry is not None
        assert entry.new_text == "中文文本"

    def test_add_emoji_text(self, text_history_manager) -> None:
        """测试添加 emoji 文本"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="Hello 👋 World 🌍",
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert entry is not None
        assert "👋" in entry.new_text


class TestTextHistoryManagerSpecialContent:
    """测试文本历史管理器特殊内容"""

    def test_add_text_with_newlines(self, text_history_manager) -> None:
        """测试添加带换行符的文本"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="line1\nline2\nline3",
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert "\n" in entry.new_text

    def test_add_text_with_tabs(self, text_history_manager) -> None:
        """测试添加带制表符的文本"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="col1\tcol2\tcol3",
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert "\t" in entry.new_text

    def test_add_empty_text(self, text_history_manager) -> None:
        """测试添加空文本（清空操作）"""
        entry = text_history_manager.add_entry(
            old_text="some text",
            new_text="",
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert entry.new_text == ""
        assert entry.operation == "clear"

    def test_add_long_text(self, text_history_manager) -> None:
        """测试添加长文本"""
        long_text = "a" * 10000
        entry = text_history_manager.add_entry(
            old_text="",
            new_text=long_text,
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert len(entry.new_text) == 10000

    def test_add_json_text(self, text_history_manager) -> None:
        """测试添加 JSON 文本"""
        json_text = '{"key": "value", "number": 42}'
        entry = text_history_manager.add_entry(
            old_text="",
            new_text=json_text,
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert entry.new_text == json_text

    def test_add_html_text(self, text_history_manager) -> None:
        """测试添加 HTML 文本"""
        html_text = "<html><body><h1>Title</h1></body></html>"
        entry = text_history_manager.add_entry(
            old_text="",
            new_text=html_text,
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert entry.new_text == html_text


class TestTextHistoryManagerOperations:
    """测试文本历史管理器操作类型"""

    def test_add_create_operation(self, text_history_manager) -> None:
        """测试添加创建操作"""
        entry = text_history_manager.add_entry(
            old_text="",
            new_text="new text",
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert entry.operation == "create"

    def test_add_update_operation(self, text_history_manager) -> None:
        """测试添加更新操作"""
        entry = text_history_manager.add_entry(
            old_text="old text",
            new_text="new text",
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert entry.operation == "update"

    def test_add_clear_operation(self, text_history_manager) -> None:
        """测试添加清空操作"""
        entry = text_history_manager.add_entry(
            old_text="some text",
            new_text="",
            client_id="client1",
            device_name="Test",
            device_type="pc"
        )
        assert entry.operation == "clear"


class TestTextHistoryManagerFiltering:
    """测试文本历史管理器过滤"""

    def test_filter_by_client_id(self, text_history_manager) -> None:
        """测试按客户端 ID 过滤"""
        text_history_manager.add_entry("", "text 1", "client_a", "Device", "pc")
        text_history_manager.add_entry("", "text 2", "client_b", "Device", "pc")
        text_history_manager.add_entry("", "text 3", "client_a", "Device", "pc")
        
        entries = text_history_manager.get_entries(client_id="client_a")
        assert len(entries) == 2


class TestTextHistoryManagerThreadSafety:
    """测试文本历史管理器线程安全"""

    def test_concurrent_add(self, text_history_manager) -> None:
        """测试并发添加"""
        import threading
        
        results = []
        
        def add_entry(i):
            try:
                entry = text_history_manager.add_entry(
                    old_text=f"old {i}",
                    new_text=f"new {i}",
                    client_id=f"client{i}",
                    device_name=f"Device {i}",
                    device_type="pc"
                )
                results.append(entry.id)
            except Exception:
                pass
        
        threads = [threading.Thread(target=add_entry, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # 过滤掉空 ID（无变化的记录）
        valid_ids = [r for r in results if r]
        assert len(valid_ids) == 10

    def test_concurrent_read(self, text_history_manager) -> None:
        """测试并发读取"""
        import threading
        
        # 先添加一些条目
        for i in range(5):
            text_history_manager.add_entry(f"old {i}", f"new {i}", "client1", "Device", "pc")
        
        results = []
        
        def read_entries():
            try:
                entries = text_history_manager.get_entries()
                results.append(len(entries))
            except Exception:
                pass
        
        threads = [threading.Thread(target=read_entries) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 5
        assert all(r == 5 for r in results)
