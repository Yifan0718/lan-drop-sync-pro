# -*- coding: utf-8 -*-
"""
pytest 配置和 fixtures

为测试提供必要的设置和共享资源。
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, Generator

import pytest

# 设置无头环境
os.environ["QT_QPA_PLATFORM"] = "offscreen"

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """
    临时目录 fixture
    
    提供一个临时目录用于测试，测试结束后自动清理。
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def config_manager(temp_dir: Path) -> "ConfigManager":
    """
    配置管理器 fixture
    
    使用临时目录存储配置，避免污染真实配置。
    """
    from app.core.config import ConfigManager
    
    config_path = temp_dir / "config.json"
    return ConfigManager(config_path)


@pytest.fixture
def file_handler(temp_dir: Path) -> "FileHandler":
    """
    文件处理器 fixture
    
    使用临时目录作为文件存储目录。
    """
    from app.core.file_handler import FileHandler
    
    save_dir = temp_dir / "files"
    return FileHandler(save_dir)


@pytest.fixture
def test_file(temp_dir: Path) -> Path:
    """
    测试文件 fixture
    
    创建一个临时测试文件。
    """
    test_file_path = temp_dir / "test_file.txt"
    test_file_path.write_text("This is a test file content.", encoding="utf-8")
    return test_file_path


@pytest.fixture
def large_test_file(temp_dir: Path) -> Path:
    """
    大测试文件 fixture
    
    创建一个较大的临时测试文件（约 10MB）。
    """
    large_file_path = temp_dir / "large_test_file.bin"
    
    # 写入 10MB 数据
    chunk_size = 1024 * 1024  # 1MB
    chunks = 10
    
    with open(large_file_path, "wb") as f:
        for i in range(chunks):
            f.write(os.urandom(chunk_size))
    
    return large_file_path


@pytest.fixture
def qapp():
    """
    QApplication fixture
    
    为 GUI 测试提供 QApplication 实例。
    """
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    
    yield app
    
    # 不退出应用，因为可能被其他测试使用


@pytest.fixture
def text_history_manager(temp_dir: Path):
    """
    文本历史管理器 fixture
    """
    from app.core.text_history import TextHistoryManager, reset_text_history_manager
    
    # 重置全局单例
    reset_text_history_manager()
    
    manager = TextHistoryManager(config_dir=temp_dir)
    return manager


@pytest.fixture
def test_client(config_manager: "ConfigManager", file_handler: "FileHandler", text_history_manager):
    """
    FastAPI 测试客户端 fixture
    """
    from fastapi.testclient import TestClient
    
    from app.core.text_history import reset_text_history_manager
    from app.gui.container import init_container, reset_container
    from app.server.app import create_app
    
    # 重置并设置全局单例
    reset_text_history_manager()
    # 强制设置全局单例为我们的fixture
    import app.core.text_history as th_module
    th_module._history_manager = text_history_manager
    
    # 初始化容器
    reset_container()
    init_container(config_manager, file_handler, text_history_manager=text_history_manager)
    
    app = create_app(config_manager, file_handler, text_history_manager=text_history_manager)
    
    with TestClient(app) as client:
        yield client
    
    # 清理
    reset_container()
    reset_text_history_manager()


@pytest.fixture
def async_test_client(config_manager: "ConfigManager", file_handler: "FileHandler", text_history_manager):
    """
    异步 FastAPI 测试客户端 fixture
    """
    from httpx import AsyncClient
    
    from app.gui.container import init_container, reset_container
    from app.server.app import create_app
    
    # 初始化容器
    reset_container()
    init_container(config_manager, file_handler, text_history_manager=text_history_manager)
    
    app = create_app(config_manager, file_handler, text_history_manager=text_history_manager)
    
    async def make_client():
        async with AsyncClient(app=app, base_url="http://test") as client:
            return client
    
    return make_client
