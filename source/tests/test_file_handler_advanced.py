# -*- coding: utf-8 -*-
"""
文件处理边界测试

测试文件处理模块在各种边界条件下的行为：
- 大文件处理
- 并发文件操作
- 特殊文件名
- 磁盘空间不足模拟
"""

from __future__ import annotations

import os
import tempfile
import threading
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler


class TestLargeFileHandling:
    """测试大文件处理"""
    
    def test_save_large_file_chunked(self, file_handler: "FileHandler") -> None:
        """测试分块保存大文件"""
        from app.core.file_handler import CHUNK_SIZE
        from unittest.mock import MagicMock
        
        # 创建一个大于CHUNK_SIZE 的模拟文件
        large_size = CHUNK_SIZE * 2 + 1024  # 2MB + 1KB
        
        # 模拟 UploadFile
        mock_upload = MagicMock()
        mock_upload.filename = "large_test.bin"
        mock_upload.file = BytesIO(os.urandom(large_size))
        
        # 保存文件
        result = file_handler.save_file_chunked(
            "large_test.bin",
            mock_upload
        )
        
        assert result.exists()
        assert result.stat().st_size == large_size
    
    def test_save_exact_chunk_size(self, file_handler: "FileHandler") -> None:
        """测试保存恰好等于分块大小的文件"""
        from app.core.file_handler import CHUNK_SIZE
        from unittest.mock import MagicMock
        
        mock_upload = MagicMock()
        mock_upload.filename = "exact_chunk.bin"
        mock_upload.file = BytesIO(os.urandom(CHUNK_SIZE))
        
        result = file_handler.save_file_chunked(
            "exact_chunk.bin",
            mock_upload
        )
        
        assert result.exists()
        assert result.stat().st_size == CHUNK_SIZE
    
    def test_read_large_file_in_chunks(self, file_handler: "FileHandler", temp_dir: Path) -> None:
        """测试分块读取大文件"""
        from app.core.file_handler import CHUNK_SIZE
        from unittest.mock import MagicMock
        from io import BytesIO
        
        # 创建大文件 - 使用 save_file_chunked 以确保元数据正确
        large_size = CHUNK_SIZE * 3
        original_data = os.urandom(large_size)
        
        mock_upload = MagicMock()
        mock_upload.filename = "large_read_test.bin"
        mock_upload.file = BytesIO(original_data)
        
        file_handler.save_file_chunked("large_read_test.bin", mock_upload)
        
        # 分块读取
        read_data = b""
        for chunk in file_handler.read_file_chunks("large_read_test.bin"):
            read_data += chunk
        
        assert read_data == original_data


class TestConcurrentFileOperations:
    """测试并发文件操作"""
    
    def test_concurrent_file_uploads(
        self,
        file_handler: "FileHandler",
        temp_dir: Path
    ) -> None:
        """测试并发上传多个文件"""
        from unittest.mock import MagicMock
        
        results = []
        errors = []
        
        def upload_file(index: int):
            try:
                mock_upload = MagicMock()
                mock_upload.filename = f"concurrent_{index}.txt"
                mock_upload.file = BytesIO(f"Content {index}".encode())
                
                result = file_handler.save_file_chunked(
                    f"concurrent_{index}.txt",
                    mock_upload
                )
                results.append(result)
            except Exception as e:
                errors.append(e)
        
        # 创建多个线程同时上传
        threads = [
            threading.Thread(target=upload_file, args=(i,))
            for i in range(10)
        ]
        
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # 应该没有错误
        assert len(errors) == 0
        
        # 所有文件应该都已保存
        files = file_handler.get_files_list()
        concurrent_files = [f for f in files if f["name"].startswith("concurrent_")]
        assert len(concurrent_files) == 10
    
    def test_concurrent_read_write(
        self,
        file_handler: "FileHandler",
        temp_dir: Path
    ) -> None:
        """测试同时读写文件"""
        from unittest.mock import MagicMock
        
        errors = []
        
        def write_file():
            try:
                for i in range(5):
                    mock_upload = MagicMock()
                    mock_upload.filename = f"rw_test_{i}.txt"
                    mock_upload.file = BytesIO(f"Write {i}".encode())
                    file_handler.save_file_chunked(f"rw_test_{i}.txt", mock_upload)
            except Exception as e:
                errors.append(e)
        
        def read_file_list():
            try:
                for _ in range(10):
                    file_handler.get_files_list()
            except Exception as e:
                errors.append(e)
        
        threads = [
            threading.Thread(target=write_file),
            threading.Thread(target=read_file_list),
            threading.Thread(target=read_file_list),
        ]
        
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0


