# -*- coding: utf-8 -*-
"""
FastAPI 路由模块 - 定义所有 API 端点
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from ..core.network import get_local_ips
from .constants import MessageType, MessageSource
from .websocket_manager import WebSocketManager

if TYPE_CHECKING:
    from ..core.config import ConfigManager
    from ..core.file_handler import FileHandler
    from ..core.text_history import TextHistoryManager

logger = logging.getLogger(__name__)

# 创建路由器
api_router = APIRouter()
ws_router = APIRouter()


# ============ 依赖注入 ============

def get_config_manager() -> "ConfigManager":
    """获取配置管理器（需要在 app.py 中覆盖）"""
    raise NotImplementedError("需要在 create_app 中设置依赖注入")


def get_file_handler() -> "FileHandler":
    """获取文件处理器（需要在 app.py 中覆盖）"""
    raise NotImplementedError("需要在 create_app 中设置依赖注入")


def get_ws_manager() -> "WebSocketManager":
    """获取 WebSocket 管理器（需要在 app.py 中覆盖，或使用全局单例作为后备）"""
    # 尝试从全局单例获取（向后兼容）
    from .websocket_manager import get_websocket_manager
    return get_websocket_manager()


def get_text_history() -> "TextHistoryManager":
    """获取文本历史管理器（需要在 app.py 中覆盖，或使用全局单例作为后备）"""
    # 尝试从全局单例获取（向后兼容）
    from ..core.text_history import get_text_history_manager
    return get_text_history_manager()


# ============ 页面路由 ============

@api_router.get("/", response_class=HTMLResponse, tags=["Pages"])
async def index() -> HTMLResponse:
    """
    返回前端页面
    
    直接内嵌 HTML 内容，避免外部文件依赖。
    """
    html_content = _get_index_html()
    return HTMLResponse(content=html_content)


def _get_index_html() -> str:
    """获取前端 HTML 内容"""
    # 获取静态文件目录
    static_dir = Path(__file__).parent.parent / "static"
    html_file = static_dir / "index.html"
    
    if html_file.exists():
        return html_file.read_text(encoding="utf-8")
    
    # 如果文件不存在，返回最小化的内嵌 HTML
    return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LAN Drop & Sync Pro</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; margin-bottom: 20px; }
        .section { margin-bottom: 20px; }
        textarea { width: 100%; height: 150px; padding: 10px; border: 1px solid #ddd; border-radius: 4px; resize: vertical; }
        .file-list { list-style: none; padding: 0; }
        .file-item { padding: 10px; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center; }
        .btn { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; }
        .btn:hover { background: #0056b3; }
        .drop-zone { border: 2px dashed #ccc; padding: 40px; text-align: center; border-radius: 8px; margin-top: 10px; }
        .drop-zone.dragover { border-color: #007bff; background: #f0f7ff; }
        input[type="file"] { margin-top: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>LAN Drop & Sync Pro</h1>
        <div class="section">
            <h3>共享文本</h3>
            <textarea id="sharedText" placeholder="在此输入文本，将自动同步到所有设备..."></textarea>
        </div>
        <div class="section">
            <h3>文件传输</h3>
            <input type="file" id="fileInput" multiple>
            <div class="drop-zone" id="dropZone">拖拽文件到此处上传</div>
        </div>
        <div class="section">
            <h3>共享文件列表</h3>
            <ul class="file-list" id="fileList"></ul>
        </div>
    </div>
    <script>
        let ws = null;
        let debounceTimer = null;
        
        function connectWebSocket() {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            ws = new WebSocket(protocol + '//' + window.location.host + '/ws/text');
            
            ws.onmessage = function(event) {
                const msg = JSON.parse(event.data);
                if (msg.type === 'text_update' && msg.source !== 'web') {
                    document.getElementById('sharedText').value = msg.data;
                } else if (msg.type === 'file_list_update') {
                    updateFileList(msg.data);
                }
            };
            
            ws.onclose = function() { setTimeout(connectWebSocket, 3000); };
        }
        
        function updateFileList(files) {
            const list = document.getElementById('fileList');
            list.innerHTML = files.map(f => '<li class="file-item"><span>' + f.name + ' (' + formatSize(f.size) + ')</span><a href="/api/files/download/' + f.name + '" class="btn">下载</a></li>').join('');
        }
        
        function formatSize(bytes) {
            if (bytes < 1024) return bytes + ' B';
            if (bytes < 1048576) return (bytes/1024).toFixed(1) + ' KB';
            return (bytes/1048576).toFixed(1) + ' MB';
        }
        
        document.getElementById('sharedText').addEventListener('input', function() {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(function() {
                if (ws && ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({type: 'text_update', data: document.getElementById('sharedText').value}));
                }
            }, 300);
        });
        
        document.getElementById('fileInput').addEventListener('change', function(e) {
            Array.from(e.target.files).forEach(uploadFile);
        });
        
        const dropZone = document.getElementById('dropZone');
        dropZone.addEventListener('dragover', function(e) { e.preventDefault(); dropZone.classList.add('dragover'); });
        dropZone.addEventListener('dragleave', function() { dropZone.classList.remove('dragover'); });
        dropZone.addEventListener('drop', function(e) {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            Array.from(e.dataTransfer.files).forEach(uploadFile);
        });
        
        function uploadFile(file) {
            const formData = new FormData();
            formData.append('file', file);
            fetch('/api/files/upload', { method: 'POST', body: formData })
                .then(r => r.json()).then(data => { if (data.files) updateFileList(data.files); })
                .catch(err => console.error('Upload failed:', err));
        }
        
        connectWebSocket();
        fetch('/api/files').then(r => r.json()).then(data => updateFileList(data.files || []));
    </script>
</body>
</html>"""


