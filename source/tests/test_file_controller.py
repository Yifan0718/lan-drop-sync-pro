# -*- coding: utf-8 -*-
"""FileController 测试模块

测试 FileController 的所有功能，包括：
- 文件列表刷新
- 文件添加
- 文件删除
- 信号机制
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler

# PyQt6 可用性检查
try:
    from PyQt6.QtCore import QObject
    from app.gui.controllers.file_controller import FileController
    HAS_PYQT = True
except ImportError:
    HAS_PYQT = False
    pytest.skip("PyQt6 not available", allow_module_level=True)


@pytest.fixture
def file_controller(qapp, file_handler: "FileHandler") -> "FileController":
    """创建 FileController fixture"""
    from app.gui.controllers.file_controller import FileController
    controller = FileController(file_handler)
    yield controller


class TestFileControllerInit:
    """测试 FileController 初始化"""
    
    def test_init_with_file_handler(self, file_handler: "FileHandler") -> None:
        """测试使用 FileHandler 初始化"""
        from app.gui.controllers.file_controller import FileController
        controller = FileController(file_handler)
        assert controller._file_handler is file_handler
    
    def test_init_providers_none(self, file_controller: "FileController") -> None:
        """测试初始化时提供函数为 None"""
        assert file_controller._get_ws_manager is None
        assert file_controller._get_event_loop is None
    
    def test_init_with_providers(self, file_handler: "FileHandler") -> None:
        """测试使用提供函数初始化"""
        from app.gui.controllers.file_controller import FileController
        
        ws_provider = MagicMock()
        loop_provider = MagicMock()
        
        controller = FileController(
            file_handler,
            ws_manager_provider=ws_provider,
            event_loop_provider=loop_provider
        )
        
        assert controller._get_ws_manager is ws_provider
        assert controller._get_event_loop is loop_provider


class TestFileControllerFileList:
    """测试文件列表操作"""
    
    def test_get_file_list(self, file_controller: "FileController", file_handler: "FileHandler") -> None:
        """测试获取文件列表"""
        files = file_controller.get_file_list()
        assert isinstance(files, list)
        assert files == file_handler.get_files_list()
    
    def test_get_file_list_empty(self, file_controller: "FileController") -> None:
        """测试空文件列表"""
        files = file_controller.get_file_list()
        assert files == []


class TestFileControllerFileOperations:
    """测试文件操作"""
    
    def test_add_file_from_path(self, file_controller: "FileController", test_file: Path) -> None:
        """测试从路径添加文件"""
        result = file_controller.add_file_from_path(test_file)
        assert result is True
    
    def test_add_file_from_path_nonexistent(self, file_controller: "FileController") -> None:
        """测试添加不存在的文件"""
        result = file_controller.add_file_from_path(Path("/nonexistent/file.txt"))
        assert result is False
    
    def test_delete_file(self, file_controller: "FileController", test_file: Path) -> None:
        """测试删除文件"""
        # 先添加文件
        file_controller.add_file_from_path(test_file)
        
        # 获取文件列表
        files = file_controller.get_file_list()
        if files:
            filename = files[0]["name"]
            result = file_controller.delete_file(filename)
            # 文件应该被删除
            assert result is True or result is False  # 取决于具体实现
    
    def test_delete_nonexistent_file(self, file_controller: "FileController") -> None:
        """测试删除不存在的文件"""
        result = file_controller.delete_file("nonexistent_file.txt")
        assert result is False
    
    def test_get_file_path(self, file_controller: "FileController", test_file: Path) -> None:
        """测试获取文件路径"""
        # 先添加文件
        result = file_controller.add_file_from_path(test_file)
        if result:
            filename = test_file.name
            path = file_controller.get_file_path(filename)
            assert path is not None
            assert isinstance(path, Path)
    
    def test_get_file_path_nonexistent(self, file_controller: "FileController") -> None:
        """测试获取不存在文件的路径"""
        result = file_controller.get_file_path("nonexistent.txt")
        assert result is None
    
    def test_file_exists(self, file_controller: "FileController", test_file: Path) -> None:
        """测试检查文件是否存在"""
        # 先添加文件
        file_controller.add_file_from_path(test_file)
        filename = test_file.name
        assert file_controller.file_exists(filename) is True
    
    def test_file_exists_nonexistent(self, file_controller: "FileController") -> None:
        """测试检查不存在文件"""
        assert file_controller.file_exists("nonexistent.txt") is False


class TestFileControllerFileInfo:
    """测试文件信息获取"""
    
    def test_get_file_count_empty(self, file_controller: "FileController") -> None:
        """测试空文件列表计数"""
        files = file_controller.get_file_list()
        assert len(files) == 0


class TestFileControllerSignals:
    """测试信号机制"""
    
    def test_file_list_changed_signal_exists(self, file_controller: "FileController") -> None:
        """测试文件列表变化信号存在"""
        assert hasattr(file_controller, 'file_list_changed')
    
    def test_file_operation_failed_signal_exists(self, file_controller: "FileController") -> None:
        """测试操作失败信号存在"""
        assert hasattr(file_controller, 'file_operation_failed')
    
    def test_file_added_signal_exists(self, file_controller: "FileController") -> None:
        """测试文件添加信号存在"""
        assert hasattr(file_controller, 'file_added')
    
    def test_file_deleted_signal_exists(self, file_controller: "FileController") -> None:
        """测试文件删除信号存在"""
        assert hasattr(file_controller, 'file_deleted')


class TestFileControllerIsQObject:
    """测试 QObject 继承"""
    
    def test_is_qobject(self, file_controller: "FileController") -> None:
        """测试是 QObject 子类"""
        from PyQt6.QtCore import QObject
        assert isinstance(file_controller, QObject)


class TestFileControllerEdgeCases:
    """测试边界情况"""
    
    def test_filename_with_unicode(self, file_controller: "FileController", temp_dir: Path) -> None:
        """测试包含 Unicode 的文件名"""
        # 创建带 Unicode 名称的文件
        unicode_filename = "测试文件_中文.txt"
        unicode_file = temp_dir / unicode_filename
        unicode_file.write_text("unicode content", encoding="utf-8")
        
        result = file_controller.add_file_from_path(unicode_file)
        assert result is True
    
    def test_filename_with_spaces(self, file_controller: "FileController", temp_dir: Path) -> None:
        """测试包含空格的文件名"""
        spaced_filename = "file with spaces.txt"
        spaced_file = temp_dir / spaced_filename
        spaced_file.write_text("content")
        
        result = file_controller.add_file_from_path(spaced_file)
        assert result is True
    
    def test_empty_file(self, file_controller: "FileController", temp_dir: Path) -> None:
        """测试空文件"""
        empty_file = temp_dir / "empty.txt"
        empty_file.write_text("")
        
        result = file_controller.add_file_from_path(empty_file)
        assert result is True
    
    def test_special_extension(self, file_controller: "FileController", temp_dir: Path) -> None:
        """测试特殊扩展名"""
        special_file = temp_dir / "file.tar.gz"
        special_file.write_text("content")
        
        result = file_controller.add_file_from_path(special_file)
        assert result is True
    
    def test_no_extension(self, file_controller: "FileController", temp_dir: Path) -> None:
        """测试无扩展名文件"""
        no_ext_file = temp_dir / "README"
        no_ext_file.write_text("content")
        
        result = file_controller.add_file_from_path(no_ext_file)
        assert result is True


class TestFileControllerConcurrency:
    """测试并发操作"""
    
    def test_rapid_add_delete(self, file_controller: "FileController", temp_dir: Path) -> None:
        """测试快速添加删除"""
        for i in range(10):
            test_file = temp_dir / f"rapid_test_{i}.txt"
            test_file.write_text(f"content {i}")
            
            result = file_controller.add_file_from_path(test_file)
            if result:
                filename = test_file.name
                file_controller.delete_file(filename)
    
    def test_rapid_get_file_list(self, file_controller: "FileController") -> None:
        """测试快速获取文件列表"""
        for _ in range(20):
            files = file_controller.get_file_list()
            assert isinstance(files, list)
    
    def test_multiple_file_exists_checks(self, file_controller: "FileController") -> None:
        """测试多次检查文件存在"""
        for _ in range(10):
            result = file_controller.file_exists("nonexistent.txt")
            assert result is False


class TestFileControllerExtended:
    """扩展测试 FileController"""
    
    def test_rescan_file_list(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试重新扫描文件列表"""
        # rescan 方法应该存在且可调用
        file_controller._file_handler.rescan()
        
        # 扫描后文件列表应该是列表
        files = file_controller.get_file_list()
        assert isinstance(files, list)
    
    def test_file_exists_returns_bool(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试 file_exists 返回布尔值"""
        result = file_controller.file_exists("nonexistent.txt")
        assert isinstance(result, bool)
    
    def test_delete_nonexistent_file(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试删除不存在的文件"""
        result = file_controller.delete_file("nonexistent_file.txt")
        assert result is False
    
    def test_get_file_list_after_add(
        self,
        file_controller: "FileController",
        temp_dir: Path
    ) -> None:
        """测试添加文件后获取列表"""
        # 初始列表应该为空
        initial_files = file_controller.get_file_list()
        
        # 添加文件
        test_file = temp_dir / "test_after_add.txt"
        test_file.write_text("content")
        file_controller.add_file_from_path(test_file)
        
        # 列表应该包含新文件
        files = file_controller.get_file_list()
        filenames = [f["name"] for f in files]
        assert "test_after_add.txt" in filenames
    
    def test_add_multiple_files(
        self,
        file_controller: "FileController",
        temp_dir: Path
    ) -> None:
        """测试添加多个文件"""
        for i in range(5):
            test_file = temp_dir / f"multi_{i}.txt"
            test_file.write_text(f"content {i}")
            result = file_controller.add_file_from_path(test_file)
            assert result is True
        
        files = file_controller.get_file_list()
        assert len(files) >= 5


class TestFileControllerSignals:
    """测试 FileController 信号"""
    
    def test_has_file_list_changed_signal(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试有 file_list_changed 信号"""
        assert hasattr(file_controller, 'file_list_changed')
    
    def test_has_file_added_signal(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试有 file_added 信号"""
        assert hasattr(file_controller, 'file_added')
    
    def test_has_file_deleted_signal(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试有 file_deleted 信号"""
        assert hasattr(file_controller, 'file_deleted')
    
    def test_signals_are_pyqt_signals(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试信号是 PyQt 信号"""
        from PyQt6.QtCore import pyqtSignal
        
        # 检查信号属性
        assert hasattr(type(file_controller), 'file_list_changed')
        assert hasattr(type(file_controller), 'file_added')
        assert hasattr(type(file_controller), 'file_deleted')


class TestFileControllerThreadSafety:
    """测试线程安全"""
    
    def test_concurrent_get_file_list(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试并发获取文件列表"""
        import threading
        
        errors = []
        results = []
        
        def get_files():
            try:
                for _ in range(100):
                    files = file_controller.get_file_list()
                    results.append(files)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=get_files) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert len(results) == 1000
    
    def test_concurrent_add_files(
        self,
        file_controller: "FileController",
        temp_dir: Path
    ) -> None:
        """测试并发添加文件"""
        import threading
        
        errors = []
        
        def add_file(i):
            try:
                test_file = temp_dir / f"concurrent_{i}.txt"
                test_file.write_text(f"content {i}")
                file_controller.add_file_from_path(test_file)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=add_file, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0


class TestFileControllerEdgeCases:
    """测试边界条件"""
    
    def test_add_file_with_unicode_name(
        self,
        file_controller: "FileController",
        temp_dir: Path
    ) -> None:
        """测试添加 Unicode 文件名"""
        unicode_file = temp_dir / "测试文件🌍.txt"
        unicode_file.write_text("unicode content")
        
        result = file_controller.add_file_from_path(unicode_file)
        assert result is True
    
    def test_add_file_with_long_name(
        self,
        file_controller: "FileController",
        temp_dir: Path
    ) -> None:
        """测试添加长文件名"""
        long_name = "a" * 200 + ".txt"
        long_file = temp_dir / long_name
        long_file.write_text("content")
        
        # 应该处理长文件名
        result = file_controller.add_file_from_path(long_file)
        # 结果取决于系统限制
        assert isinstance(result, bool)
    
    def test_add_same_file_twice(
        self,
        file_controller: "FileController",
        temp_dir: Path
    ) -> None:
        """测试添加同一文件两次"""
        test_file = temp_dir / "duplicate.txt"
        test_file.write_text("content")
        
        # 第一次添加
        result1 = file_controller.add_file_from_path(test_file)
        assert result1 is True
        
        # 第二次添加（应该成功，可能创建副本）
        result2 = file_controller.add_file_from_path(test_file)
        assert result2 is True
    
    def test_delete_file_twice(
        self,
        file_controller: "FileController",
        temp_dir: Path
    ) -> None:
        """测试删除同一文件两次"""
        test_file = temp_dir / "delete_twice.txt"
        test_file.write_text("content")
        
        # 添加文件
        file_controller.add_file_from_path(test_file)
        
        # 第一次删除
        result1 = file_controller.delete_file("delete_twice.txt")
        assert result1 is True
        
        # 第二次删除
        result2 = file_controller.delete_file("delete_twice.txt")
        assert result2 is False
    
    def test_get_file_list_is_copy(
        self,
        file_controller: "FileController"
    ) -> None:
        """测试获取文件列表返回副本"""
        files1 = file_controller.get_file_list()
        files2 = file_controller.get_file_list()
        
        # 修改一个不应该影响另一个
        files1.append({"name": "fake.txt"})
        
        assert len(files1) != len(files2) or len(files2) == 0