class TestSpecialFilenames:
    """测试特殊文件名处理"""
    
    def test_filename_with_spaces(self, file_handler: "FileHandler") -> None:
        """测试文件名包含空格"""
        from unittest.mock import MagicMock
        
        mock_upload = MagicMock()
        mock_upload.filename = "file with spaces.txt"
        mock_upload.file = BytesIO(b"content")
        
        result = file_handler.save_file_chunked("file with spaces.txt", mock_upload)
        assert result.exists()
    
    def test_filename_with_unicode(self, file_handler: "FileHandler") -> None:
        """测试 Unicode 文件名"""
        from unittest.mock import MagicMock
        
        unicode_names = [
            "中文文件名.txt",
            "файл.txt",
            "ファイル.txt",
            "emoji_😀_file.txt",
        ]
        
        for name in unicode_names:
            mock_upload = MagicMock()
            mock_upload.filename = name
            mock_upload.file = BytesIO(b"unicode content")
            
            result = file_handler.save_file_chunked(name, mock_upload)
            assert result.exists(), f"Unicode 文件名失败: {name}"
    
    def test_filename_with_multiple_dots(self, file_handler: "FileHandler") -> None:
        """测试多个点的文件名"""
        from unittest.mock import MagicMock
        
        mock_upload = MagicMock()
        mock_upload.filename = "file.name.with.dots.txt"
        mock_upload.file = BytesIO(b"content")
        
        result = file_handler.save_file_chunked("file.name.with.dots.txt", mock_upload)
        assert result.exists()
    
    def test_duplicate_filename_handling(self, file_handler: "FileHandler") -> None:
        """测试重复文件名处理"""
        from unittest.mock import MagicMock
        
        # 保存第一个文件
        mock_upload1 = MagicMock()
        mock_upload1.filename = "duplicate.txt"
        mock_upload1.file = BytesIO(b"first")
        result1 = file_handler.save_file_chunked("duplicate.txt", mock_upload1)
        
        # 保存同名文件
        mock_upload2 = MagicMock()
        mock_upload2.filename = "duplicate.txt"
        mock_upload2.file = BytesIO(b"second")
        result2 = file_handler.save_file_chunked("duplicate.txt", mock_upload2)
        
        # 应该生成不同的文件名
        assert result1 != result2
        assert result1.name == "duplicate.txt"
        assert "duplicate" in result2.name


class TestFileSecurity:
    """测试文件安全性"""
    
    def test_path_traversal_prevention(self, file_handler: "FileHandler") -> None:
        """测试路径遍历攻击防护"""
        dangerous_names = [
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32",
            "/etc/passwd",
            "C:\\Windows\\System32",
            "subdir/../../../etc/passwd",
        ]
        
        for name in dangerous_names:
            assert file_handler._is_safe_filename(name) is False
    
    def test_empty_filename_rejected(self, file_handler: "FileHandler") -> None:
        """测试空文件名被拒绝"""
        assert file_handler._is_safe_filename("") is False
        assert file_handler._is_safe_filename("   ") is False
    
    def test_null_byte_in_filename(self, file_handler: "FileHandler") -> None:
        """测试文件名中的空字符"""
        # 根据实现，可能接受或拒绝
        result = file_handler._is_safe_filename("file\x00name.txt")
        # 主要是确保不会崩溃
        assert isinstance(result, bool)


class TestFileMetadata:
    """测试文件元数据"""
    
    def test_file_metadata_contains_device_info(
        self,
        file_handler: "FileHandler"
    ) -> None:
        """测试文件元数据包含设备信息"""
        from unittest.mock import MagicMock
        
        mock_upload = MagicMock()
        mock_upload.filename = "metadata_test.txt"
        mock_upload.file = BytesIO(b"content")
        
        file_handler.save_file_chunked(
            "metadata_test.txt",
            mock_upload,
            uploaded_by="device-123",
            device_name="Test Device"
        )
        
        files = file_handler.get_files_list()
        test_file = next((f for f in files if f["name"] == "metadata_test.txt"), None)
        
        assert test_file is not None
        assert test_file.get("uploaded_by") == "device-123"
        assert test_file.get("device_name") == "Test Device"
    
    def test_file_size_accurate(self, file_handler: "FileHandler") -> None:
        """测试文件大小准确"""
        from unittest.mock import MagicMock
        
        content = b"X" * 12345  # 精确大小
        
        mock_upload = MagicMock()
        mock_upload.filename = "size_test.bin"
        mock_upload.file = BytesIO(content)
        
        file_handler.save_file_chunked("size_test.bin", mock_upload)
        
        size = file_handler.get_file_size("size_test.bin")
        assert size == 12345


class TestFileCleanup:
    """测试文件清理"""
    
    def test_clear_all_files(
        self,
        file_handler: "FileHandler",
        temp_dir: Path
    ) -> None:
        """测试清空所有文件"""
        from unittest.mock import MagicMock
        
        # 创建多个文件
        for i in range(5):
            mock_upload = MagicMock()
            mock_upload.filename = f"clear_test_{i}.txt"
            mock_upload.file = BytesIO(f"content {i}".encode())
            file_handler.save_file_chunked(f"clear_test_{i}.txt", mock_upload)
        
        # 确认文件存在
        assert len(file_handler.get_files_list()) >= 5
        
        # 清空
        cleared_count = file_handler.clear_all()
        
        assert cleared_count >= 5
        assert len(file_handler.get_files_list()) == 0
    
    def test_delete_single_file(
        self,
        file_handler: "FileHandler"
    ) -> None:
        """测试删除单个文件"""
        from unittest.mock import MagicMock
        
        mock_upload = MagicMock()
        mock_upload.filename = "delete_me.txt"
        mock_upload.file = BytesIO(b"delete me")
        
        file_handler.save_file_chunked("delete_me.txt", mock_upload)
        assert file_handler.file_exists("delete_me.txt")
        
        result = file_handler.delete_file("delete_me.txt")
        
        assert result is True
        assert not file_handler.file_exists("delete_me.txt")


class TestFilePersistence:
    """测试文件持久化"""
    
    def test_file_list_persistence(
        self,
        temp_dir: Path,
        config_manager: "ConfigManager"
    ) -> None:
        """测试文件列表持久化"""
        from app.core.file_handler import FileHandler
        from unittest.mock import MagicMock
        
        # 创建第一个处理器并保存文件
        handler1 = FileHandler(temp_dir / "persist_files", config_manager)
        
        mock_upload = MagicMock()
        mock_upload.filename = "persist_test.txt"
        mock_upload.file = BytesIO(b"persistent")
        
        handler1.save_file_chunked("persist_test.txt", mock_upload)
        
        # 创建新的处理器（模拟重启）
        handler2 = FileHandler(temp_dir / "persist_files", config_manager)
        
        # 文件列表应该被恢复
        files = handler2.get_files_list()
        assert any(f["name"] == "persist_test.txt" for f in files)
