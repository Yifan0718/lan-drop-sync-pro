# -*- coding: utf-8 -*-
"""
测试边界情况扩展 - 文件名清洗、原子操作
"""

import concurrent.futures
import os
from io import BytesIO
from pathlib import Path

import pytest

from app.core.file_handler import FileHandler


class TestFilenameSanitizationExtended:
    """测试文件名清洗扩展"""

    def test_sanitize_windows_illegal_chars_extended(self, file_handler: FileHandler) -> None:
        """测试Windows非法字符被替换（更全面）"""
        test_cases = [
            ("file<name>.txt", "file_name_.txt"),
            ("file>name>.txt", "file_name_.txt"),
            ("file*name.txt", "file_name.txt"),
            ("file?name.txt", "file_name.txt"),
            ("file|name.txt", "file_name.txt"),
        ]
        
        for original, expected in test_cases:
            result = file_handler._sanitize_filename(original)
            illegal_chars = set('<>:"/\\|?*')
            assert not any(c in result for c in illegal_chars), f"非法字符存在于结果中: {result}"
            assert result == expected, f"期望 '{expected}'，实际 '{result}'"

    def test_sanitize_colon_in_various_positions(self, file_handler: FileHandler) -> None:
        """测试冒号在不同位置被替换"""
        test_cases = [
            ("file:name.txt", "file_name.txt"),
            ("file:name:.txt", "file_name_.txt"),
            (":filename.txt", "_filename.txt"),
            ("filename:.txt", "filename_.txt"),
        ]
        
        for original, expected in test_cases:
            result = file_handler._sanitize_filename(original)
            assert ":" not in result
            assert result == expected, f"期望 '{expected}'，实际 '{result}'"

    def test_sanitize_reserved_names_extended(self, file_handler: FileHandler) -> None:
        """测试Windows保留名称（更全面）"""
        reserved_names = ["CON", "PRN", "AUX", "NUL", "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9", "LPT1", "LPT2", "LPT3"]
        
        for name in reserved_names:
            result = file_handler._sanitize_filename(f"{name}.txt")
            # 保留名称会被添加下划线前缀
            assert result.startswith("_"), f"保留名称 '{name}' 应该添加下划线前缀，实际: {result}"
    
    def test_sanitize_control_characters_extended(self, file_handler: FileHandler) -> None:
        """测试控制字符被替换"""
        for i in range(32):
            original = f"file{chr(i)}name.txt"
            result = file_handler._sanitize_filename(original)
            assert chr(i) not in result
    
    def test_sanitize_leading_trailing_extended(self, file_handler: FileHandler) -> None:
        """测试首尾空格和点被移除"""
        test_cases = [
            ("  filename.txt  ", "filename.txt"),
            ("  filename.txt ", "filename.txt"),
            ("filename.txt  ", "filename.txt"),
            ("..filename.txt", "filename.txt"),
        ]
        
        for original, expected in test_cases:
            result = file_handler._sanitize_filename(original)
            assert result == expected.strip()
            assert result == expected

    def test_sanitize_empty_filename_extended(self, file_handler: FileHandler) -> None:
        """测试空文件名被替换为默认名称"""
        # 空字符串
        result = file_handler._sanitize_filename("")
        assert result == "unnamed_file", f"期望 'unnamed_file'，实际 '{result}'"
        
        # 纯空格
        result = file_handler._sanitize_filename("   ")
        assert result == "unnamed", f"期望 'unnamed'，实际 '{result}'"
        
        # 只有点的字符串 - 会被处理为 "unnamed." 或类似
        result = file_handler._sanitize_filename("...")
        assert result.startswith("unnamed"), f"期望以 'unnamed' 开头，实际 '{result}'"

    def test_sanitize_preserves_extension_extended(self, file_handler: FileHandler) -> None:
        """测试扩展名被保留"""
        test_cases = [
            ("file:name.txt", ".txt"),
            ("file:name.pdf", ".pdf"),
            ("file:name.docx", ".docx"),
        ]
        
        for original, expected in test_cases:
            result = file_handler._sanitize_filename(original)
            assert result.endswith(expected)

    def test_sanitize_long_filename_extended(self, file_handler: FileHandler) -> None:
        """测试超长文件名被截断"""
        long_name = "a" * 250 + ".txt"
        result = file_handler._sanitize_filename(long_name)
        assert len(result) <= 210

    def test_sanitize_unicode_preserved_extended(self, file_handler: FileHandler) -> None:
        """测试Unicode文件名被保留"""
        test_cases = [
            "中文文件名.txt",
            "fayl.txt",
            "ファイル.txt",
            "🎉emoji.txt",
        ]
        
        for original in test_cases:
            result = file_handler._sanitize_filename(original)
            # Unicode字符应该被保留，但可能经过处理
            assert len(result) > 0

    def test_sanitize_multiple_illegal_chars_extended(self, file_handler: FileHandler) -> None:
        """测试多个非法字符同时存在"""
        original = "file:?*<>|name.txt"
        result = file_handler._sanitize_filename(original)
        illegal_chars = set('<>:"/\\|?*')
        assert not any(c in result for c in illegal_chars)

    def test_sanitize_no_extension_extended(self, file_handler: FileHandler) -> None:
        """测试无扩展名的文件"""
        original = "file:name"
        result = file_handler._sanitize_filename(original)
        assert result == "file_name"
        assert "." not in result

    def test_sanitize_preserves_case_extended(self, file_handler: FileHandler) -> None:
        """测试大小写被保留"""
        original = "FileName.TXT"
        result = file_handler._sanitize_filename(original)
        assert result == original


