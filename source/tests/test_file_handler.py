# -*- coding: utf-8 -*-
"""
文件处理模块测试
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from app.core.file_handler import (
    FileHandler,
    format_file_size,
    DANGEROUS_EXTENSIONS,
)

if TYPE_CHECKING:
    from app.core.config import ConfigManager


class TestFileHandler:
    """测试 FileHandler 类"""
    
    def test_init_creates_directory(self, temp_dir: Path) -> None:
        """测试初始化时创建目录"""
        save_dir = temp_dir / "new_dir"
        assert not save_dir.exists()
        
        handler = FileHandler(save_dir)
        assert save_dir.exists()
        assert handler.save_dir == save_dir
    
    def test_get_files_list_empty(self, file_handler: FileHandler) -> None:
        """测试空文件列表"""
        files = file_handler.get_files_list()
        assert files == []
    
    def test_get_files_list_with_files(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试有文件时的列表"""
        # 复制测试文件
        result = file_handler.save_file_from_path(test_file)
        assert result is not None
        
        files = file_handler.get_files_list()
        assert len(files) == 1
        assert files[0]["name"] == "test_file.txt"
    
    def test_save_file_from_path(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试从路径保存文件"""
        result = file_handler.save_file_from_path(test_file)
        
        assert result is not None
        assert result.exists()
        assert result.name == "test_file.txt"
        assert result.read_text() == "This is a test file content."
    
    def test_save_file_unique_name(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试重复文件名生成唯一名称"""
        result1 = file_handler.save_file_from_path(test_file)
        result2 = file_handler.save_file_from_path(test_file)
        
        assert result1 is not None
        assert result2 is not None
        assert result1 != result2
        assert result1.name == "test_file.txt"
        assert result2.name == "test_file_1.txt"
    
    def test_delete_file(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试删除文件"""
        # 先保存文件
        result = file_handler.save_file_from_path(test_file)
        assert result is not None
        assert file_handler.file_exists("test_file.txt")
        
        # 删除文件
        success = file_handler.delete_file("test_file.txt")
        assert success is True
        assert not file_handler.file_exists("test_file.txt")
    
    def test_delete_nonexistent_file(self, file_handler: FileHandler) -> None:
        """测试删除不存在的文件"""
        success = file_handler.delete_file("nonexistent.txt")
        assert success is False
    
    def test_get_file_path(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试获取文件路径"""
        file_handler.save_file_from_path(test_file)
        
        path = file_handler.get_file_path("test_file.txt")
        assert path is not None
        assert path.exists()
    
    def test_get_file_path_nonexistent(self, file_handler: FileHandler) -> None:
        """测试获取不存在文件的路径"""
        path = file_handler.get_file_path("nonexistent.txt")
        assert path is None
    
    def test_file_exists(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试文件存在检查"""
        assert file_handler.file_exists("test_file.txt") is False
        
        file_handler.save_file_from_path(test_file)
        
        assert file_handler.file_exists("test_file.txt") is True
    
    def test_get_file_size(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试获取文件大小"""
        file_handler.save_file_from_path(test_file)
        
        size = file_handler.get_file_size("test_file.txt")
        assert size > 0
    
    def test_read_file_chunks(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试分块读取文件"""
        file_handler.save_file_from_path(test_file)
        
        chunks = list(file_handler.read_file_chunks("test_file.txt"))
        assert len(chunks) >= 1
        
        content = b"".join(chunks)
        assert content.decode() == "This is a test file content."
    
    def test_clear_all(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试清空所有文件"""
        # 添加多个文件
        file_handler.save_file_from_path(test_file)
        
        # 修改文件名再添加
        test_file2 = test_file.parent / "test_file2.txt"
        test_file2.write_text("Another test file")
        file_handler.save_file_from_path(test_file2)
        
        assert len(file_handler.get_files_list()) == 2
        
        count = file_handler.clear_all()
        assert count == 2
        assert len(file_handler.get_files_list()) == 0
    
    def test_refresh(
        self, 
        file_handler: FileHandler, 
        test_file: Path
    ) -> None:
        """测试刷新文件列表"""
        # 直接在目录中创建文件
        new_file = file_handler.save_dir / "external_file.txt"
        new_file.write_text("External file")
        
        # 刷新前列表不包含
        files_before = file_handler.get_files_list()
        names_before = [f["name"] for f in files_before]
        assert "external_file.txt" not in names_before
        
        # 刷新后包含（使用 rescan 重新扫描磁盘）
        file_handler.rescan()
        files_after = file_handler.get_files_list()
        names_after = [f["name"] for f in files_after]
        assert "external_file.txt" in names_after


class TestFileHandlerSecurity:
    """测试文件处理器的安全性"""
    
    def test_reject_path_traversal(self, file_handler: FileHandler) -> None:
        """测试拒绝路径遍历攻击"""
        # 创建一个假的 UploadFile
        class FakeUploadFile:
            def __init__(self, filename: str, content: bytes):
                self.filename = filename
                self.file = BytesIO(content)
        
        # 尝试路径遍历
        dangerous_names = [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32",
            "subdir/../../../secret",
        ]
        
        for name in dangerous_names:
            fake_file = FakeUploadFile(name, b"malicious content")
            with pytest.raises(ValueError, match="不安全"):
                file_handler.save_file_chunked(name, fake_file)
    
    def test_empty_filename_sanitized(self, file_handler: FileHandler) -> None:
        """测试空文件名被清洗为默认名称"""
        class FakeUploadFile:
            def __init__(self):
                self.filename = ""
                self.file = BytesIO(b"content")
        
        fake_file = FakeUploadFile()
        # 空文件名会被清洗为 "unnamed_file"
        result = file_handler.save_file_chunked("", fake_file)
        assert result.name == "unnamed_file"


class TestFormatFileSize:
    """测试文件大小格式化"""
    
    def test_bytes(self) -> None:
        """测试字节"""
        assert format_file_size(0) == "0 B"
        assert format_file_size(512) == "512 B"
        assert format_file_size(1023) == "1023 B"
    
    def test_kilobytes(self) -> None:
        """测试千字节"""
        assert format_file_size(1024) == "1.0 KB"
        assert format_file_size(1536) == "1.5 KB"
        assert format_file_size(1024 * 1023) == "1023.0 KB"
    
    def test_megabytes(self) -> None:
        """测试兆字节"""
        assert format_file_size(1024 * 1024) == "1.0 MB"
        assert format_file_size(1024 * 1024 * 2.5) == "2.5 MB"
    
    def test_gigabytes(self) -> None:
        """测试吉字节"""
        assert format_file_size(1024 * 1024 * 1024) == "1.00 GB"
        assert format_file_size(1024 * 1024 * 1024 * 10) == "10.00 GB"


class TestSetSaveDir:
    """测试设置保存目录"""
    
    def test_set_save_dir(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试设置新的保存目录"""
        new_dir = temp_dir / "new_save_dir"
        new_dir.mkdir()
        
        # 在新目录创建一个文件
        existing_file = new_dir / "existing.txt"
        existing_file.write_text("Existing file")
        
        file_handler.set_save_dir(new_dir)
        
        # 应该扫描到现有文件
        files = file_handler.get_files_list()
        assert len(files) == 1
        assert files[0]["name"] == "existing.txt"


class TestFileHandlerEdgeCases:
    """测试文件处理器边界条件"""
    
    def test_empty_file(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试空文件"""
        empty_file = temp_dir / "empty.txt"
        empty_file.write_text("")
        
        result = file_handler.save_file_from_path(empty_file)
        assert result is not None
        assert result.exists()
        assert result.stat().st_size == 0
    
    def test_file_with_special_chars_in_name(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试文件名包含特殊字符"""
        special_names = [
            "file with spaces.txt",
            "file_with_underscores.txt",
            "file-with-dashes.txt",
            "file.multiple.dots.txt",
            "中文文件名.txt",
            "файл.txt",  # 俄文
            "ファイル.txt",  # 日文
        ]
        
        for name in special_names:
            special_file = temp_dir / name
            special_file.write_text(f"Content of {name}")
            
            result = file_handler.save_file_from_path(special_file)
            assert result is not None, f"Failed to save: {name}"
    
    def test_very_long_filename(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试超长文件名"""
        # Windows文件名限制是255字符
        long_name = "a" * 200 + ".txt"
        long_file = temp_dir / long_name
        long_file.write_text("Long filename test")
        
        result = file_handler.save_file_from_path(long_file)
        assert result is not None
    
    def test_file_with_no_extension(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试无扩展名文件"""
        no_ext_file = temp_dir / "README"
        no_ext_file.write_text("No extension")
        
        result = file_handler.save_file_from_path(no_ext_file)
        assert result is not None
        assert result.name == "README"
    
    def test_binary_file(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试二进制文件"""
        import os
        
        binary_file = temp_dir / "binary.bin"
        binary_data = os.urandom(1024)
        binary_file.write_bytes(binary_data)
        
        result = file_handler.save_file_from_path(binary_file)
        assert result is not None
        
        # 验证内容
        saved_data = result.read_bytes()
        assert saved_data == binary_data
    
    def test_unicode_content_file(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试Unicode内容文件"""
        unicode_file = temp_dir / "unicode.txt"
        unicode_content = "Hello世界🌍Привет日本語"
        unicode_file.write_text(unicode_content, encoding="utf-8")
        
        result = file_handler.save_file_from_path(unicode_file)
        assert result is not None
        assert result.read_text(encoding="utf-8") == unicode_content
    
    def test_hidden_file(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试隐藏文件（以.开头）"""
        hidden_file = temp_dir / ".hidden"
        hidden_file.write_text("Hidden file content")
        
        result = file_handler.save_file_from_path(hidden_file)
        assert result is not None
    
    def test_multiple_files_same_content(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试多个相同内容文件"""
        results = []
        for i in range(10):
            result = file_handler.save_file_from_path(test_file)
            results.append(result)
        
        # 所有文件应该有不同的名称
        names = [r.name for r in results]
        assert len(set(names)) == 10


class TestFileHandlerLargeFiles:
    """测试大文件处理"""
    
    def test_large_file_chunked_read(self, file_handler: FileHandler, large_test_file: Path) -> None:
        """测试大文件分块读取"""
        result = file_handler.save_file_from_path(large_test_file)
        assert result is not None
        
        # 读取所有块
        chunks = list(file_handler.read_file_chunks(result.name))
        
        # 验证总大小
        total_size = sum(len(chunk) for chunk in chunks)
        assert total_size == large_test_file.stat().st_size
    
    def test_large_file_size_reporting(self, file_handler: FileHandler, large_test_file: Path) -> None:
        """测试大文件大小报告"""
        result = file_handler.save_file_from_path(large_test_file)
        assert result is not None
        
        reported_size = file_handler.get_file_size(result.name)
        actual_size = large_test_file.stat().st_size
        
        assert reported_size == actual_size


class TestFileHandlerMetadata:
    """测试文件元数据"""
    
    def test_file_metadata_contains_name(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试元数据包含文件名"""
        file_handler.save_file_from_path(test_file)
        
        files = file_handler.get_files_list()
        assert len(files) == 1
        assert "name" in files[0]
        assert files[0]["name"] == "test_file.txt"
    
    def test_file_metadata_contains_size(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试元数据包含文件大小"""
        file_handler.save_file_from_path(test_file)
        
        files = file_handler.get_files_list()
        assert "size" in files[0]
        assert files[0]["size"] > 0
    
    def test_file_metadata_contains_modified_time(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试元数据包含修改时间"""
        file_handler.save_file_from_path(test_file)
        
        files = file_handler.get_files_list()
        assert "modified" in files[0]
    
    def test_file_metadata_with_device_info(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试元数据包含设备信息"""
        from io import BytesIO
        
        class FakeUploadFile:
            def __init__(self):
                self.filename = "device_test.txt"
                self.file = BytesIO(b"test content")
        
        fake_file = FakeUploadFile()
        result = file_handler.save_file_chunked(
            "device_test.txt",
            fake_file,
            uploaded_by="client_123",
            device_name="Test Device"
        )
        
        files = file_handler.get_files_list()
        device_test = next((f for f in files if f["name"] == "device_test.txt"), None)
        assert device_test is not None
        assert device_test.get("uploaded_by") == "client_123"
        assert device_test.get("device_name") == "Test Device"


class TestFileHandlerConcurrency:
    """测试文件处理器并发操作"""
    
    def test_concurrent_file_saves(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试并发文件保存"""
        import threading
        
        errors = []
        results = []
        
        def save_file(i):
            try:
                # 每个线程使用不同的文件
                thread_file = test_file.parent / f"thread_{i}.txt"
                thread_file.write_text(f"Thread {i} content")
                result = file_handler.save_file_from_path(thread_file)
                results.append(result)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=save_file, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert len(results) == 10
    
    def test_concurrent_read_write(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试并发读写"""
        import threading
        
        file_handler.save_file_from_path(test_file)
        errors = []
        
        def read_file():
            try:
                for _ in range(10):
                    chunks = list(file_handler.read_file_chunks("test_file.txt"))
                    assert len(chunks) >= 1
            except Exception as e:
                errors.append(e)
        
        def write_file():
            try:
                for i in range(10):
                    new_file = test_file.parent / f"concurrent_{i}.txt"
                    new_file.write_text(f"Content {i}")
                    file_handler.save_file_from_path(new_file)
            except Exception as e:
                errors.append(e)
        
        threads = []
        threads.extend([threading.Thread(target=read_file) for _ in range(5)])
        threads.extend([threading.Thread(target=write_file) for _ in range(5)])
        
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0


class TestFileHandlerDeleteOperations:
    """测试文件删除操作"""
    
    def test_delete_multiple_files(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试删除多个文件"""
        # 创建多个文件
        for i in range(5):
            test_file = temp_dir / f"multi_{i}.txt"
            test_file.write_text(f"Content {i}")
            file_handler.save_file_from_path(test_file)
        
        assert len(file_handler.get_files_list()) == 5
        
        # 逐个删除
        for i in range(5):
            file_handler.delete_file(f"multi_{i}.txt")
        
        assert len(file_handler.get_files_list()) == 0
    
    def test_delete_and_recreate_same_name(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试删除后重新创建同名文件"""
        file_handler.save_file_from_path(test_file)
        file_handler.delete_file("test_file.txt")
        
        # 重新创建
        result = file_handler.save_file_from_path(test_file)
        assert result is not None
        assert result.name == "test_file.txt"
    
    def test_clear_all_when_empty(self, file_handler: FileHandler) -> None:
        """测试清空空目录"""
        count = file_handler.clear_all()
        assert count == 0


class TestFileHandlerPathOperations:
    """测试文件路径操作"""
    
    def test_get_file_path_returns_absolute(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试获取的文件路径是绝对路径"""
        file_handler.save_file_from_path(test_file)
        
        path = file_handler.get_file_path("test_file.txt")
        assert path is not None
        assert path.is_absolute()
    
    def test_file_exists_case_sensitivity(self, file_handler: FileHandler, test_file: Path) -> None:
        """测试文件存在性检查的大小写敏感性"""
        file_handler.save_file_from_path(test_file)
        
        # Windows通常不区分大小写，Linux区分
        # 这里只测试精确匹配
        assert file_handler.file_exists("test_file.txt") is True
    
    def test_save_dir_property(self, file_handler: FileHandler) -> None:
        """测试 save_dir 属性"""
        assert file_handler.save_dir.exists()
        assert file_handler.save_dir.is_dir()


class TestFormatFileSizeEdgeCases:
    """测试文件大小格式化边界条件"""
    
    def test_negative_size(self) -> None:
        """测试负数大小"""
        # 负数大小的行为取决于实现
        result = format_file_size(-1)
        # 应该返回某种合理的值或抛出异常
        assert isinstance(result, str)
    
    def test_very_large_size(self) -> None:
        """测试非常大的大小"""
        # 1 TB
        result = format_file_size(1024 ** 4)
        assert "TB" in result or "GB" in result
    
    def test_fractional_bytes(self) -> None:
        """测试小数字节"""
        # 函数接受整数，所以小数会被截断或四舍五入
        result = format_file_size(1)
        assert result == "1 B"
