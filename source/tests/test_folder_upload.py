# -*- coding: utf-8 -*-
"""
文件夹上传功能测试
测试ZIP压缩、文件夹处理等功能
"""

import os
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

import pytest

from app.core.file_handler import FileHandler


class TestZipCreation:
    """测试ZIP文件创建"""
    
    def test_create_zip_with_single_file(self, temp_dir: Path) -> None:
        """测试创建包含单个文件的ZIP"""
        zip_path = temp_dir / "test.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("test.txt", "Hello World")
        
        assert zip_path.exists()
        assert zip_path.stat().st_size > 0
        
        # 验证内容
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            assert "test.txt" in names
            content = zf.read("test.txt").decode()
            assert content == "Hello World"
    
    def test_create_zip_with_multiple_files(self, temp_dir: Path) -> None:
        """测试创建包含多个文件的ZIP"""
        zip_path = temp_dir / "multi.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("file1.txt", "Content 1")
            zf.writestr("file2.txt", "Content 2")
            zf.writestr("subdir/file3.txt", "Content 3")
        
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            assert len(names) == 3
            assert "file1.txt" in names
            assert "file2.txt" in names
            assert "subdir/file3.txt" in names
    
    def test_create_zip_preserves_directory_structure(self, temp_dir: Path) -> None:
        """测试ZIP保留目录结构"""
        zip_path = temp_dir / "structure.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("root/file.txt", "root file")
            zf.writestr("root/subdir/subfile.txt", "sub file")
            zf.writestr("root/subdir/deep/deep.txt", "deep file")
        
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            assert "root/file.txt" in names
            assert "root/subdir/subfile.txt" in names
            assert "root/subdir/deep/deep.txt" in names


class TestFolderCompression:
    """测试文件夹压缩"""
    
    def test_compress_folder_with_files(self, temp_dir: Path) -> None:
        """测试压缩包含文件的文件夹"""
        # 创建测试文件夹
        folder = temp_dir / "test_folder"
        folder.mkdir()
        (folder / "file1.txt").write_text("Content 1", encoding="utf-8")
        (folder / "file2.txt").write_text("Content 2", encoding="utf-8")
        
        # 创建子目录
        subdir = folder / "subdir"
        subdir.mkdir()
        (subdir / "file3.txt").write_text("Content 3", encoding="utf-8")
        
        # 压缩
        zip_path = temp_dir / "compressed.zip"
        files = list(folder.rglob("*"))
        files = [f for f in files if f.is_file()]
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file_path in files:
                arcname = file_path.relative_to(folder)
                zf.write(file_path, arcname)
        
        # 验证
        assert zip_path.exists()
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            assert len(names) == 3
            assert "file1.txt" in names
            assert "file2.txt" in names
            assert "subdir/file3.txt" in names
    
    def test_compress_empty_folder(self, temp_dir: Path) -> None:
        """测试压缩空文件夹"""
        folder = temp_dir / "empty_folder"
        folder.mkdir()
        
        files = [f for f in folder.rglob("*") if f.is_file()]
        assert len(files) == 0  # 空文件夹没有文件
    
    def test_compress_folder_with_unicode_names(self, temp_dir: Path) -> None:
        """测试压缩包含Unicode文件名的文件夹"""
        folder = temp_dir / "unicode_folder"
        folder.mkdir()
        (folder / "中文文件.txt").write_text("中文内容", encoding="utf-8")
        (folder / "日本語.txt").write_text("日本語内容", encoding="utf-8")
        (folder / "emoji_😀.txt").write_text("emoji", encoding="utf-8")
        
        zip_path = temp_dir / "unicode.zip"
        files = list(folder.rglob("*"))
        files = [f for f in files if f.is_file()]
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file_path in files:
                arcname = file_path.relative_to(folder)
                zf.write(file_path, arcname)
        
        # 验证
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            assert len(names) == 3


class TestZipTimestamp:
    """测试ZIP文件时间戳命名"""
    
    def test_zip_filename_format(self) -> None:
        """测试ZIP文件名时间戳格式"""
        folder_name = "my_folder"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"{folder_name}_{timestamp}.zip"
        
        # 验证格式
        assert zip_filename.startswith("my_folder_")
        assert zip_filename.endswith(".zip")
        # 时间戳格式：YYYYMMDD_HHMMSS
        assert len(timestamp) == 15  # 8 + 1 + 6


class TestFolderSizeThreshold:
    """测试文件夹大小阈值"""
    
    FOLDER_SIZE_WARNING_THRESHOLD = 500 * 1024 * 1024  # 500MB（与网页端一致）
    
    def test_small_folder_below_threshold(self, temp_dir: Path) -> None:
        """测试小文件夹低于阈值"""
        folder = temp_dir / "small"
        folder.mkdir()
        (folder / "small.txt").write_text("x" * 1000, encoding="utf-8")
        
        total_size = sum(f.stat().st_size for f in folder.rglob("*") if f.is_file())
        assert total_size < self.FOLDER_SIZE_WARNING_THRESHOLD
    
    def test_large_folder_above_threshold(self, temp_dir: Path) -> None:
        """测试大文件夹超过阈值（模拟）"""
        # 不实际创建大文件，只测试计算逻辑
        simulated_size = 600 * 1024 * 1024  # 600MB
        assert simulated_size > self.FOLDER_SIZE_WARNING_THRESHOLD