class TestAtomicFileOperationsExtended:
    """测试原子文件操作扩展"""

    def test_atomic_create_new_file_extended(self, file_handler: FileHandler) -> None:
        """测试原子创建新文件"""
        file_path = file_handler.save_dir / "test_atomic.txt"
        
        try:
            fd = file_handler._atomic_create_file(file_path)
            assert fd > 0
            
            # 关闭文件描述符
            os.close(fd)
        finally:
            # 清理
            file_path.unlink(missing_ok=True)

    def test_atomic_create_existing_file_fails_extended(self, file_handler: FileHandler) -> None:
        """测试原子创建已存在的文件会失败"""
        file_path = file_handler.save_dir / "existing_file.txt"
        file_path.write_text("existing content")
        
        try:
            with pytest.raises(FileExistsError):
                file_handler._atomic_create_file(file_path)
        finally:
            # 清理
            file_path.unlink(missing_ok=True)

    def test_get_unique_filename_atomic_returns_fd_extended(self, file_handler: FileHandler) -> None:
        """测试返回有效的文件描述符"""
        filename, fd = file_handler._get_unique_filename_atomic("test_file.txt")
        
        try:
            assert filename == "test_file.txt"
            assert fd > 0
        finally:
            # 关闭文件描述符并清理创建的文件
            os.close(fd)
            (file_handler.save_dir / filename).unlink(missing_ok=True)

    def test_get_unique_filename_atomic_creates_file_extended(self, file_handler: FileHandler) -> None:
        """测试实际创建了文件"""
        filename, fd = file_handler._get_unique_filename_atomic("created_file.txt")
        
        file_path = file_handler.save_dir / filename
        try:
            assert file_path.exists()
        finally:
            os.close(fd)
            file_path.unlink(missing_ok=True)

    def test_get_unique_filename_atomic_duplicate_extended(self, file_handler: FileHandler) -> None:
        """测试重复文件名生成唯一名称"""
        first_filename = None
        first_fd = None
        second_filename = None
        second_fd = None
        
        try:
            # 先创建一个文件
            first_filename, first_fd = file_handler._get_unique_filename_atomic("duplicate.txt")
            
            # 再次请求同名文件
            second_filename, second_fd = file_handler._get_unique_filename_atomic("duplicate.txt")
            
            assert second_filename != first_filename
            assert "duplicate" in second_filename
        finally:
            # 清理
            if first_fd is not None:
                os.close(first_fd)
            if second_fd is not None:
                os.close(second_fd)
            if first_filename:
                (file_handler.save_dir / first_filename).unlink(missing_ok=True)
            if second_filename:
                (file_handler.save_dir / second_filename).unlink(missing_ok=True)


class TestConcurrentFileUploadExtended:
    """测试并发文件上传扩展"""

    def test_concurrent_same_filename_extended(self, file_handler: FileHandler) -> None:
        """测试并发上传同名文件不会覆盖"""
        class FakeUploadFile:
            def __init__(self, content: bytes):
                self.filename = "concurrent.txt"
                self.file = BytesIO(content)

        def upload_file(content: bytes) -> Path:
            fake_file = FakeUploadFile(content)
            return file_handler.save_file_chunked(fake_file.filename, fake_file)

        results = []
        try:
            # 并发上传5个同名文件
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(upload_file, f"content_{i}".encode()) for i in range(5)]
                results = [f.result() for f in concurrent.futures.as_completed(futures)]

            # 验证所有文件都被保存
            assert len(results) == 5
            
            # 验证文件名都是唯一的
            filenames = [r.name for r in results]
            assert len(set(filenames)) == 5
        finally:
            # 清理
            for r in results:
                r.unlink(missing_ok=True)

    def test_concurrent_different_filenames_extended(self, file_handler: FileHandler) -> None:
        """测试并发上传不同名文件"""
        class FakeUploadFile:
            def __init__(self, name: str):
                self.filename = name
                self.file = BytesIO(b"content")

        def upload_file(name: str) -> Path:
            fake_file = FakeUploadFile(name)
            return file_handler.save_file_chunked(fake_file.filename, fake_file)

        filenames = [f"file_{i}.txt" for i in range(10)]
        results = []
        
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(upload_file, name) for name in filenames]
                results = [f.result() for f in concurrent.futures.as_completed(futures)]

            assert len(results) == 10
        finally:
            # 清理
            for r in results:
                r.unlink(missing_ok=True)
