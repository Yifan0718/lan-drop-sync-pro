# -*- coding: utf-8 -*-
"""
配置管理模块 - 负责用户偏好设置的持久化存储
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class ConfigManager:
    """
    配置持久化管理器
    
    负责加载、保存和管理用户配置，支持自动创建配置文件和默认值回退。
    """
    
    # 默认配置
    DEFAULT_CONFIG: dict[str, Any] = {
        "host": "0.0.0.0",
        "port": 8000,
        "selected_ip": None,
        "download_dir": None,  # None 表示使用默认目录
        "window_geometry": None,
        "window_state": None,
        "last_text": "",
        "auto_start": False,
        "show_notifications": True,
    }
    
    def __init__(self, config_path: Path | None = None) -> None:
        """
        初始化配置管理器
        
        Args:
            config_path: 配置文件路径，如果为 None 则使用默认路径
        """
        if config_path is None:
            # 默认配置路径：用户目录下的 .lan_drop_sync 文件夹
            config_dir = Path.home() / ".lan_drop_sync_pro"
            config_dir.mkdir(parents=True, exist_ok=True)
            self.config_path = config_dir / "config.json"
        else:
            self.config_path = Path(config_path)
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._config: dict[str, Any] = {}
        self._load()
    
    def _load(self) -> None:
        """
        从文件加载配置
        
        如果配置文件不存在或损坏，将使用默认配置并创建新文件。
        """
        if self.config_path.exists():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    loaded_config = json.load(f)
                    # 合并默认配置和加载的配置，确保新字段有默认值
                    self._config = {**self.DEFAULT_CONFIG, **loaded_config}
                    logger.info(f"配置已从 {self.config_path} 加载")
            except json.JSONDecodeError as e:
                logger.warning(f"配置文件损坏，将使用默认配置: {e}")
                self._config = self.DEFAULT_CONFIG.copy()
            except Exception as e:
                logger.warning(f"加载配置失败，将使用默认配置: {e}")
                self._config = self.DEFAULT_CONFIG.copy()
        else:
            logger.info("配置文件不存在，将使用默认配置")
            self._config = self.DEFAULT_CONFIG.copy()
            self._save()
    
    def _save(self) -> None:
        """
        保存配置到文件
        
        将当前配置以 JSON 格式写入配置文件。
        """
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
            logger.debug(f"配置已保存到 {self.config_path}")
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key: 配置项键名
            default: 如果配置项不存在，返回的默认值
            
        Returns:
            配置项的值，如果不存在则返回 default
        """
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any, save: bool = True) -> None:
        """
        设置配置项
        
        Args:
            key: 配置项键名
            value: 配置项的值
            save: 是否立即保存到文件
        """
        self._config[key] = value
        if save:
            self._save()
    
    def update(self, values: dict[str, Any], save: bool = True) -> None:
        """
        批量更新配置项
        
        Args:
            values: 配置项字典
            save: 是否立即保存到文件
        """
        self._config.update(values)
        if save:
            self._save()
    
    def get_all(self) -> dict[str, Any]:
        """
        获取所有配置项的副本
        
        Returns:
            配置字典的副本
        """
        return self._config.copy()
    
    def reset(self, save: bool = True) -> None:
        """
        重置为默认配置
        
        Args:
            save: 是否立即保存到文件
        """
        self._config = self.DEFAULT_CONFIG.copy()
        if save:
            self._save()
        logger.info("配置已重置为默认值")
    
    def get_download_dir(self) -> Path:
        """
        获取下载目录路径
        
        如果未配置下载目录，则返回默认目录（用户目录下的 Downloads/LAN_Drop_Sync）
        
        Returns:
            下载目录的 Path 对象
        """
        download_dir = self.get("download_dir")
        if download_dir:
            path = Path(download_dir)
        else:
            path = Path.home() / "Downloads" / "LAN_Drop_Sync"
        
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    def set_download_dir(self, path: str | Path) -> None:
        """
        设置下载目录
        
        Args:
            path: 下载目录路径
        """
        self.set("download_dir", str(path))
    
    def __repr__(self) -> str:
        return f"ConfigManager(config_path={self.config_path!r})"
