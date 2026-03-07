#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LAN Drop & Sync Pro - 应用主入口

局域网文件/文本双向传输工具
采用"单端部署、跨端访问"的 B/S 架构
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ]
)

logger = logging.getLogger(__name__)


def setup_qt_platform() -> None:
    """
    设置 Qt 平台环境
    
    在无显示器的环境中（如 CI/CD），使用 offscreen 模式。
    """
    import os
    
    # 检查是否在无头环境
    if sys.platform.startswith("linux"):
        if not os.environ.get("DISPLAY"):
            os.environ["QT_QPA_PLATFORM"] = "offscreen"
            logger.info("检测到无头环境，使用 offscreen 平台")


def check_dependencies() -> bool:
    """
    检查必要的依赖是否已安装
    
    Returns:
        所有依赖都可用返回 True
    """
    missing = []
    
    try:
        import fastapi
    except ImportError:
        missing.append("fastapi")
    
    try:
        import uvicorn
    except ImportError:
        missing.append("uvicorn")
    
    try:
        import PyQt6
    except ImportError:
        missing.append("PyQt6")
    
    if missing:
        logger.error(f"缺少必要的依赖: {', '.join(missing)}")
        logger.error("请运行: pip install " + " ".join(missing))
        return False
    
    return True


def run_gui() -> int:
    """
    运行 GUI 应用
    
    Returns:
        退出代码
    """
    from PyQt6.QtWidgets import QApplication
    
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler
    from app.gui.container import init_container
    from app.gui.main_window import MainWindow
    
    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName("LAN Drop & Sync Pro")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("LANDropSync")
    
    # 设置应用样式
    app.setStyle("Fusion")
    
    # 初始化核心组件
    config = ConfigManager()
    file_handler = FileHandler(config.get_download_dir(), config)
    
    # 初始化依赖注入容器
    init_container(config, file_handler)
    
    # 创建并显示主窗口
    window = MainWindow(config, file_handler)
    window.show()
    
    logger.info("GUI 应用已启动")
    
    # 运行事件循环
    return app.exec()


def run_headless(host: str = "0.0.0.0", port: int = 8000) -> None:
    """
    以无头模式运行（仅启动服务，无 GUI）
    
    Args:
        host: 绑定主机
        port: 端口号
    """
    import uvicorn
    
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler
    from app.gui.container import init_container
    from app.server.app import create_app
    
    # 初始化核心组件
    config = ConfigManager()
    file_handler = FileHandler(config.get_download_dir(), config)
    
    # 初始化依赖注入容器
    init_container(config, file_handler)
    
    # 创建应用
    app = create_app(config, file_handler)
    
    logger.info(f"以无头模式启动服务: {host}:{port}")
    
    # 运行服务
    uvicorn.run(app, host=host, port=port)


def main() -> int:
    """
    主入口函数
    
    Returns:
        退出代码
    """
    import argparse
    
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description="LAN Drop & Sync Pro - 局域网文件/文本双向传输工具"
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="以无头模式运行（无 GUI，仅启动服务）"
    )
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="服务绑定主机（默认: 0.0.0.0）"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="服务端口（默认: 8000）"
    )
    parser.add_argument(
        "--version",
        action="version",
        version="LAN Drop & Sync Pro 1.0.0"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="启用调试模式"
    )
    
    args = parser.parse_args()
    
    # 设置日志级别
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("调试模式已启用")
    
    # 检查依赖
    if not check_dependencies():
        return 1
    
    # 设置 Qt 平台
    setup_qt_platform()
    
    try:
        if args.headless:
            # 无头模式
            run_headless(args.host, args.port)
        else:
            # GUI 模式
            return run_gui()
    except KeyboardInterrupt:
        logger.info("用户中断")
        return 0
    except Exception as e:
        logger.exception(f"运行时错误: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
