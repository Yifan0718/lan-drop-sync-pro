# -*- coding: utf-8 -*-
"""
文件处理模块 - 负责文件的分块读写和管理
"""

from __future__ import annotations

import logging
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:
    from fastapi import UploadFile

    from app.core.config import ConfigManager

logger = logging.getLogger(__name__)

# 分块大小：1MB
CHUNK_SIZE: int = 1024 * 1024

# 危险文件扩展名黑名单（已禁用 - 用户要求取消限制以避免阻碍正常使用）
DANGEROUS_EXTENSIONS: set[str] = set()

# 允许的文件扩展名（空集合表示允许所有非危险扩展名）
ALLOWED_EXTENSIONS: set[str] = set()


class FileHandler:
    """
    文件处理管理器
    
    负责管理共享文件的保存、删除、列表等操作。
    所有文件操作都采用分块方式进行，确保大文件处理时内存占用恒定。
    """
    
    def __init__(self, save_dir: Path, config_manager: "ConfigManager | None" = None) -> None:
        """
        初始化文件处理器
        
        Args:
            save_dir: 文件保存目录
            config_manager: 配置管理器（用于持久化文件列表）
        """
        self._save_dir = Path(save_dir)
        self._ensure_dir()
        self._config_manager = config_manager
        self._files_metadata: dict[str, dict] = {}
        
        # 尝试从配置加载文件列表，如果不存在则扫描磁盘
        if not self._load_file_list():
            self._scan_existing_files()
    
    def _ensure_dir(self) -> None:
        """确保保存目录存在"""
        self._save_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"文件保存目录: {self._save_dir}")
    
    def _load_file_list(self) -> bool:
        """
        从配置加载文件列表状态
        
        Returns:
            如果配置中有明确的文件列表记录（包括空列表）返回 True，否则返回 False
        
        Note:
            返回 True 表示配置中有记录，不需要扫描磁盘；
            返回 False 表示配置中没有记录，需要扫描磁盘。
            空字典 {} 表示用户主动清空了列表，应该返回 True。
        """
        if self._config_manager is None:
            return False
        
        saved_files = self._config_manager.get("files_metadata")
        
        # 如果配置中没有 files_metadata 键，返回 False 触发扫描
        if saved_files is None:
            return False
        
        # 如果不是字典类型，返回 False 触发扫描
        if not isinstance(saved_files, dict):
            return False
        
        # 此时 saved_files 一定是一个字典（可能为空）
        # 空字典表示用户主动清空了列表，应该尊重这个状态
        
        # 验证保存的文件是否仍然存在于磁盘
        valid_files = {}
        for filename, metadata in saved_files.items():
            file_path = self._save_dir / filename
            if file_path.exists() and file_path.is_file():
                valid_files[filename] = metadata
        
        # 无论 valid_files 是否为空，都返回 True
        # 因为配置中有明确的记录（包括空列表）
        self._files_metadata = valid_files
        if valid_files:
            logger.info(f"从配置加载了 {len(valid_files)} 个文件记录")
        else:
            logger.info("从配置加载了空的文件列表（用户已清空）")
        return True
    
    def _save_file_list_state(self) -> None:
        """保存当前文件列表状态到配置"""
        if self._config_manager is None:
            return
        
        self._config_manager.set("files_metadata", self._files_metadata.copy())
        logger.debug(f"已保存 {len(self._files_metadata)} 个文件记录到配置")
    
    def _scan_existing_files(self) -> None:
        """扫描现有文件并更新元数据"""
        try:
            for file_path in self._save_dir.iterdir():
                if file_path.is_file():
                    self._add_file_metadata(file_path)
            logger.info(f"扫描到 {len(self._files_metadata)} 个现有文件")
        except Exception as e:
            logger.error(f"扫描文件失败: {e}")
    
    def _add_file_metadata(
        self,
        file_path: Path,
        uploaded_by: str | None = None,
        device_name: str | None = None,
    ) -> None:
        """
        添加文件元数据
        
        Args:
            file_path: 文件路径
            uploaded_by: 上传者设备ID
            device_name: 上传者设备名称
        """
        try:
            stat = file_path.stat()
            self._files_metadata[file_path.name] = {
                "name": file_path.name,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "path": str(file_path),
                "uploaded_by": uploaded_by,
                "device_name": device_name,
            }
        except OSError as e:
            logger.warning(f"无法获取文件元数据 {file_path}: {e}")
    
    # Windows保留名称（不能作为文件名）
    WINDOWS_RESERVED_NAMES: set[str] = {
        "CON", "PRN", "AUX", "NUL",
        "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
        "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
    }
    
    def _sanitize_filename(self, filename: str) -> str:
        """
        清洗文件名以确保跨平台兼容性（Windows/Mac/Linux）
        
        处理以下情况：
        1. Windows非法字符: < > : " / \\ | ? *
        2. 控制字符: 0x00-0x1F
        3. Windows保留名称: CON, PRN, AUX, NUL, COM1-9, LPT1-9
        4. 首尾空格和点（Windows不允许）
        
        Args:
            filename: 原始文件名
            
        Returns:
            清洗后的安全文件名
        """
        import re
        
        if not filename:
            return "unnamed_file"
        
        # 分离文件名和扩展名（保留扩展名中的点）
        name_parts = filename.rsplit(".", 1)
        name = name_parts[0]
        ext = "." + name_parts[1] if len(name_parts) > 1 else ""
        
        # 1. 替换Windows非法字符为下划线（注意：不要替换扩展名中的点）
        # 非法字符: < > : " / \ | ? *
        # 注意：扩展名中的点需要保留
        illegal_chars = r'[<>:"/\\|?*]'
        name = re.sub(illegal_chars, '_', name)
        # 扩展名只替换非点号的非法字符
        if ext:
            ext_illegal = r'[<>:"/\\|?*]'
            # 保留点号，            ext = re.sub(ext_illegal, '_', ext.replace('.', '_', 1).replace('.', '_', 1)
            ext = '.' + ext[1:]  # 恢复点号
        
        # 2. 替换控制字符（0x00-0x1F）为下划线
        name = re.sub(r'[\x00-\x1f]', '_', name)
        if ext:
            ext = re.sub(r'[\x00-\x1f]', '_', ext)
        
        # 3. 处理Windows保留名称
        name_upper = name.upper()
        if name_upper in self.WINDOWS_RESERVED_NAMES:
            name = f"_{name}_"
        
        # 4. 移除文件名首尾空格和点（扩展名保留点号前缀）
        name = name.strip(' .')
        if ext:
            # 扩展名只移除点号后面的空格，保留点号前缀
            ext = '.' + ext[1:].strip(' .') if len(ext) > 1 else ext
        
        # 5. 如果文件名为空，使用默认名称
        if not name:
            name = "unnamed"
        
        # 6. 限制文件名长度（Windows限制255字符，留一些余量）
        max_name_len = 200
        if len(name) > max_name_len:
            name = name[:max_name_len]
        
        # 重新组合
        result = name + ext if ext else name
        
        # 记录清洗操作
        if result != filename:
            logger.info(f"文件名已清洗: '{filename}' -> '{result}'")
        
        return result
    
    def _is_safe_filename(self, filename: str) -> bool:
        """
        检查文件名是否安全
        
        Args:
            filename: 文件名
            
        Returns:
            如果文件名安全返回 True
        """
        # 检查空文件名
        if not filename or not filename.strip():
            return False
        
        # 检查路径遍历攻击
        if ".." in filename or "/" in filename or "\\" in filename:
            logger.warning(f"检测到不安全的文件名: {filename}")
            return False
        
        # 检查危险扩展名
        ext = Path(filename).suffix.lower()
        if ext in DANGEROUS_EXTENSIONS:
            logger.warning(f"拒绝危险文件类型: {ext}")
            return False
        
        # 如果有白名单，检查是否在白名单中
        if ALLOWED_EXTENSIONS and ext and ext not in ALLOWED_EXTENSIONS:
            logger.warning(f"文件扩展名不在白名单中: {ext}")
            return False
        
        return True
    
    def _atomic_create_file(self, file_path: Path) -> int:
        """
        原子方式创建文件（修复TOCTOU漏洞）
        
        使用 os.O_CREAT | os.O_EXCL 标志确保原子创建，
        如果文件已存在会抛出 FileExistsError。
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件描述符
            
        Raises:
            FileExistsError: 如果文件已存在
        """
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
        return os.open(file_path, flags)

    def _get_unique_filename_atomic(self, filename: str) -> tuple[str, int]:
        """
        原子方式获取唯一文件名并创建文件（修复TOCTOU漏洞）
        
        使用 os.O_CREAT | os.O_EXCL 确保原子操作，
        避免检查与创建之间的竞态条件。
        
        Args:
            filename: 原始文件名
            
        Returns:
            (唯一文件名, 文件描述符) 元组
            
        Raises:
            OSError: 如果无法创建文件
        """
        file_path = self._save_dir / filename
        
        # 分离文件名和扩展名
        stem = file_path.stem
        suffix = file_path.suffix
        counter = 0
        
        while True:
            if counter == 0:
                new_filename = filename
            else:
                new_filename = f"{stem}_{counter}{suffix}"
            
            file_path = self._save_dir / new_filename
            
            try:
                # 原子操作：如果文件不存在则创建，否则抛出FileExistsError
                fd = self._atomic_create_file(file_path)
                return new_filename, fd
            except FileExistsError:
                counter += 1
                if counter > 10000:  # 防止无限循环
                    raise OSError(f"无法获取唯一文件名: {filename}")

    def _get_unique_filename(self, filename: str) -> str:
        """
        获取唯一的文件名（向后兼容方法）
        
        注意：此方法存在TOCTOU竞态条件，仅用于非并发场景。
        并发写入请使用 _get_unique_filename_atomic。
        
        如果文件已存在，添加数字后缀避免覆盖。
        
        Args:
            filename: 原始文件名
            
        Returns:
            唯一的文件名
        """
        file_path = self._save_dir / filename
        if not file_path.exists():
            return filename
        
        # 分离文件名和扩展名
        stem = file_path.stem
        suffix = file_path.suffix
        counter = 1
        
        while True:
            new_filename = f"{stem}_{counter}{suffix}"
            if not (self._save_dir / new_filename).exists():
                return new_filename
            counter += 1
    
    @property
    def save_dir(self) -> Path:
        """获取保存目录"""
        return self._save_dir
    
    def set_save_dir(self, new_dir: Path) -> None:
        """
        设置新的保存目录
        
        Args:
            new_dir: 新的保存目录路径
        """
        self._save_dir = Path(new_dir)
        self._ensure_dir()
        self._files_metadata.clear()
        self._scan_existing_files()
    
    def get_files_list(self) -> list[dict]:
        """
        获取文件列表
        
        Returns:
            文件元数据列表
        """
        return list(self._files_metadata.values())
    
    def save_file_chunked(
        self,
        filename: str,
        upload_file: "UploadFile",
        uploaded_by: str | None = None,
        device_name: str | None = None,
    ) -> Path:
        """
        分块保存上传的文件（使用原子操作修复TOCTOU漏洞）
        
        使用 os.O_CREAT | os.O_EXCL 确保原子创建文件，
        避免并发上传时的竞态条件。分块写入确保大文件内存占用恒定。
        
        Args:
            filename: 目标文件名
            upload_file: FastAPI UploadFile 对象
            uploaded_by: 上传者设备ID
            device_name: 上传者设备名称
            
        Returns:
            保存的文件路径
            
        Raises:
            ValueError: 如果文件名不安全
            IOError: 如果文件写入失败
        """
        # 先清洗文件名确保跨平台兼容性
        sanitized_filename = self._sanitize_filename(filename)
        
        if not self._is_safe_filename(sanitized_filename):
            raise ValueError(f"不安全的文件名: {sanitized_filename}")
        
        file_path = None
        fd = None
        
        try:
            # 原子操作：获取唯一文件名并创建文件
            safe_filename, fd = self._get_unique_filename_atomic(sanitized_filename)
            file_path = self._save_dir / safe_filename
            
            # 使用文件描述符进行分块写入
            with os.fdopen(fd, "wb") as f:
                fd = None  # 已由fdopen接管，不需要单独关闭
                shutil.copyfileobj(upload_file.file, f, length=CHUNK_SIZE)
            
            # 更新元数据（包含设备信息）
            self._add_file_metadata(file_path, uploaded_by, device_name)
            self._save_file_list_state()  # 保存文件列表状态
            logger.info(f"文件已保存: {file_path} (上传者: {device_name or 'Unknown'})")
            return file_path
            
        except Exception as e:
            # 清理失败的文件
            if fd is not None:
                try:
                    os.close(fd)
                except:
                    pass
            if file_path is not None and file_path.exists():
                file_path.unlink()
            logger.error(f"保存文件失败: {e}")
            raise IOError(f"保存文件失败: {e}") from e
        finally:
            upload_file.file.close()
    
    def save_file_from_path(self, source_path: Path) -> Path | None:
        """
        从本地路径复制文件到共享目录（使用原子操作）
        
        Args:
            source_path: 源文件路径
            
        Returns:
            目标文件路径，如果失败返回 None
        """
        if not source_path.exists() or not source_path.is_file():
            logger.warning(f"源文件不存在或不是文件: {source_path}")
            return None
        
        filename = source_path.name
        
        # 先清洗文件名确保跨平台兼容性
        sanitized_filename = self._sanitize_filename(filename)
        
        if not self._is_safe_filename(sanitized_filename):
            logger.warning(f"不安全的文件名: {sanitized_filename}")
            return None
        
        dest_path = None
        fd = None
        
        try:
            # 原子操作：获取唯一文件名并创建文件
            safe_filename, fd = self._get_unique_filename_atomic(sanitized_filename)
            dest_path = self._save_dir / safe_filename
            
            # 使用文件描述符进行分块复制
            with os.fdopen(fd, "wb") as dst:
                fd = None  # 已由fdopen接管
                with open(source_path, "rb") as src:
                    shutil.copyfileobj(src, dst, length=CHUNK_SIZE)
            
            self._add_file_metadata(dest_path)
            self._save_file_list_state()  # 保存文件列表状态
            logger.info(f"文件已复制: {dest_path}")
            return dest_path
            
        except Exception as e:
            # 清理失败的文件
            if fd is not None:
                try:
                    os.close(fd)
                except:
                    pass
            if dest_path is not None and dest_path.exists():
                dest_path.unlink()
            logger.error(f"复制文件失败: {e}")
            return None
    
    def delete_file(self, filename: str) -> bool:
        """
        删除文件
        
        Args:
            filename: 要删除的文件名
            
        Returns:
            删除成功返回 True
        """
        if filename not in self._files_metadata:
            logger.warning(f"文件不存在: {filename}")
            return False
        
        file_path = self._save_dir / filename
        
        try:
            file_path.unlink()
            del self._files_metadata[filename]
            self._save_file_list_state()  # 保存文件列表状态
            logger.info(f"文件已删除: {file_path}")
            return True
        except Exception as e:
            logger.error(f"删除文件失败: {e}")
            return False
    
    def get_file_path(self, filename: str) -> Path | None:
        """
        获取文件路径
        
        Args:
            filename: 文件名
            
        Returns:
            文件路径，如果不存在返回 None
        """
        if filename in self._files_metadata:
            return self._save_dir / filename
        return None
    
    def file_exists(self, filename: str) -> bool:
        """
        检查文件是否存在
        
        Args:
            filename: 文件名
            
        Returns:
            文件存在返回 True
        """
        return filename in self._files_metadata
    
    def get_file_size(self, filename: str) -> int:
        """
        获取文件大小
        
        Args:
            filename: 文件名
            
        Returns:
            文件大小（字节），如果不存在返回 0
        """
        if filename in self._files_metadata:
            return self._files_metadata[filename]["size"]
        return 0
    
    def read_file_chunks(self, filename: str) -> Iterator[bytes]:
        """
        分块读取文件
        
        生成器函数，用于流式传输文件内容。
        
        Args:
            filename: 文件名
            
        Yields:
            文件内容块
            
        Raises:
            FileNotFoundError: 如果文件不存在
        """
        file_path = self.get_file_path(filename)
        if file_path is None:
            raise FileNotFoundError(f"文件不存在: {filename}")
        
        with open(file_path, "rb") as f:
            while chunk := f.read(CHUNK_SIZE):
                yield chunk
    
    def clear_all(self) -> int:
        """
        清除所有文件
        
        Returns:
            删除的文件数量
        """
        count = 0
        for filename in list(self._files_metadata.keys()):
            if self.delete_file(filename):
                count += 1
        # delete_file 已经调用了 _save_file_list_state()，这里不需要再次调用
        logger.info(f"已清除 {count} 个文件")
        return count
    
    def refresh(self) -> None:
        """
        刷新文件列表（从元数据获取，不重新扫描磁盘）
        
        注意：此方法不再自动重新扫描磁盘文件。
        如需从磁盘重新加载，请使用 rescan() 方法。
        """
        # 不再自动扫描，只返回当前元数据
        pass
    
    def rescan(self) -> None:
        """重新扫描磁盘文件并更新元数据"""
        self._files_metadata.clear()
        self._scan_existing_files()
        self._save_file_list_state()  # 保存文件列表状态


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小为人类可读格式
    
    Args:
        size_bytes: 文件大小（字节）
        
    Returns:
        格式化后的字符串
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"