# ============ API 路由 ============

@api_router.get("/api/config", tags=["Config"])
async def get_config(
    config: "ConfigManager" = Depends(get_config_manager),
) -> JSONResponse:
    """
    获取当前配置信息
    """
    return JSONResponse({
        "success": True,
        "data": {
            "download_dir": str(config.get_download_dir()),
            "port": config.get("port", 8000),
            "host": config.get("host", "0.0.0.0"),
        },
    })


@api_router.get("/api/ips", tags=["Network"])
async def get_ips() -> JSONResponse:
    """
    获取本机可用的 IP 地址列表
    """
    ips = get_local_ips()
    return JSONResponse({
        "success": True,
        "data": {
            "ips": ips,
            "count": len(ips),
        },
    })


@api_router.get("/api/text", tags=["Text"])
async def get_text(
    config: "ConfigManager" = Depends(get_config_manager),
) -> JSONResponse:
    """
    获取当前共享文本
    """
    text = config.get("last_text", "")
    return JSONResponse({
        "success": True,
        "data": text,
    })


@api_router.post("/api/text", tags=["Text"])
async def update_text(
    text: str = Form(default=""),
    client_id: str | None = Form(default=None),
    device_name: str | None = Form(default=None),
    device_type: str | None = Form(default=None),
    config: "ConfigManager" = Depends(get_config_manager),
    ws_manager: WebSocketManager = Depends(get_ws_manager),
    history_manager: "TextHistoryManager" = Depends(get_text_history),
) -> JSONResponse:
    """
    更新共享文本
    
    Args:
        text: 新的文本内容
        client_id: 客户端ID
        device_name: 设备名称
        device_type: 设备类型
    """
    # 获取旧文本
    old_text = config.get("last_text", "")
    
    # 确定操作类型
    if not old_text and text:
        operation = "create"
    elif old_text and not text:
        operation = "clear"
    else:
        operation = "update"
    
    # 记录历史
    history_manager.add_entry(
        old_text=old_text,
        new_text=text,
        client_id=client_id or "api_client",
        device_name=device_name or "API Client",
        device_type=device_type or "api",
    )
    
    # 保存文本
    config.set("last_text", text)
    
    # 通过 WebSocket 广播更新
    await ws_manager.send_text_update(text, sender_id=client_id)
    
    return JSONResponse({
        "success": True,
        "message": "文本已更新",
    })


# ============ 设备 API ============

@api_router.get("/api/devices", tags=["Devices"])
async def get_devices(
    ws_manager: WebSocketManager = Depends(get_ws_manager),
) -> JSONResponse:
    """
    获取已连接设备列表
    """
    devices = ws_manager.get_all_clients()
    return JSONResponse({
        "success": True,
        "count": len(devices),
        "devices": devices,
    })


