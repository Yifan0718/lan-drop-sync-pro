# -*- coding: utf-8 -*-
"""
文本历史记录管理器 - 记录文本变更历史，支持版本追踪
"""

from __future__ import annotations

import json
import logging
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

logger = logging.getLogger(__name__)


@dataclass
class TextHistoryEntry:
    """
    文本历史记录条目
    
    Attributes:
        id: 记录唯一ID
        timestamp: 时间戳
        client_id: 操作者客户端ID
        device_name: 设备名称
        device_type: 设备类型 (pc, phone, tablet, browser)
        operation: 操作类型 (create, update, clear)
        old_text: 变更前完整文本
        new_text: 变更后完整文本
        diff_summary: 变更摘要 (如 "+50字符, -10字符")
    """
    id: str
    timestamp: float
    client_id: str
    device_name: str
    device_type: str
    operation: str
    old_text: str
    new_text: str
    diff_summary: str
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "TextHistoryEntry":
        """从字典创建"""
        return cls(**data)


class TextHistoryManager:
    """
    文本历史记录管理器
    
    管理文本变更历史，支持：
    - 记录每次文本变更
    - 查询历史记录
    - 恢复到指定版本
    - 持久化存储
    """
    
    DEFAULT_MAX_ENTRIES = 100  # 默认最大记录数
    
    def __init__(
        self,
        config_dir: Path | None = None,
        max_entries: int = DEFAULT_MAX_ENTRIES,
    ) -> None:
        """
        初始化历史记录管理器
        
        Args:
            config_dir: 配置目录路径
            max_entries: 最大记录数
        """
        self._entries: list[TextHistoryEntry] = []
        self._max_entries = max_entries
        self._lock = False  # 简单的锁标志
        
        # 设置存储路径
        if config_dir is None:
            config_dir = Path.home() / ".lan_drop_sync_pro"
        self._config_dir = config_dir
        self._history_file = config_dir / "text_history.json"
        
        # 确保目录存在
        self._config_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载历史记录
        self._load()
    
    def _load(self) -> None:
        """从文件加载历史记录"""
        if not self._history_file.exists():
            logger.info("历史记录文件不存在，将创建新文件")
            return
        
        try:
            with open(self._history_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            self._entries = [
                TextHistoryEntry.from_dict(entry)
                for entry in data.get("entries", [])
            ]
            logger.info(f"已加载 {len(self._entries)} 条历史记录")
            
        except Exception as e:
            logger.error(f"加载历史记录失败: {e}")
            self._entries = []
    
    def _save(self) -> None:
        """保存历史记录到文件"""
        try:
            data = {
                "version": 1,
                "entries": [entry.to_dict() for entry in self._entries],
            }
            
            with open(self._history_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.debug(f"已保存 {len(self._entries)} 条历史记录")
            
        except Exception as e:
            logger.error(f"保存历史记录失败: {e}")
    
    @staticmethod
    def _calculate_diff_summary(old_text: str, new_text: str) -> str:
        """
        计算文本变更摘要
        
        Args:
            old_text: 变更前文本
            new_text: 变更后文本
            
        Returns:
            变更摘要字符串
        """
        old_len = len(old_text)
        new_len = len(new_text)
        diff = new_len - old_len
        
        if diff > 0:
            return f"+{diff}字符"
        elif diff < 0:
            return f"{diff}字符"
        else:
            if old_text == new_text:
                return "无变化"
            else:
                return "内容变化(长度不变)"
    
    @staticmethod
    def _determine_operation(old_text: str, new_text: str) -> str:
        """
        判断操作类型
        
        Args:
            old_text: 变更前文本
            new_text: 变更后文本
            
        Returns:
            操作类型: create, update, clear
        """
        if not old_text and new_text:
            return "create"
        elif old_text and not new_text:
            return "clear"
        else:
            return "update"
    
    def add_entry(
        self,
        old_text: str,
        new_text: str,
        client_id: str,
        device_name: str = "Unknown",
        device_type: str = "browser",
    ) -> TextHistoryEntry:
        """
        添加历史记录条目
        
        Args:
            old_text: 变更前文本
            new_text: 变更后文本
            client_id: 客户端ID
            device_name: 设备名称
            device_type: 设备类型
            
        Returns:
            新创建的历史记录条目
        """
        # 跳过无变化的记录
        if old_text == new_text:
            logger.debug("文本无变化，跳过记录")
            # 返回一个空记录标识（调用方可以检查）
            return TextHistoryEntry(
                id="",
                timestamp=0,
                client_id=client_id,
                device_name=device_name,
                device_type=device_type,
                operation="noop",
                old_text="",
                new_text="",
                diff_summary="无变化",
            )
        
        entry = TextHistoryEntry(
            id=str(uuid.uuid4()),
            timestamp=time.time(),
            client_id=client_id,
            device_name=device_name,
            device_type=device_type,
            operation=self._determine_operation(old_text, new_text),
            old_text=old_text,
            new_text=new_text,
            diff_summary=self._calculate_diff_summary(old_text, new_text),
        )
        
        # 添加到列表开头（最新的在前）
        self._entries.insert(0, entry)
        
        # 限制记录数量
        if len(self._entries) > self._max_entries:
            removed = self._entries[self._max_entries:]
            self._entries = self._entries[:self._max_entries]
            logger.info(f"已移除 {len(removed)} 条旧记录")
        
        # 保存到文件
        self._save()
        
        logger.info(
            f"添加历史记录: {entry.operation} by {device_name} ({entry.diff_summary})"
        )
        
        return entry
    
    def get_entries(
        self,
        limit: int = 50,
        offset: int = 0,
        client_id: str | None = None,
        operation: str | None = None,
    ) -> list[TextHistoryEntry]:
        """
        获取历史记录列表
        
        Args:
            limit: 返回数量限制
            offset: 偏移量
            client_id: 按客户端ID过滤
            operation: 按操作类型过滤
            
        Returns:
            历史记录列表
        """
        entries = self._entries
        
        # 过滤
        if client_id:
            entries = [e for e in entries if e.client_id == client_id]
        if operation:
            entries = [e for e in entries if e.operation == operation]
        
        # 分页
        return entries[offset:offset + limit]
    
    def get_entry(self, entry_id: str) -> TextHistoryEntry | None:
        """
        获取单条历史记录
        
        Args:
            entry_id: 记录ID
            
        Returns:
            历史记录条目，不存在则返回 None
        """
        for entry in self._entries:
            if entry.id == entry_id:
                return entry
        return None
    
    def get_total_count(self, client_id: str | None = None) -> int:
        """
        获取记录总数
        
        Args:
            client_id: 按客户端ID过滤
            
        Returns:
            记录总数
        """
        if client_id:
            return len([e for e in self._entries if e.client_id == client_id])
        return len(self._entries)
    
    def clear_all(self) -> None:
        """清空所有历史记录"""
        self._entries = []
        self._save()
        logger.info("已清空所有历史记录")
    
    def to_api_response(self, entries: list[TextHistoryEntry]) -> list[dict]:
        """
        转换为API响应格式
        
        包含格式化的时间和摘要信息
        
        Args:
            entries: 历史记录列表
            
        Returns:
            API响应格式的列表
        """
        from datetime import datetime
        
        result = []
        for entry in entries:
            dt = datetime.fromtimestamp(entry.timestamp)
            
            # 获取文本摘要（前50字符）
            old_summary = entry.old_text[:50] + ("..." if len(entry.old_text) > 50 else "")
            new_summary = entry.new_text[:50] + ("..." if len(entry.new_text) > 50 else "")
            
            result.append({
                "id": entry.id,
                "timestamp": entry.timestamp,
                "time_formatted": dt.strftime("%H:%M:%S"),
                "date_formatted": dt.strftime("%Y-%m-%d"),
                "datetime_formatted": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "client_id": entry.client_id,
                "device_name": entry.device_name,
                "device_type": entry.device_type,
                "operation": entry.operation,
                "old_text": entry.old_text,
                "new_text": entry.new_text,
                "old_text_summary": old_summary,
                "new_text_summary": new_summary,
                "old_text_length": len(entry.old_text),
                "new_text_length": len(entry.new_text),
                "diff_summary": entry.diff_summary,
            })
        
        return result


# 全局单例实例
_history_manager: TextHistoryManager | None = None


def get_text_history_manager(
    config_dir: Path | None = None,
    max_entries: int = TextHistoryManager.DEFAULT_MAX_ENTRIES,
) -> TextHistoryManager:
    """
    获取全局文本历史记录管理器实例
    
    Args:
        config_dir: 配置目录路径
        max_entries: 最大记录数
        
    Returns:
        TextHistoryManager 实例
    """
    global _history_manager
    if _history_manager is None:
        _history_manager = TextHistoryManager(config_dir, max_entries)
    return _history_manager


def reset_text_history_manager() -> None:
    """重置全局历史记录管理器实例（用于测试）"""
    global _history_manager
    _history_manager = None
