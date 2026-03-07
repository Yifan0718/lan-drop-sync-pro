# -*- coding: utf-8 -*-
"""
服务端常量定义 - WebSocket 消息类型和来源
"""

from enum import Enum


class MessageType(str, Enum):
    """
    WebSocket 消息类型枚举
    
    继承 str 使其可以直接用于 JSON 序列化
    """
    # 文本同步
    TEXT_UPDATE = "text_update"
    
    # 文件列表更新
    FILE_LIST_UPDATE = "file_list_update"
    
    # 设备列表更新
    DEVICE_LIST_UPDATE = "device_list_update"
    
    # 通知消息
    NOTIFICATION = "notification"
    
    # 客户端信息注册
    CLIENT_INFO = "client_info"
    
    # 心跳检测
    PING = "ping"
    PONG = "pong"


class MessageSource(str, Enum):
    """
    WebSocket 消息来源枚举
    """
    SERVER = "server"
    WEB = "web"
    PC_GUI = "pc_gui"
    RESTORE = "restore"
    INIT = "init"
