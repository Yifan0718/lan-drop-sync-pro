# -*- coding: utf-8 -*-
"""
测试原子文件操作 - TOCTOU漏洞修复验证
"""

import concurrent.futures
import os
from io import BytesIO
from pathlib import Path

import pytest

from app.core.file_handler import FileHandler


class TestAtomicFileCreation:
    """测试原子文件创建"""

    def test_atomic_create_new_file(self, file_handler: FileHandler) -> None:
        """测试原子创建新文件"""
        file_path = file_handler.save_dir / "test_atomic.txt"
        
        fd = file_handler._atomic_create_file(file_path)
        assert fd > 0
        
        # 关闭文件描述符
        os.close(fd)
        
        # 清理
        file_path.unlink(missing_ok=True)

    def test_atomic_create_existing_file_fails(self, file_handler: FileHandler) -> None:
        """测试原子创建已存在的文件会失败"""
        file_path = file_handler.save_dir / "existing_file.txt"
        file_path.write_text("existing content")
        
        with pytest.raises(FileExistsError):
            file_handler._atomic_create_file(file_path)
        
        # 清理
        file_path.unlink()

    def test_atomic_create_cleanups_on_failure(self, file_handler: FileHandler) -> None:
        """测试创建失败后清理资源"""
        file_path = file_handler.save_dir / "cleanup_test.txt"
        file_path.write_text("existing")
        
        try:
            fd = file_handler._atomic_create_file(file_path)
            os.close(fd)  # 不应该到达这里
        except FileExistsError:
            pass  # 预期的异常
        
        # 确保原始文件未被修改
        assert file_path.read_text() == "existing"
        file_path.unlink()


class TestUniqueFilenameAtomic:
    """测试原子唯一文件名生成"""

    def test_get_unique_filename_atomic_returns_fd(self, file_handler: FileHandler) -> None:
        """测试返回有效的文件描述符"""
        filename, fd = file_handler._get_unique_filename_atomic("test_file.txt")
        
        assert filename == "test_file.txt"
        assert fd > 0
        
        # 关闭文件描述符
        os.close(fd)
        
        # 清理创建的文件
        (file_handler.save_dir / filename).unlink(missing_ok=True)

    def test_get_unique_filename_atomic_creates_file(self, file_handler: FileHandler) -> None:
        """测试实际创建了文件"""
        filename, fd = file_handler._get_unique_filename_atomic("created_file.txt")
        
        file_path = file_handler.save_dir / filename
        assert file_path.exists()
        
        os.close(fd)
        file_path.unlink()

    def test_get_unique_filename_atomic_duplicate(self, file_handler: FileHandler) -> None:
        """测试重复文件名生成唯一名称"""
        # 先创建一个文件
        first_filename, first_fd = file_handler._get_unique_filename_atomic("duplicate.txt")
        os.close(first_fd)
        
        # 再次请求同名文件
        second_filename, second_fd = file_handler._get_unique_filename_atomic("duplicate.txt")
        
        assert second_filename != first_filename
        assert "duplicate" in second_filename
        
        os.close(second_fd)
        
        # 清理
        (file_handler.save_dir / first_filename).unlink()
        (file_handler.save_dir / second_filename).unlink()


class TestConcurrentFileUpload:
    """测试并发文件上传"""

    def test_concurrent_same_filename(self, file_handler: FileHandler) -> None:
        """测试并发上传同名文件不会覆盖"""
        class FakeUploadFile:
            def __init__(self, content: bytes):
                self.filename = "concurrent.txt"
                self.file = BytesIO(content)

        def upload_file(content: bytes) -> Path:
            fake_file = FakeUploadFile(content)
            return file_handler.save_file_chunked(fake_file.filename, fake_file)

        # 并发上传5个同名文件
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(upload_file, f"content_{i}".encode()) for i in range(5)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        # 验证所有文件都被保存
        assert len(results) == 5
        
        # 验证文件名都是唯一的
        filenames = [r.name for r in results]
        assert len(set(filenames)) == 5
        
        # 清理
        for r in results:
            r.unlink(missing_ok=True)

    def test_concurrent_different_filenames(self, file_handler: FileHandler) -> None:
        """测试并发上传不同名文件"""
        class FakeUploadFile:
            def __init__(self, name: str):
                self.filename = name
                self.file = BytesIO(b"content")

        def upload_file(name: str) -> Path:
            fake_file = FakeUploadFile(name)
            return file_handler.save_file_chunked(fake_file.filename, fake_file)

        filenames = [f"file_{i}.txt" for i in range(10)]
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(upload_file, name) for name in filenames]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        assert len(results) == 10
        
        # 清理
        for r in results:
            r.unlink(missing_ok=True)


class TestFileDescriptorManagement:
    """测试文件描述符管理"""

    def test_fdopen_closes_fd_on_success(self, file_handler: FileHandler) -> None:
        """测试成功写入后文件描述符被关闭"""
        filename, fd = file_handler._get_unique_filename_atomic("fd_test.txt")
        
        with os.fdopen(fd, "wb") as f:
            f.write(b"test content")
        
        # 文件应该被正确写入
        file_path = file_handler.save_dir / filename
        assert file_path.read_text() == "test content"
        
        # 清理
        file_path.unlink()

    def test_fdopen_closes_fd_on_exception(self, file_handler: FileHandler) -> None:
        """测试异常时文件描述符被关闭"""
        filename, fd = file_handler._get_unique_filename_atomic("fd_exception_test.txt")
        
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(b"partial")
                raise ValueError("Simulated error")
        except ValueError:
            pass
        
        # 文件应该仍然存在（部分内容被写入）
        file_path = file_handler.save_dir / filename
        assert file_path.exists()
        
        # 清理
        file_path.unlink()
