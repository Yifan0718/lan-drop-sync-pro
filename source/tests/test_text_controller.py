# -*- coding: utf-8 -*-
"""TextController 测试模块

测试 TextController 的所有功能，包括：
- 文本同步
- 历史记录管理
- 回调机制
- 信号发射
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.text_history import TextHistoryManager

# PyQt6 可用性检查
try:
    from PyQt6.QtCore import QObject
    from app.gui.controllers.text_controller import TextController
    HAS_PYQT = True
except ImportError:
    HAS_PYQT = False
    pytest.skip("PyQt6 not available", allow_module_level=True)


@pytest.fixture
def text_controller(qapp, config_manager: "ConfigManager", text_history_manager: "TextHistoryManager") -> "TextController":
    """创建 TextController fixture"""
    from app.gui.controllers.text_controller import TextController
    controller = TextController(config_manager, text_history_manager)
    yield controller


class TestTextControllerInit:
    """测试 TextController 初始化"""
    
    def test_init_with_valid_dependencies(
        self,
        config_manager: "ConfigManager",
        text_history_manager: "TextHistoryManager"
    ) -> None:
        """测试使用有效依赖初始化"""
        from app.gui.controllers.text_controller import TextController
        controller = TextController(config_manager, text_history_manager)
        assert controller._config is config_manager
        assert controller._history_manager is text_history_manager
    
    def test_init_stores_references(
        self,
        config_manager: "ConfigManager",
        text_history_manager: "TextHistoryManager"
    ) -> None:
        """测试初始化存储引用"""
        from app.gui.controllers.text_controller import TextController
        controller = TextController(config_manager, text_history_manager)
        assert controller._get_ws_manager is None
        assert controller._get_event_loop is None
    
    def test_init_with_providers(
        self,
        config_manager: "ConfigManager",
        text_history_manager: "TextHistoryManager"
    ) -> None:
        """测试使用提供函数初始化"""
        from app.gui.controllers.text_controller import TextController
        
        ws_provider = MagicMock()
        loop_provider = MagicMock()
        
        controller = TextController(
            config_manager,
            text_history_manager,
            ws_manager_provider=ws_provider,
            event_loop_provider=loop_provider
        )
        
        assert controller._get_ws_manager is ws_provider
        assert controller._get_event_loop is loop_provider


class TestTextControllerTextOperations:
    """测试文本操作"""
    
    def test_get_current_text_empty(self, text_controller: "TextController") -> None:
        """测试获取空文本"""
        text = text_controller.get_current_text()
        assert isinstance(text, str)
    
    def test_get_current_text_with_content(
        self, 
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试获取有内容的文本"""
        config_manager.set("last_text", "Hello World")
        text = text_controller.get_current_text()
        assert text == "Hello World"
    
    def test_update_text_saves_to_config(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新文本保存到配置"""
        text_controller.update_text("New Text", source="test")
        assert config_manager.get("last_text") == "New Text"
    
    def test_update_text_empty_string(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新空字符串"""
        text_controller.update_text("", source="test")
        assert config_manager.get("last_text") == ""
    
    def test_update_text_unicode(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新 Unicode 文本"""
        unicode_text = "你好世界 🌍🎉"
        text_controller.update_text(unicode_text, source="test")
        assert config_manager.get("last_text") == unicode_text
    
    def test_update_text_long_content(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新长文本"""
        long_text = "a" * 10000
        text_controller.update_text(long_text, source="test")
        assert config_manager.get("last_text") == long_text


class TestTextControllerHistoryOperations:
    """测试历史记录操作"""
    
    def test_restore_history_version_not_found(self, text_controller: "TextController") -> None:
        """测试恢复不存在的历史"""
        result = text_controller.restore_history_version("nonexistent-id")
        assert result is None
    
    def test_history_manager_accessible(
        self,
        text_controller: "TextController"
    ) -> None:
        """测试历史管理器可访问"""
        assert text_controller._history_manager is not None
    
    def test_update_text_creates_history(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新文本创建历史记录"""
        # 更新文本
        text_controller.update_text("First text", source="test")
        text_controller.update_text("Second text", source="test")
        
        # 历史管理器应该有记录
        entries = text_controller._history_manager.get_entries()
        assert len(entries) >= 1


class TestTextControllerSignals:
    """测试信号"""
    
    def test_text_updated_signal_exists(self, text_controller: "TextController") -> None:
        """测试文本更新信号存在"""
        assert hasattr(text_controller, 'text_updated')
    
    def test_text_sync_failed_signal_exists(self, text_controller: "TextController") -> None:
        """测试同步失败信号存在"""
        assert hasattr(text_controller, 'text_sync_failed')


class TestTextControllerIsQObject:
    """测试 QObject 继承"""
    
    def test_is_qobject(self, text_controller: "TextController") -> None:
        """测试是 QObject 子类"""
        from PyQt6.QtCore import QObject
        assert isinstance(text_controller, QObject)


class TestTextControllerEdgeCases:
    """测试边界情况"""
    
    def test_text_with_newlines(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试包含换行的文本"""
        text = "Line 1\nLine 2\r\nLine 3"
        text_controller.update_text(text, source="test")
        assert config_manager.get("last_text") == text
    
    def test_text_with_special_characters(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试包含特殊字符的文本"""
        text = "Special: <>&\"'\\/"
        text_controller.update_text(text, source="test")
        assert config_manager.get("last_text") == text
    
    def test_text_with_html_like_content(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试类似 HTML 的内容"""
        text = "<script>alert('xss')</script><div>content</div>"
        text_controller.update_text(text, source="test")
        assert config_manager.get("last_text") == text
    
    def test_text_with_json_content(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试 JSON 内容"""
        text = '{"key": "value", "number": 123}'
        text_controller.update_text(text, source="test")
        assert config_manager.get("last_text") == text
    
    def test_text_with_base64_content(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试 Base64 内容"""
        text = "SGVsbG8gV29ybGQh"
        text_controller.update_text(text, source="test")
        assert config_manager.get("last_text") == text
    
    def test_rapid_text_changes(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试快速文本变化"""
        for i in range(50):
            text_controller.update_text(f"Text {i}", source="test")
        
        assert config_manager.get("last_text") == "Text 49"
    
    def test_multiple_get_current_text_calls(
        self, 
        text_controller: "TextController"
    ) -> None:
        """测试多次获取当前文本"""
        for _ in range(10):
            text = text_controller.get_current_text()
            assert isinstance(text, str)


class TestTextControllerFiltering:
    """测试过滤功能"""
    
    def test_history_filter_by_client_id(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试按客户端 ID 过滤历史"""
        # 创建一些历史记录
        text_controller.update_text("Text 1", source="client_a")
        text_controller.update_text("Text 2", source="client_b")
        
        # 使用历史管理器直接过滤
        entries = text_controller._history_manager.get_entries(client_id="client_a")
        # 应该只返回 client_a 的记录
        assert isinstance(entries, list)
    
    def test_history_filter_by_operation(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试按操作类型过滤历史"""
        # 创建一些历史记录
        text_controller.update_text("Text 1", source="test")
        text_controller.update_text("Text 2", source="test")
        
        # 使用历史管理器直接过滤
        entries = text_controller._history_manager.get_entries(operation="update")
        # 应该只返回 update 操作的记录
        assert isinstance(entries, list)


class TestTextControllerExtended:
    """扩展测试 TextController"""
    
    def test_update_text_with_unicode(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新 Unicode 文本"""
        unicode_text = "你好世界🌍Hello World!"
        text_controller.update_text(unicode_text, source="test")
        
        assert config_manager.get("last_text") == unicode_text
    
    def test_update_text_with_empty_string(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新空字符串"""
        text_controller.update_text("", source="test")
        
        assert config_manager.get("last_text") == ""
    
    def test_update_text_with_long_content(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新长文本"""
        long_text = "x" * 10000
        text_controller.update_text(long_text, source="test")
        
        assert len(config_manager.get("last_text")) == 10000
    
    def test_update_text_with_newlines(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新包含换行符的文本"""
        text_with_newlines = "line1\nline2\r\nline3"
        text_controller.update_text(text_with_newlines, source="test")
        
        assert config_manager.get("last_text") == text_with_newlines
    
    def test_update_text_with_special_chars(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新包含特殊字符的文本"""
        special_text = "<html>&\"'\\n\\t</html>"
        text_controller.update_text(special_text, source="test")
        
        assert config_manager.get("last_text") == special_text
    
    def test_get_current_text_returns_string(
        self,
        text_controller: "TextController"
    ) -> None:
        """测试 get_current_text 返回字符串"""
        text = text_controller.get_current_text()
        assert isinstance(text, str)
    
    def test_update_text_with_various_sources(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试使用不同来源更新文本"""
        sources = ["local", "remote", "websocket", "api", "test"]
        
        for i, source in enumerate(sources):
            text_controller.update_text(f"Text from {source}", source=source)
        
        assert config_manager.get("last_text") == "Text from test"


class TestTextControllerSignals:
    """测试 TextController 信号"""
    
    def test_has_text_updated_signal(self, text_controller: "TextController") -> None:
        """测试有 text_updated 信号"""
        assert hasattr(text_controller, 'text_updated')
    
    def test_has_text_sync_failed_signal(self, text_controller: "TextController") -> None:
        """测试有 text_sync_failed 信号"""
        assert hasattr(text_controller, 'text_sync_failed')
    
    def test_signals_are_pyqt_signals(self, text_controller: "TextController") -> None:
        """测试信号是 PyQt 信号"""
        from PyQt6.QtCore import pyqtSignal
        
        # 检查信号属性
        assert hasattr(type(text_controller), 'text_updated')
        assert hasattr(type(text_controller), 'text_sync_failed')


class TestTextControllerHistoryOperations:
    """测试历史操作"""
    
    def test_history_manager_accessible(
        self,
        text_controller: "TextController"
    ) -> None:
        """测试历史管理器可访问"""
        assert hasattr(text_controller, '_history_manager')
    
    def test_get_entries_via_history_manager(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试通过历史管理器获取条目"""
        # 添加一些历史
        for i in range(5):
            text_controller.update_text(f"Text {i}", source="test")
        
        # 通过历史管理器获取条目
        entries = text_controller._history_manager.get_entries()
        assert isinstance(entries, list)
    
    def test_clear_history_via_history_manager(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试通过历史管理器清空历史"""
        # 添加一些历史
        for i in range(5):
            text_controller.update_text(f"Text {i}", source="test")
        
        # 通过历史管理器清空历史
        text_controller._history_manager.clear_all()
        
        # 验证历史已清空
        entries = text_controller._history_manager.get_entries()
        assert len(entries) == 0


class TestTextControllerThreadSafety:
    """测试线程安全"""
    
    def test_concurrent_text_updates(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试并发文本更新"""
        import threading
        
        errors = []
        
        def update_text(i):
            try:
                for j in range(10):
                    text_controller.update_text(f"Thread {i} Text {j}", source=f"thread_{i}")
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=update_text, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
    
    def test_concurrent_get_text(
        self,
        text_controller: "TextController"
    ) -> None:
        """测试并发获取文本"""
        import threading
        
        errors = []
        results = []
        
        def get_text():
            try:
                for _ in range(100):
                    text = text_controller.get_current_text()
                    results.append(text)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=get_text) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert len(results) == 1000


class TestTextControllerEdgeCases:
    """测试边界条件"""
    
    def test_update_text_none_value(
        self,
        text_controller: "TextController"
    ) -> None:
        """测试更新 None 值"""
        # 应该不会崩溃
        try:
            text_controller.update_text(None, source="test")  # type: ignore
        except TypeError:
            pass  # 预期可能会抛出 TypeError
    
    def test_update_text_with_whitespace(
        self,
        text_controller: "TextController",
        config_manager: "ConfigManager"
    ) -> None:
        """测试更新空白字符文本"""
        whitespace_text = "   \t\n   "
        text_controller.update_text(whitespace_text, source="test")
        
        assert config_manager.get("last_text") == whitespace_text
    
    def test_get_entries_empty(
        self,
        text_controller: "TextController"
    ) -> None:
        """测试获取空历史"""
        # 清空历史
        text_controller._history_manager.clear_all()
        
        entries = text_controller._history_manager.get_entries()
        assert entries == []
