# -*- coding: utf-8 -*-
"""
GUI 常量定义 - UI 相关的常量和配置
"""


class UIConstants:
    """UI 常量"""
    # 窗口尺寸
    MIN_WINDOW_WIDTH = 800
    MIN_WINDOW_HEIGHT = 600
    DEFAULT_WINDOW_WIDTH = 1000
    DEFAULT_WINDOW_HEIGHT = 700
    
    # 二维码
    QR_CODE_SIZE = 120
    QR_CODE_DISPLAY_SIZE = 110
    
    # 设备列表刷新间隔（毫秒）
    DEVICE_REFRESH_INTERVAL_MS = 3000
    
    # 状态栏消息持续时间（毫秒）
    STATUS_MESSAGE_DURATION_MS = 3000
    
    # 服务器状态颜色
    STATUS_COLOR_RUNNING = "#28a745"
    STATUS_COLOR_STOPPED = "#dc3545"


class ToolbarActionGroup:
    """工具栏操作分组"""
    SERVER = "server"
    TEXT = "text"
    FILE = "file"
    SYSTEM = "system"


class ProgressConstants:
    """
    进度条和警告阈值常量
    
    进度条触发标准：
    - 总大小 >20MB（对于文件或文件夹）
    - 文件数量 >10个（对于文件夹）
    满足任意一个条件即显示进度条
    
    警告触发标准：
    - 总大小 >500MB（对于文件或文件夹）
    超过此大小会弹出确认对话框
    """
    # 显示进度条的大小阈值（20MB）
    PROGRESS_SIZE_THRESHOLD = 20 * 1024 * 1024
    # 显示进度条的文件数量阈值
    PROGRESS_FILE_COUNT_THRESHOLD = 10
    # 大文件/文件夹警告阈值（500MB）
    SIZE_WARNING_THRESHOLD = 500 * 1024 * 1024
