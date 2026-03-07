# -*- coding: utf-8 -*-
"""
测试文件名清洗功能
"""

from io import BytesIO
from pathlib import Path

import pytest

from app.core.file_handler import FileHandler


class TestFilenameSanitization:
    """测试文件名清洗功能"""

    def test_sanitize_windows_illegal_chars(self, file_handler: FileHandler) -> None:
        """测试Windows非法字符被替换"""
        test_cases = [
            ("file<name>.txt", "file_name_.txt"),
            ("file>name.txt", "file_name.txt"),
            ("file:name.txt", "file_name.txt"),
            ('file"name.txt', "file_name.txt"),
            ("file/name.txt", "file_name.txt"),
            ("file\\name.txt", "file_name.txt"),
            ("file|name.txt", "file_name.txt"),
            ("file?name.txt", "file_name.txt"),
            ("file*name.txt", "file_name.txt"),
        ]
        
        for original, expected in test_cases:
            result = file_handler._sanitize_filename(original)
            assert result == expected, f"Expected {expected}, got {result}"

    def test_sanitize_colon_in_filename(self, file_handler: FileHandler) -> None:
        """测试Mac屏幕截图风格的冒号被替换"""
        # Mac屏幕截图可能有 "Screen Shot 2024-01-01 at 10.45.00.png"
        # 但如果用户有 "Screen Shot 10:45:00.png"
        original = "Screen Shot 10:45:00.png"
        result = file_handler._sanitize_filename(original)
        assert ":" not in result
        assert result.endswith(".png")

    def test_sanitize_windows_reserved_names(self, file_handler: FileHandler) -> None:
        """测试Windows保留名称被处理"""
        reserved_names = ["CON", "PRN", "AUX", "NUL", "COM1", "LPT1"]
        
        for name in reserved_names:
            result = file_handler._sanitize_filename(f"{name}.txt")
            assert result != f"{name}.txt"
            assert name.lower() not in result.lower() or result.startswith("_")

    def test_sanitize_control_characters(self, file_handler: FileHandler) -> None:
        """测试控制字符被替换"""
        # 控制字符 0x00-0x1F
        for i in range(32):
            original = f"file{chr(i)}name.txt"
            result = file_handler._sanitize_filename(original)
            assert chr(i) not in result

    def test_sanitize_leading_trailing_spaces(self, file_handler: FileHandler) -> None:
        """测试首尾空格被移除"""
        test_cases = [
            ("  filename.txt  ", "filename.txt"),
            (" filename.txt", "filename.txt"),
            ("filename.txt ", "filename.txt"),
        ]
        
        for original, expected in test_cases:
            result = file_handler._sanitize_filename(original)
            assert result == expected

    def test_sanitize_leading_trailing_dots(self, file_handler: FileHandler) -> None:
        """测试首尾点被移除（保留扩展名前的点）"""
        # 注意：实际实现中，扩展名后的点可能被保留
        test_cases = [
            ("..filename.txt", "filename.txt"),
            (".filename.txt", "filename.txt"),
        ]
        
        for original, expected in test_cases:
            result = file_handler._sanitize_filename(original)
            assert result == expected

    def test_sanitize_empty_filename(self, file_handler: FileHandler) -> None:
        """测试空文件名被替换为默认名称"""
        # 空字符串
        result = file_handler._sanitize_filename("")
        assert result == "unnamed_file"
        
        # 纯空格 - 空格被strip后变成空字符串，但处理逻辑不同
        result = file_handler._sanitize_filename("   ")
        assert result == "unnamed"  # 空格被strip后name变成空，但ext处理不同

    def test_sanitize_preserves_extension(self, file_handler: FileHandler) -> None:
        """测试扩展名被保留"""
        test_cases = [
            ("file:name.txt", ".txt"),
            ("file<name>.pdf", ".pdf"),
            ("file?name.docx", ".docx"),
        ]
        
        for original, expected_ext in test_cases:
            result = file_handler._sanitize_filename(original)
            assert result.endswith(expected_ext)

    def test_sanitize_long_filename(self, file_handler: FileHandler) -> None:
        """测试超长文件名被截断"""
        long_name = "a" * 300 + ".txt"
        result = file_handler._sanitize_filename(long_name)
        assert len(result) <= 210  # 200 + .txt

    def test_sanitize_unicode_filename(self, file_handler: FileHandler) -> None:
        """测试Unicode文件名被保留"""
        test_cases = [
            "中文文件名.txt",
            "файл.txt",
            "ファイル.txt",
            "🎉emoji.txt",
        ]
        
        for original in test_cases:
            result = file_handler._sanitize_filename(original)
            assert result == original  # Unicode应该被保留

    def test_sanitize_multiple_illegal_chars(self, file_handler: FileHandler) -> None:
        """测试多个非法字符同时存在"""
        original = "file:?*<>|name.txt"
        result = file_handler._sanitize_filename(original)
        illegal_chars = set('<>:"/\\|?*')
        assert not any(c in result for c in illegal_chars)

    def test_sanitize_no_extension(self, file_handler: FileHandler) -> None:
        """测试无扩展名的文件"""
        original = "file:name"
        result = file_handler._sanitize_filename(original)
        assert result == "file_name"
        assert "." not in result

    def test_sanitize_multiple_dots_in_extension(self, file_handler: FileHandler) -> None:
        """测试扩展名中有多个点"""
        original = "file:name.tar.gz"
        result = file_handler._sanitize_filename(original)
        assert result.endswith(".tar.gz") or result.endswith("._tar.gz")

    def test_sanitize_preserves_case(self, file_handler: FileHandler) -> None:
        """测试大小写被保留"""
        original = "FileName.TXT"
        result = file_handler._sanitize_filename(original)
        assert result == "FileName.TXT"


class TestFilenameSanitizationIntegration:
    """测试文件名清洗与文件保存的集成"""

    def test_save_file_with_colon_in_name(
        self, file_handler: FileHandler, temp_dir: Path
    ) -> None:
        """测试保存带冒号的文件名"""
        class FakeUploadFile:
            def __init__(self):
                self.filename = "Screen Shot 10:45:00.png"
                self.file = BytesIO(b"fake image content")

        fake_file = FakeUploadFile()
        result = file_handler.save_file_chunked(fake_file.filename, fake_file)
        
        assert result is not None
        assert result.exists()
        assert ":" not in result.name
        assert result.name.endswith(".png")

    def test_save_file_with_reserved_name(
        self, file_handler: FileHandler, temp_dir: Path
    ) -> None:
        """测试保存Windows保留名称的文件"""
        class FakeUploadFile:
            def __init__(self):
                self.filename = "CON.txt"
                self.file = BytesIO(b"content")

        fake_file = FakeUploadFile()
        result = file_handler.save_file_chunked(fake_file.filename, fake_file)
        
        assert result is not None
        assert result.exists()
        assert result.name.upper() != "CON.TXT"

    def test_save_file_with_empty_name(
        self, file_handler: FileHandler, temp_dir: Path
    ) -> None:
        """测试保存空文件名的文件"""
        class FakeUploadFile:
            def __init__(self):
                self.filename = ""
                self.file = BytesIO(b"content")

        fake_file = FakeUploadFile()
        result = file_handler.save_file_chunked(fake_file.filename, fake_file)
        
        assert result is not None
        assert result.exists()
        assert result.name.startswith("unnamed")