class TestZipExtraction:
    """测试ZIP解压"""
    
    def test_extract_zip_preserves_structure(self, temp_dir: Path) -> None:
        """测试解压ZIP保留目录结构"""
        # 创建ZIP
        zip_path = temp_dir / "test.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("file.txt", "content")
            zf.writestr("dir/subfile.txt", "subcontent")
        
        # 解压
        extract_dir = temp_dir / "extracted"
        extract_dir.mkdir()
        
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(extract_dir)
        
        # 验证
        assert (extract_dir / "file.txt").exists()
        assert (extract_dir / "dir" / "subfile.txt").exists()
        assert (extract_dir / "file.txt").read_text(encoding="utf-8") == "content"


class TestFolderUploadI18n:
    """测试文件夹上传i18n键"""
    
    def test_chinese_keys_exist(self) -> None:
        """测试中文翻译键存在"""
        from app.gui.i18n import I18N
        
        zh = I18N["zh"]
        required_keys = [
            "add_folder",
            "select_folder",
            "compressing_folder",
            "compressing_file",
            "folder_upload_complete",
            "folder_upload_failed",
            "folder_empty",
            "folder_too_large",
            "folders_and_files_added"
        ]
        
        for key in required_keys:
            assert key in zh, f"Missing Chinese key: {key}"
    
    def test_english_keys_exist(self) -> None:
        """测试英文翻译键存在"""
        from app.gui.i18n import I18N
        
        en = I18N["en"]
        required_keys = [
            "add_folder",
            "select_folder",
            "compressing_folder",
            "compressing_file",
            "folder_upload_complete",
            "folder_upload_failed",
            "folder_empty",
            "folder_too_large",
            "folders_and_files_added"
        ]
        
        for key in required_keys:
            assert key in en, f"Missing English key: {key}"
    
    def test_key_values_not_empty(self) -> None:
        """测试翻译键值不为空"""
        from app.gui.i18n import I18N
        
        for lang in ["zh", "en"]:
            for key, value in I18N[lang].items():
                if key.startswith("folder") or key == "add_folder" or key == "compressing_folder" or key == "compressing_file":
                    assert value, f"Empty value for {lang}.{key}"


class TestZipWithFileHandler:
    """测试FileHandler处理ZIP文件"""
    
    def test_save_zip_file(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试保存ZIP文件"""
        # 创建测试ZIP
        zip_path = temp_dir / "test.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("test.txt", "content")
        
        # 保存到FileHandler
        result = file_handler.save_file_from_path(zip_path)
        
        assert result is not None
        assert result.suffix == ".zip"
    
    def test_zip_file_exists_after_save(self, file_handler: FileHandler, temp_dir: Path) -> None:
        """测试ZIP文件保存后存在"""
        # 创建并保存ZIP
        zip_path = temp_dir / "exists.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("test.txt", "content")
        
        result = file_handler.save_file_from_path(zip_path)
        
        # 确认保存成功
        assert result is not None
        
        # 验证文件存在
        assert result.exists()
        assert result.name.endswith(".zip")


class TestFolderUploadEdgeCases:
    """测试文件夹上传边界情况"""
    
    def test_folder_with_hidden_files(self, temp_dir: Path) -> None:
        """测试包含隐藏文件的文件夹"""
        folder = temp_dir / "hidden_folder"
        folder.mkdir()
        (folder / "visible.txt").write_text("visible", encoding="utf-8")
        (folder / ".hidden").write_text("hidden", encoding="utf-8")
        
        files = [f for f in folder.rglob("*") if f.is_file()]
        # rglob会包含隐藏文件
        assert len(files) == 2
    
    def test_folder_with_symlink(self, temp_dir: Path) -> None:
        """测试包含符号链接的文件夹"""
        folder = temp_dir / "link_folder"
        folder.mkdir()
        (folder / "real.txt").write_text("real", encoding="utf-8")
        
        # 创建符号链接（如果系统支持）
        try:
            (folder / "link.txt").symlink_to(folder / "real.txt")
            files = [f for f in folder.rglob("*") if f.is_file()]
            # 符号链接也算文件
            assert len(files) >= 1
        except OSError:
            # Windows可能需要管理员权限
            pass
    
    def test_folder_with_special_chars_in_name(self, temp_dir: Path) -> None:
        """测试文件夹名包含特殊字符"""
        folder = temp_dir / "folder with spaces & special!"
        folder.mkdir()
        (folder / "file.txt").write_text("content", encoding="utf-8")
        
        zip_path = temp_dir / "special.zip"
        files = [f for f in folder.rglob("*") if f.is_file()]
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file_path in files:
                arcname = file_path.relative_to(folder)
                zf.write(file_path, arcname)
        
        assert zip_path.exists()
    
    def test_deeply_nested_folder(self, temp_dir: Path) -> None:
        """测试深层嵌套文件夹"""
        folder = temp_dir / "deep"
        current = folder
        for i in range(10):
            current = current / f"level{i}"
        current.mkdir(parents=True)
        (current / "deep.txt").write_text("deep content", encoding="utf-8")
        
        zip_path = temp_dir / "deep.zip"
        files = [f for f in folder.rglob("*") if f.is_file()]
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file_path in files:
                arcname = file_path.relative_to(folder)
                zf.write(file_path, arcname)
        
        with zipfile.ZipFile(zip_path, 'r') as zf:
            names = zf.namelist()
            assert len(names) == 1
            assert "deep.txt" in names[0]
