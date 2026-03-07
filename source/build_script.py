#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LAN Drop & Sync Pro - PyInstaller 打包脚本

使用方法:
    python build_script.py          # 构建可执行文件
    python build_script.py --clean  # 清理后构建
    python build_script.py --debug  # 调试模式构建
"""

from __future__ import annotations

import argparse
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# 项目配置
PROJECT_NAME = "LAN Drop Sync Pro"
PROJECT_VERSION = "1.0.0"
MAIN_SCRIPT = "main.py"
APP_NAME = "LANDropSyncPro"

# 需要包含的数据文件
DATA_FILES = [
    ("app/static", "app/static"),
]

# 隐式导入（PyInstaller 可能检测不到的模块）
HIDDEN_IMPORTS = [
    "uvicorn.logging",
    "uvicorn.loops",
    "uvicorn.loops.auto",
    "uvicorn.protocols",
    "uvicorn.protocols.http",
    "uvicorn.protocols.http.auto",
    "uvicorn.protocols.websockets",
    "uvicorn.protocols.websockets.auto",
    "uvicorn.lifespan",
    "uvicorn.lifespan.on",
    "starlette",
    "starlette.responses",
    "starlette.routing",
    "starlette.middleware",
    "starlette.middleware.cors",
    "starlette.websockets",
    "starlette.staticfiles",
    "fastapi",
    "fastapi.routing",
    "fastapi.middleware",
    "fastapi.middleware.cors",
    "fastapi.staticfiles",
    "qrcode",
    "qrcode.util",
    "qrcode.image",
    "qrcode.image.pil",
    "PIL",
    "PIL.Image",
    "PyQt6",
    "PyQt6.QtCore",
    "PyQt6.QtGui",
    "PyQt6.QtWidgets",
    "aiofiles",
    "aiofiles.os",
    "multipart",
    "multipart.multipart",
]


def clean_build() -> None:
    """清理构建目录"""
    dirs_to_clean = ["build", "dist", "__pycache__"]
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            logger.info(f"清理目录: {dir_name}")
            shutil.rmtree(dir_name)
    
    # 清理 .spec 文件
    for spec_file in Path(".").glob("*.spec"):
        logger.info(f"清理文件: {spec_file}")
        spec_file.unlink()


def build_executable(debug: bool = False) -> None:
    """
    构建可执行文件
    
    Args:
        debug: 是否启用调试模式
    """
    logger.info(f"开始构建 {PROJECT_NAME} v{PROJECT_VERSION}")
    
    # 构建 PyInstaller 命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", APP_NAME,
        "--onefile",  # 单文件模式
        "--windowed",  # 窗口模式（无控制台）
        "--noconfirm",  # 不确认覆盖
    ]
    
    # 添加数据文件
    for src, dst in DATA_FILES:
        if os.path.exists(src):
            cmd.extend(["--add-data", f"{src}{os.pathsep}{dst}"])
    
    # 添加隐式导入
    for module in HIDDEN_IMPORTS:
        cmd.extend(["--hidden-import", module])
    
    # 调试模式
    if debug:
        cmd.append("--debug=all")
        cmd.remove("--windowed")  # 调试时显示控制台
    
    # 添加主脚本
    cmd.append(MAIN_SCRIPT)
    
    logger.info(f"执行命令: {' '.join(cmd)}")
    
    # 执行构建
    result = subprocess.run(cmd, capture_output=False)
    
    if result.returncode == 0:
        logger.info("构建成功!")
        output_path = Path("dist") / (APP_NAME + (".exe" if sys.platform == "win32" else ""))
        if output_path.exists():
            logger.info(f"输出文件: {output_path.absolute()}")
            logger.info(f"文件大小: {output_path.stat().st_size / (1024*1024):.2f} MB")
    else:
        logger.error("构建失败!")
        sys.exit(1)


def build_installer() -> None:
    """
    构建安装程序（仅 Windows）
    
    需要安装 NSIS 或 Inno Setup
    """
    if sys.platform != "win32":
        logger.warning("安装程序构建仅支持 Windows")
        return
    
    logger.info("安装程序构建需要 NSIS 或 Inno Setup")
    logger.info("请手动创建安装程序脚本")


def run_tests() -> bool:
    """
    运行测试
    
    Returns:
        测试是否通过
    """
    logger.info("运行测试...")
    
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v"],
        capture_output=False
    )
    
    return result.returncode == 0


def main() -> int:
    """主入口"""
    parser = argparse.ArgumentParser(
        description=f"{PROJECT_NAME} 构建脚本"
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="构建前清理"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="调试模式构建"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="构建前运行测试"
    )
    parser.add_argument(
        "--installer",
        action="store_true",
        help="构建安装程序"
    )
    
    args = parser.parse_args()
    
    # 切换到脚本所在目录
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # 清理
    if args.clean:
        clean_build()
    
    # 运行测试
    if args.test:
        if not run_tests():
            logger.error("测试失败，中止构建")
            return 1
    
    # 构建
    build_executable(debug=args.debug)
    
    # 构建安装程序
    if args.installer:
        build_installer()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