@api_router.get("/api/devices/my-id", tags=["Devices"])
async def get_my_device_id() -> JSONResponse:
    """
    获取当前客户端ID（用于前端获取自己的ID）
    
    注意：实际ID由前端生成，此端点仅返回提示信息
    """
    return JSONResponse({
        "success": True,
        "message": "客户端ID由前端生成",
    })


# ============ 历史记录 API ============

@api_router.get("/api/text/history", tags=["History"])
async def get_text_history(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    client_id: str | None = Query(default=None),
    operation: str | None = Query(default=None),
    history_manager: "TextHistoryManager" = Depends(get_text_history),
) -> JSONResponse:
    """
    获取文本历史记录
    
    Args:
        limit: 返回数量限制 (1-100)
        offset: 偏移量
        client_id: 按客户端ID过滤
        operation: 按操作类型过滤 (create, update, clear)
    """
    entries = history_manager.get_entries(
        limit=limit,
        offset=offset,
        client_id=client_id,
        operation=operation,
    )
    total = history_manager.get_total_count(client_id=client_id)
    
    return JSONResponse({
        "success": True,
        "total": total,
        "limit": limit,
        "offset": offset,
        "entries": history_manager.to_api_response(entries),
    })


@api_router.get("/api/text/history/{entry_id}", tags=["History"])
async def get_text_history_entry(
    entry_id: str,
    history_manager: "TextHistoryManager" = Depends(get_text_history),
) -> JSONResponse:
    """
    获取单条历史记录详情
    
    Args:
        entry_id: 记录ID
    """
    entry = history_manager.get_entry(entry_id)
    
    if entry is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    return JSONResponse({
        "success": True,
        "entry": history_manager.to_api_response([entry])[0],
    })


@api_router.post("/api/text/history/{entry_id}/restore", tags=["History"])
async def restore_text_history(
    entry_id: str,
    config: "ConfigManager" = Depends(get_config_manager),
    ws_manager: WebSocketManager = Depends(get_ws_manager),
    history_manager: "TextHistoryManager" = Depends(get_text_history),
) -> JSONResponse:
    """
    恢复到指定版本的文本
    
    Args:
        entry_id: 记录ID
    """
    entry = history_manager.get_entry(entry_id)
    
    if entry is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    # 获取当前文本
    old_text = config.get("last_text", "")
    new_text = entry.new_text
    
    # 恢复文本
    config.set("last_text", new_text, save=True)
    
    # 广播更新
    await ws_manager.send_text_update(new_text, source="restore")
    
    # 记录此次恢复操作
    history_manager.add_entry(
        old_text=old_text,
        new_text=new_text,
        client_id="server",
        device_name="Server (Restore)",
        device_type="server",
    )
    
    # 获取格式化的时间
    entry_api = history_manager.to_api_response([entry])[0]
    
    return JSONResponse({
        "success": True,
        "message": f"已恢复到 {entry_api['datetime_formatted']}",
        "restored_text": new_text,
    })


# ============ 文件 API ============

@api_router.get("/api/files", tags=["Files"])
async def list_files(
    file_handler: "FileHandler" = Depends(get_file_handler),
) -> JSONResponse:
    """
    获取共享文件列表
    """
    files = file_handler.get_files_list()
    return JSONResponse({
        "success": True,
        "files": files,
    })


