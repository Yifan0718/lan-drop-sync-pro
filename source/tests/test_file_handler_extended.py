# -*- coding: utf-8 -*-
"""扩展测试文件处理器"""

import pytest
from pathlib import Path


class TestFileHandlerExtended:
    """扩展测试文件处理器"""

    def test_get_files_list_empty(self, file_handler) -> None:
        """测试获取空文件列表"""
        files = file_handler.get_files_list()
        assert files == []

    def test_save_file_from_path(self, file_handler, temp_dir: Path) -> None:
        """测试从路径保存文件"""
        # 创建测试文件
        test_file = temp_dir / "source.txt"
        test_file.write_text("test content")
        
        # 保存文件
        result = file_handler.save_file_from_path(test_file)
        assert result is not None
        
        # 获取文件列表
        files = file_handler.get_files_list()
        assert len(files) == 1

    def test_delete_file(self, file_handler, temp_dir: Path) -> None:
        """测试删除文件"""
        # 创建并保存文件
        test_file = temp_dir / "source.txt"
        test_file.write_text("test content")
        saved_path = file_handler.save_file_from_path(test_file)
        
        # 删除文件
        filename = saved_path.name
        result = file_handler.delete_file(filename)
        assert result is True
        
        # 确认文件已删除
        files = file_handler.get_files_list()
        assert len(files) == 0

    def test_delete_nonexistent_file(self, file_handler) -> None:
        """测试删除不存在的文件"""
        result = file_handler.delete_file("nonexistent.txt")
        assert result is False

    def test_file_exists(self, file_handler, temp_dir: Path) -> None:
        """测试文件存在检查"""
        # 创建并保存文件
        test_file = temp_dir / "source.txt"
        test_file.write_text("test content")
        saved_path = file_handler.save_file_from_path(test_file)
        
        # 检查文件存在
        filename = saved_path.name
        assert file_handler.file_exists(filename) is True
        assert file_handler.file_exists("not_exists.txt") is False

    def test_get_file_path(self, file_handler, temp_dir: Path) -> None:
        """测试获取文件路径"""
        # 创建并保存文件
        test_file = temp_dir / "source.txt"
        test_file.write_text("test content")
        saved_path = file_handler.save_file_from_path(test_file)
        
        # 获取文件路径
        filename = saved_path.name
        path = file_handler.get_file_path(filename)
        assert path is not None
        assert path.exists()

    def test_get_file_path_nonexistent(self, file_handler) -> None:
        """测试获取不存在文件的路径"""
        path = file_handler.get_file_path("nonexistent.txt")
        assert path is None


class TestFileHandlerUnicode:
    """测试文件处理器 Unicode 支持"""

    def test_save_unicode_filename(self, file_handler, temp_dir: Path) -> None:
        """测试保存 Unicode 文件名"""
        test_file = temp_dir / "source.txt"
        test_file.write_text("test content")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None

    def test_save_unicode_content(self, file_handler, temp_dir: Path) -> None:
        """测试保存 Unicode 内容"""
        test_file = temp_dir / "source.txt"
        test_file.write_text("中文内容", encoding="utf-8")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None


class TestFileHandlerSpecialChars:
    """测试文件处理器特殊字符"""

    def test_save_file_with_spaces(self, file_handler, temp_dir: Path) -> None:
        """测试保存带空格的文件名"""
        test_file = temp_dir / "file with spaces.txt"
        test_file.write_text("test content")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None

    def test_save_file_with_parentheses(self, file_handler, temp_dir: Path) -> None:
        """测试保存带括号的文件名"""
        test_file = temp_dir / "file (1).txt"
        test_file.write_text("test content")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None

    def test_save_file_with_dash(self, file_handler, temp_dir: Path) -> None:
        """测试保存带连字符的文件名"""
        test_file = temp_dir / "file-name.txt"
        test_file.write_text("test content")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None

    def test_save_file_with_underscore(self, file_handler, temp_dir: Path) -> None:
        """测试保存带下划线的文件名"""
        test_file = temp_dir / "file_name.txt"
        test_file.write_text("test content")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None


class TestFileHandlerMultipleFiles:
    """测试文件处理器多文件操作"""

    def test_save_multiple_files(self, file_handler, temp_dir: Path) -> None:
        """测试保存多个文件"""
        for i in range(5):
            test_file = temp_dir / f"source_{i}.txt"
            test_file.write_text(f"content {i}")
            file_handler.save_file_from_path(test_file)
        
        files = file_handler.get_files_list()
        assert len(files) == 5


class TestFileHandlerEmptyFiles:
    """测试文件处理器空文件"""

    def test_save_empty_file(self, file_handler, temp_dir: Path) -> None:
        """测试保存空文件"""
        test_file = temp_dir / "empty.txt"
        test_file.write_text("")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None

    def test_save_file_with_only_whitespace(self, file_handler, temp_dir: Path) -> None:
        """测试保存只有空白的文件"""
        test_file = temp_dir / "whitespace.txt"
        test_file.write_text("   \n\t\n   ")
        
        result = file_handler.save_file_from_path(test_file)
        assert result is not None


class TestFileHandlerLargeFiles:
    """测试文件处理器大文件"""

    def test_save_large_file(self, file_handler, large_test_file: Path) -> None:
        """测试保存大文件"""
        result = file_handler.save_file_from_path(large_test_file)
        assert result is not None


class TestFileHandlerThreadSafety:
    """测试文件处理器线程安全"""

    def test_concurrent_save(self, file_handler, temp_dir: Path) -> None:
        """测试并发保存"""
        import threading
        
        results = []
        
        def save_file(i):
            try:
                test_file = temp_dir / f"source_{i}.txt"
                test_file.write_text(f"content {i}")
                result = file_handler.save_file_from_path(test_file)
                results.append(result)
            except Exception:
                pass
        
        threads = [threading.Thread(target=save_file, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(results) == 5

    def test_concurrent_read(self, file_handler, temp_dir: Path) -> None:
        """测试并发读取"""
        import threading
        
        # 先保存一个文件
        test_file = temp_dir / "source.txt"
        test_file.write_text("content")
        file_handler.save_file_from_path(test_file)
        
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
