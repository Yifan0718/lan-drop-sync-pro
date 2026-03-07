# -*- coding: utf-8 -*-
"""
国际化翻译模块 - 存放所有UI文本的翻译字典
"""

from typing import Dict, Optional

# 界面翻译字典
I18N = {
    "zh": {
        # 窗口和分组标题
        "title": "LAN Drop & Sync Pro",
        "server_control": "服务器控制",
        "shared_files": "共享文件",
        "shared_text": "共享文本",
        "devices": "已连接设备",
        "conn_devices": "连接设备",
        # 服务器控制
        "start_server": "启动服务器",
        "stop_server": "停止服务器",
        "ip_address": "IP 地址:",
        "port": "端口:",
        "select_ip": "选择 IP:",
        "download_dir": "同步目录:",
        "change_dir": "更改目录",
        "browse": "浏览...",
        # 访问地址
        "visit_url": "访问地址:",
        "copy_url": "复制地址",
        "open_browser": "打开浏览器",
        # 文件操作
        "add_file": "添加文件",
        "refresh_list": "刷新列表",
        "open_dir": "打开目录",
        # 文本操作
        "chars": "字符",
        "clear": "清空",
        "copy": "复制",
        "shared_text_full": "共享文本 (双向实时同步)",
        "shared_files_full": "共享文件 (拖拽文件到此处添加)",
        "text_placeholder": "在此输入文本，将自动同步到所有连接的设备...",
        # 工具栏按钮
        "refresh_ip": "🔄 刷新 IP",
        "history": "📋 历史记录",
        "clear_history": "🗑 清空历史",
        "clear_text": "🧹 清空文本",
        "clear_list": "📋 清空列表",
        "rescan_files": "📂 加载文件夹",
        "delete_files": "🗑️ 删除文件",
        "reset_software": "⚠️ 重置软件",
        # 状态信息
        "connected_clients": "已连接客户端: {}",
        "no_devices": "暂无设备连接",
        "no_files": "没有文件可删除",
        "status_running": "状态: 运行中",
        "status_stopped": "状态: 未启动",
        "server_not_started": "服务未启动",
        "get_device_list_failed": "获取设备列表失败",
        # 确认对话框
        "confirm_delete": "确认删除",
        "confirm_reset": "确认重置",
        "confirm_clear": "确认清空",
        "confirm_exit": "确认退出",
        "confirm_restore": "确认恢复",
        "info": "提示",
        "port_error": "端口错误",
        "server_error": "服务错误",
        # 确认消息
        "confirm_clear_text": "确定要清空共享文本吗？",
        "confirm_delete_file": "确定要删除文件 \"{}\"吗？",
        "confirm_delete_all_files": "确定要删除当前列表中的所有 {} 个文件吗？\n\n⚠️ 此操作会永久删除真实文件，不可恢复！\n（仅删除列表中显示的文件）",
        "confirm_clear_history": "确定要清空所有 {} 条文本历史记录吗？\n此操作不可撤销！",
        "confirm_clear_textbox": "确定要清空当前文本框内容吗？\n此操作会同步到所有已连接的设备！",
        "confirm_clear_file_list": "确定要清空文件列表吗？\n\n共 {} 个文件记录\n\n⚠️ 此操作只会清除记录，不会删除真实文件！\n文件仍会保留在磁盘上。",
        "confirm_reset_all": "确定要清空所有记录并重置软件吗？\n\n{}\n\n⚠️ 此操作不会删除真实文件！",
        "confirm_exit_running": "服务正在运行，确定要退出吗？",
        "confirm_restore_version": "确定要恢复到 {} 在 {} 的版本吗？",
        # 提示消息
        "no_text_history": "没有文本历史记录可清空",
        "textbox_already_empty": "当前文本框已经是空的",
        "file_list_already_empty": "文件列表已经是空的",
        "files_loaded": "已加载 {} 个文件",
        "no_records_to_clear": "没有记录可清空",
        "select_history_first": "请先选择一条历史记录",
        "port_range_error": "端口号必须在1-65535 之间",
        "server_start_failed": "服务启动失败: {}",
        # 状态栏消息
        "status_ready": "就绪",
        "status_starting": "正在启动服务...",
        "status_stopping": "正在停止服务...",
        "status_started": "服务已启动: {}:{}",
        "status_stopped": "服务已停止",
        "status_error": "服务错误: {}",
        "text_copied": "文本已复制到剪贴板",
        "url_copied": "地址已复制到剪贴板",
        "dir_changed": "下载目录已更改为: {}",
        "file_added": "已添加: {}",
        "file_add_failed": "添加失败: {}",
        "files_added": "已添加 {} 个文件",
        "file_deleted": "已删除: {}",
        "select_files": "选择要共享的文件",
        "copying_files": "正在复制文件",
        "copying": "正在复制",
        "cancel": "取消",
        "failed": "失败",
        "copy_failed": "复制失败",
        "all_files": "所有文件 (*.*)",
        "history_cleared": "已清空 {} 条文本历史记录",
        "textbox_cleared": "已清空当前文本",
        "file_list_cleared": "已清空 {} 个文件记录（真实文件未删除)",
        "files_cleared": "已清空 {} 个文件",
        "software_reset": "软件已重置",
        "history_restored": "已恢复历史版本",
        "lang_switched": "语言已切换",
        # 文件夹上传
        "add_folder": "添加文件夹",
        "select_folder": "选择要共享的文件夹",
        "compressing_folder": "正在压缩文件夹...",
        "compressing_file": "正在压缩: {}",
        "folder_upload_complete": "文件夹已上传: {} ({} 个文件)",
        "folder_upload_failed": "文件夹上传失败: {}",
        "folder_empty": "文件夹为空",
        "folder_too_large": "文件夹大小为 {}，超过 500MB，是否继续？",
        "file_too_large": "文件大小为 {}，超过 500MB，是否继续？",
        "folders_and_files_added": "已添加: {} 个文件夹, {} 个文件",
        # 二维码
        "install_qrcode": "安装 qrcode\n以显示二维码",
        "qrcode_failed": "二维码\n生成失败",
        # 表头
        "header_filename": "文件名",
        "header_size": "大小",
        "header_modified": "修改时间",
        # 历史记录
        "text_history": "文本历史",
        "history_count": "共 {} 条记录",
        "restore": "恢复",
        "cancel": "取消",
        # 语言切换
        "lang_switch": "🌐 EN",
        # 重置项目
        "reset_text_history": "- 文本历史: {} 条",
        "reset_file_records": "- 文件记录: {} 条",
        "reset_textbox": "- 当前文本框: 将被清空",
    },
    "en": {
        # Window and group titles
        "title": "LAN Drop & Sync Pro",
        "server_control": "Server Control",
        "shared_files": "Shared Files",
        "shared_text": "Shared Text",
        "devices": "Connected Devices",
        "conn_devices": "Connected Devices",
        # Server control
        "start_server": "Start Server",
        "stop_server": "Stop Server",
        "ip_address": "IP Address:",
        "port": "Port:",
        "select_ip": "Select IP:",
        "download_dir": "Sync Dir:",
        "change_dir": "Change Dir",
        "browse": "Browse...",
        # Visit URL
        "visit_url": "Visit URL:",
        "copy_url": "Copy URL",
        "open_browser": "Open Browser",
        # File operations
        "add_file": "Add File",
        "refresh_list": "Refresh",
        "open_dir": "Open Folder",
        # Text operations
        "chars": "chars",
        "clear": "Clear",
        "copy": "Copy",
        "shared_text_full": "Shared Text (Real-time Bidirectional Sync)",
        "shared_files_full": "Shared Files (Drag and Drop to Add)",
        "text_placeholder": "Enter text here, it will sync to all connected devices...",
        # Toolbar buttons
        "refresh_ip": "🔄 Refresh IP",
        "history": "📋 History",
        "clear_history": "🗑 Clear History",
        "clear_text": "🧹 Clear Text",
        "clear_list": "📋 Clear List",
        "rescan_files": "📂 Load Folder",
        "delete_files": "🗑️ Delete Files",
        "reset_software": "⚠️ Reset Software",
        # Status messages
        "connected_clients": "Connected clients: {}",
        "no_devices": "No devices connected",
        "no_files": "No files to delete",
        "status_running": "Status: Running",
        "status_stopped": "Status: Stopped",
        "server_not_started": "Server not started",
        "get_device_list_failed": "Failed to get device list",
        # Confirm dialogs
        "confirm_delete": "Confirm Delete",
        "confirm_reset": "Confirm Reset",
        "confirm_clear": "Confirm Clear",
        "confirm_exit": "Confirm Exit",
        "confirm_restore": "Confirm Restore",
        "info": "Info",
        "port_error": "Port Error",
        "server_error": "Server Error",
        # Confirm messages
        "confirm_clear_text": "Clear shared text?",
        "confirm_delete_file": "Delete file \"{}\"?",
        "confirm_delete_all_files": "Delete all {} files in the list?\n\n⚠️ This will permanently delete real files, cannot be undone!\n(Only files shown in the list)",
        "confirm_clear_history": "Clear all {} text history records?\nThis action cannot be undone!",
        "confirm_clear_textbox": "Clear current text box?\nThis will sync to all connected devices!",
        "confirm_clear_file_list": "Clear file list?\n\n{} file records\n\n⚠️ This only clears records, real files will remain on disk!",
        "confirm_reset_all": "Clear all records and reset software?\n\n{}\n\n⚠️ This will not delete real files!",
        "confirm_exit_running": "Server is running, exit anyway?",
        "confirm_restore_version": "Restore to version from {} at {}?",
        # Info messages
        "no_text_history": "No text history to clear",
        "textbox_already_empty": "Text box is already empty",
        "file_list_already_empty": "File list is already empty",
        "files_loaded": "Loaded {} files",
        "no_records_to_clear": "No records to clear",
        "select_history_first": "Please select a history entry first",
        "port_range_error": "Port must be between 1-65535",
        "server_start_failed": "Server start failed: {}",
        # Status bar messages
        "status_ready": "Ready",
        "status_starting": "Starting server...",
        "status_stopping": "Stopping server...",
        "status_started": "Server started: {}:{}",
        "status_stopped": "Server stopped",
        "status_error": "Server error: {}",
        "text_copied": "Text copied to clipboard",
        "url_copied": "URL copied to clipboard",
        "dir_changed": "Download directory changed to: {}",
        "file_added": "Added: {}",
        "file_add_failed": "Add failed: {}",
        "files_added": "Added {} files",
        "file_deleted": "Deleted: {}",
        "select_files": "Select files to share",
        "copying_files": "Copying files",
        "copying": "Copying",
        "cancel": "Cancel",
        "failed": "Failed",
        "copy_failed": "Copy failed",
        "all_files": "All files (*.*)",
        "history_cleared": "Cleared {} text history records",
        "textbox_cleared": "Text box cleared",
        "file_list_cleared": "Cleared {} file records (real files not deleted)",
        "files_cleared": "Cleared {} files",
        "software_reset": "Software reset",
        "history_restored": "History version restored",
        "lang_switched": "Language switched",
        # Folder upload
        "add_folder": "Add Folder",
        "select_folder": "Select folder to share",
        "compressing_folder": "Compressing folder...",
        "compressing_file": "Compressing: {}",
        "folder_upload_complete": "Folder uploaded: {} ({} files)",
        "folder_upload_failed": "Folder upload failed: {}",
        "folder_empty": "Folder is empty",
        "folder_too_large": "Folder size is {}, exceeding 500MB. Continue?",
        "file_too_large": "File size is {}, exceeding 500MB. Continue?",
        "folders_and_files_added": "Added: {} folders, {} files",
        # QR Code
        "install_qrcode": "Install qrcode\nto show QR code",
        "qrcode_failed": "QR code\ngeneration failed",
        # Table headers
        "header_filename": "Filename",
        "header_size": "Size",
        "header_modified": "Modified",
        # History
        "text_history": "Text History",
        "history_count": "{} records total",
        "restore": "Restore",
        "cancel": "Cancel",
        # Language switch
        "lang_switch": "🌐 中文",
        # Reset items
        "reset_text_history": "- Text history: {} records",
        "reset_file_records": "- File records: {} records",
        "reset_textbox": "- Text box: will be cleared",
    }
}


def get_translation(lang: str, key: str) -> str:
    """
    获取翻译文本
    
    Args:
        lang: 语言代码 ("zh" 或 "en")
        key: 翻译键
    
    Returns:
        翻译后的文本，如果找不到返回键本身
    """
    return I18N.get(lang, {}).get(key, key)


def get_available_languages() -> list[str]:
    """
    获取可用语言列表
    
    Returns:
        语言代码列表
    """
    return list(I18N.keys())