@api_router.post("/api/files/upload", tags=["Files"])
async def upload_file(
    file: UploadFile = File(...),
    client_id: str | None = Form(default=None),
    device_name: str | None = Form(default=None),
    file_handler: "FileHandler" = Depends(get_file_handler),
    ws_manager: WebSocketManager = Depends(get_ws_manager),
) -> JSONResponse:
    """
    上传文件（分块处理）
    
    使用分块 IO 方式接收和保存文件，支持大文件上传。
    支持记录上传设备信息。
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")
    
    try:
        # 分块保存文件，记录设备信息
        saved_path = file_handler.save_file_chunked(
            file.filename,
            file,
            uploaded_by=client_id,
            device_name=device_name,
        )
        
        # 获取更新后的文件列表
        files = file_handler.get_files_list()
        
        # 构建文件信息用于回调
        file_info = {
            "filename": file.filename,
            "saved_path": str(saved_path),
            "client_id": client_id,
            "device_name": device_name,
        }
        
        # 调用文件接收回调（通知电脑端刷新文件列表）
        if ws_manager._on_file_received:
            ws_manager._on_file_received(file_info)
        
        # 广播文件列表更新给所有客户端
        await ws_manager.send_file_update(files)
        
        return JSONResponse({
            "success": True,
            "message": f"文件 {file.filename} 上传成功",
            "files": files,
            "saved_path": str(saved_path),
        })
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except IOError as e:
        raise HTTPException(status_code=500, detail=str(e))


@api_router.get("/api/files/download/{filename}", tags=["Files"])
async def download_file(
    filename: str,
    file_handler: "FileHandler" = Depends(get_file_handler),
    preview: bool = False,
) -> FileResponse:
    """
    下载文件（分块传输）
    
    使用 FileResponse 进行分块传输，支持大文件下载。
    对于图片和PDF等可预览文件，返回正确的Content-Type以便浏览器预览。
    
    Args:
        filename: 文件名
        preview: 是否预览模式（True时使用inline，False时使用attachment）
    """
    import mimetypes
    from starlette.responses import FileResponse
    
    file_path = file_handler.get_file_path(filename)
    
    if file_path is None or not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    # 根据文件扩展名获取正确的Content-Type
    mime_type, _ = mimetypes.guess_type(filename)
    if mime_type is None:
        mime_type = "application/octet-stream"
    
    # 预览模式使用inline，下载模式使用attachment
    content_disposition_type = "inline" if preview else "attachment"
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type=mime_type,
        content_disposition_type=content_disposition_type,
    )


@api_router.delete("/api/files/{filename}", tags=["Files"])
async def delete_file(
    filename: str,
    file_handler: "FileHandler" = Depends(get_file_handler),
    ws_manager: WebSocketManager = Depends(get_ws_manager),
) -> JSONResponse:
    """
    删除文件
    """
    if not file_handler.file_exists(filename):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    success = file_handler.delete_file(filename)
    
    if success:
        # 广播文件列表更新
        files = file_handler.get_files_list()
        await ws_manager.send_file_update(files)
        
        return JSONResponse({
            "success": True,
            "message": f"文件 {filename} 已删除",
            "files": files,
        })
    else:
        raise HTTPException(status_code=500, detail="删除文件失败")


# ============ WebSocket 路由 ============

@ws_router.websocket("/ws/text")
async def websocket_text_endpoint(
    websocket: WebSocket,
    config: "ConfigManager" = Depends(get_config_manager),
    ws_manager: WebSocketManager = Depends(get_ws_manager),
) -> None:
    """
    WebSocket 文本同步端点
    
    支持双向实时文本同步和心跳检测。
    """
    await ws_manager.connect(websocket)
    
    try:
        # 发送当前文本
        current_text = config.get("last_text", "")
        await websocket.send_text(_make_message(
            MessageType.TEXT_UPDATE.value,
            current_text,
            MessageSource.INIT.value
        ))
        
        # 消息循环
        while True:
            message = await websocket.receive_text()
            await ws_manager.handle_message(websocket, message)
            
    except WebSocketDisconnect:
        # 客户端主动断开连接
        pass
    except Exception as e:
        # 记录错误但不影响其他连接
        logger.error(f"WebSocket 错误: {e}")
    finally:
        # 确保在任何情况下都安全移除连接
        try:
            await ws_manager.disconnect(websocket)
        except Exception as e:
            # 连接可能已经关闭，忽略清理时的异常
            logger.debug(f"清理 WebSocket 连接时出错（可忽略）: {e}")


def _make_message(msg_type: str, data: Any, source: str = MessageSource.SERVER.value) -> str:
    """创建 JSON 消息"""
    import json
    return json.dumps({
        "type": msg_type,
        "data": data,
        "source": source,
    }, ensure_ascii=False)


# ============ 健康检查 ============

@api_router.get("/api/health", tags=["System"])
async def health_check() -> JSONResponse:
    """
    健康检查端点
    """
    return JSONResponse({
        "success": True,
        "status": "healthy",
    })
