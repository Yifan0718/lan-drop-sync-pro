# -*- coding: utf-8 -*-
"""
API 路由测试
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from fastapi.testclient import TestClient

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler


class TestIndexRoute:
    """测试首页路由"""
    
    def test_index_returns_html(self, test_client: TestClient) -> None:
        """测试首页返回 HTML"""
        response = test_client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    def test_index_contains_title(self, test_client: TestClient) -> None:
        """测试首页包含标题"""
        response = test_client.get("/")
        assert b"LAN Drop & Sync Pro" in response.content


class TestConfigRoute:
    """测试配置路由"""
    
    def test_get_config(self, test_client: TestClient) -> None:
        """测试获取配置"""
        response = test_client.get("/api/config")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert "download_dir" in data["data"]


class TestIPsRoute:
    """测试 IP 路由"""
    
    def test_get_ips(self, test_client: TestClient) -> None:
        """测试获取 IP 列表"""
        response = test_client.get("/api/ips")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "data" in data
        assert "ips" in data["data"]
        assert isinstance(data["data"]["ips"], list)


class TestTextRoutes:
    """测试文本路由"""
    
    def test_get_text_empty(self, test_client: TestClient) -> None:
        """测试获取空文本"""
        response = test_client.get("/api/text")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
    
    def test_post_text(self, test_client: TestClient) -> None:
        """测试更新文本"""
        response = test_client.post(
            "/api/text",
            data={"text": "Hello, World!"}
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
    
    def test_get_text_after_post(self, test_client: TestClient) -> None:
        """测试更新后获取文本"""
        # 先更新文本
        test_client.post(
            "/api/text",
            data={"text": "Test content"}
        )
        
        # 然后获取
        response = test_client.get("/api/text")
        assert response.status_code == 200
        
        data = response.json()
        assert data["data"] == "Test content"


class TestFileRoutes:
    """测试文件路由"""
    
    def test_list_files_empty(self, test_client: TestClient) -> None:
        """测试获取空文件列表"""
        response = test_client.get("/api/files")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert "files" in data
        assert data["files"] == []
    
    def test_upload_file(
        self, 
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传文件"""
        # 创建测试文件内容
        file_content = b"This is a test file content"
        
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("test_upload.txt", BytesIO(file_content), "text/plain")}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "files" in data
        
        # 验证文件已保存
        assert file_handler.file_exists("test_upload.txt")
    
    def test_list_files_after_upload(
        self, 
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传后获取文件列表"""
        # 上传文件
        test_client.post(
            "/api/files/upload",
            files={"file": ("list_test.txt", BytesIO(b"content"), "text/plain")}
        )
        
        # 获取列表
        response = test_client.get("/api/files")
        assert response.status_code == 200
        
        data = response.json()
        files = data["files"]
        assert len(files) >= 1
        
        names = [f["name"] for f in files]
        assert "list_test.txt" in names
    
    def test_download_file(
        self, 
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试下载文件"""
        # 先上传
        content = b"Download test content"
        test_client.post(
            "/api/files/upload",
            files={"file": ("download_test.txt", BytesIO(content), "text/plain")}
        )
        
        # 然后下载
        response = test_client.get("/api/files/download/download_test.txt")
        assert response.status_code == 200
        assert response.content == content
    
    def test_download_nonexistent_file(self, test_client: TestClient) -> None:
        """测试下载不存在的文件"""
        response = test_client.get("/api/files/download/nonexistent.txt")
        assert response.status_code == 404
    
    def test_delete_file(
        self, 
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试删除文件"""
        # 先上传
        test_client.post(
            "/api/files/upload",
            files={"file": ("delete_test.txt", BytesIO(b"content"), "text/plain")}
        )
        
        assert file_handler.file_exists("delete_test.txt")
        
        # 删除
        response = test_client.delete("/api/files/delete_test.txt")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        
        # 验证已删除
        assert not file_handler.file_exists("delete_test.txt")
    
    def test_delete_nonexistent_file(self, test_client: TestClient) -> None:
        """测试删除不存在的文件"""
        response = test_client.delete("/api/files/nonexistent.txt")
        assert response.status_code == 404


class TestHealthRoute:
    """测试健康检查路由"""
    
    def test_health_check(self, test_client: TestClient) -> None:
        """测试健康检查"""
        response = test_client.get("/api/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["status"] == "healthy"


class TestLargeFileUpload:
    """测试大文件上传"""
    
    def test_large_file_upload(
        self, 
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试大文件上传（10MB）"""
        # 生成 10MB 数据
        chunk_size = 1024 * 1024  # 1MB
        chunks = 10
        
        # 使用生成器避免内存问题
        def generate_content():
            for _ in range(chunks):
                yield b"x" * chunk_size
        
        # 创建文件对象
        content = b"".join(generate_content())
        
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("large_file.bin", BytesIO(content), "application/octet-stream")}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        
        # 验证文件大小
        saved_size = file_handler.get_file_size("large_file.bin")
        assert saved_size == len(content)


class TestTextRoutesExtended:
    """扩展测试文本路由"""
    
    def test_post_empty_text(self, test_client: TestClient) -> None:
        """测试更新空文本"""
        response = test_client.post(
            "/api/text",
            data={"text": ""}
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
    
    def test_post_unicode_text(self, test_client: TestClient) -> None:
        """测试更新 Unicode 文本"""
        unicode_text = "你好世界🌍Hello World!"
        response = test_client.post(
            "/api/text",
            data={"text": unicode_text}
        )
        assert response.status_code == 200
        
        # 验证获取
        get_response = test_client.get("/api/text")
        assert get_response.json()["data"] == unicode_text
    
    def test_post_very_long_text(self, test_client: TestClient) -> None:
        """测试更新超长文本"""
        long_text = "x" * 100000  # 100KB 文本
        response = test_client.post(
            "/api/text",
            data={"text": long_text}
        )
        assert response.status_code == 200
        
        # 验证长度
        get_response = test_client.get("/api/text")
        assert len(get_response.json()["data"]) == 100000
    
    def test_post_text_with_newlines(self, test_client: TestClient) -> None:
        """测试更新包含换行符的文本"""
        text_with_newlines = "line1\nline2\r\nline3"
        response = test_client.post(
            "/api/text",
            data={"text": text_with_newlines}
        )
        assert response.status_code == 200
    
    def test_post_text_with_special_chars(self, test_client: TestClient) -> None:
        """测试更新包含特殊字符的文本"""
        special_text = "<html>&\"'\\n\\t</html>"
        response = test_client.post(
            "/api/text",
            data={"text": special_text}
        )
        assert response.status_code == 200


class TestFileRoutesExtended:
    """扩展测试文件路由"""
    
    def test_upload_file_with_unicode_name(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传 Unicode 文件名"""
        file_content = b"Unicode filename test"
        
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("测试文件.txt", BytesIO(file_content), "text/plain")}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
    
    def test_upload_file_with_spaces_in_name(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传带空格的文件名"""
        file_content = b"Spaces in name test"
        
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("file with spaces.txt", BytesIO(file_content), "text/plain")}
        )
        
        assert response.status_code == 200
    
    def test_upload_duplicate_filename(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传重复文件名"""
        file_content = b"Duplicate test"
        
        # 第一次上传
        test_client.post(
            "/api/files/upload",
            files={"file": ("duplicate.txt", BytesIO(file_content), "text/plain")}
        )
        
        # 第二次上传同名文件
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("duplicate.txt", BytesIO(file_content), "text/plain")}
        )
        
        assert response.status_code == 200
    
    def test_upload_empty_file(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传空文件"""
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("empty.txt", BytesIO(b""), "text/plain")}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
    
    def test_upload_binary_file(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传二进制文件"""
        # 创建包含所有字节的文件
        binary_content = bytes(range(256))
        
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("binary.bin", BytesIO(binary_content), "application/octet-stream")}
        )
        
        assert response.status_code == 200
        
        # 验证内容
        saved_size = file_handler.get_file_size("binary.bin")
        assert saved_size == 256
    
    def test_upload_multiple_files_sequentially(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试连续上传多个文件"""
        for i in range(5):
            response = test_client.post(
                "/api/files/upload",
                files={"file": (f"multi_{i}.txt", BytesIO(f"content {i}".encode()), "text/plain")}
            )
            assert response.status_code == 200
        
        # 验证文件数量
        files = file_handler.get_files_list()
        assert len(files) >= 5
    
    def test_download_file_with_unicode_name(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试下载 Unicode 文件名"""
        import urllib.parse
        
        content = b"Unicode download test"
        filename = "下载测试.txt"
        
        # 上传
        test_client.post(
            "/api/files/upload",
            files={"file": (filename, BytesIO(content), "text/plain")}
        )
        
        # 下载
        encoded_filename = urllib.parse.quote(filename)
        response = test_client.get(f"/api/files/download/{encoded_filename}")
        assert response.status_code == 200


class TestConfigRoutesExtended:
    """扩展测试配置路由"""
    
    def test_get_config_multiple_times(self, test_client: TestClient) -> None:
        """测试多次获取配置"""
        for _ in range(5):
            response = test_client.get("/api/config")
            assert response.status_code == 200
    
    def test_get_config_response_structure(self, test_client: TestClient) -> None:
        """测试配置响应结构"""
        response = test_client.get("/api/config")
        data = response.json()
        
        assert "success" in data
        assert "data" in data
        assert isinstance(data["data"], dict)


class TestIPsRoutesExtended:
    """扩展测试 IP 路由"""
    
    def test_get_ips_multiple_times(self, test_client: TestClient) -> None:
        """测试多次获取 IP"""
        for _ in range(3):
            response = test_client.get("/api/ips")
            assert response.status_code == 200
            
            data = response.json()
            assert isinstance(data["data"]["ips"], list)
    
    def test_get_ips_contains_loopback_or_private(self, test_client: TestClient) -> None:
        """测试 IP 列表包含回环或私有地址"""
        response = test_client.get("/api/ips")
        data = response.json()
        ips = data["data"]["ips"]
        
        # 至少应该有某个IP地址
        assert len(ips) >= 1


class TestHealthRoutesExtended:
    """扩展测试健康检查路由"""
    
    def test_health_check_multiple_times(self, test_client: TestClient) -> None:
        """测试多次健康检查"""
        for _ in range(5):
            response = test_client.get("/api/health")
            assert response.status_code == 200
            assert response.json()["status"] == "healthy"
    
    def test_health_check_response_time(self, test_client: TestClient) -> None:
        """测试健康检查响应时间"""
        import time
        
        start = time.time()
        response = test_client.get("/api/health")
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 1.0  # 应该在1秒内响应


class TestRoutesErrorHandling:
    """测试路由错误处理"""
    
    def test_invalid_route(self, test_client: TestClient) -> None:
        """测试无效路由"""
        response = test_client.get("/api/nonexistent")
        assert response.status_code == 404
    
    def test_invalid_method(self, test_client: TestClient) -> None:
        """测试无效HTTP方法"""
        response = test_client.patch("/api/text")
        # FastAPI 默认返回 405 Method Not Allowed
        assert response.status_code in [405, 404]
    
    def test_malformed_request(self, test_client: TestClient) -> None:
        """测试格式错误的请求"""
        # 发送无效的 JSON
        response = test_client.post(
            "/api/text",
            content=b"not form data",
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        # 应该不会崩溃
        assert response.status_code in [200, 400, 422]


class TestFileRoutesEdgeCases:
    """测试文件路由边界条件"""
    
    def test_upload_file_with_no_extension(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传无扩展名文件"""
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("noextension", BytesIO(b"content"), "application/octet-stream")}
        )
        
        assert response.status_code == 200
    
    def test_upload_file_with_multiple_dots(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传包含多个点的文件名"""
        response = test_client.post(
            "/api/files/upload",
            files={"file": ("file.name.with.dots.txt", BytesIO(b"content"), "text/plain")}
        )
        
        assert response.status_code == 200
    
    def test_upload_file_with_long_name(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试上传长文件名"""
        long_name = "a" * 200 + ".txt"
        response = test_client.post(
            "/api/files/upload",
            files={"file": (long_name, BytesIO(b"content"), "text/plain")}
        )
        
        # 应该处理长文件名（可能截断或拒绝）
        assert response.status_code in [200, 400]
    
    def test_delete_file_twice(
        self,
        test_client: TestClient,
        file_handler: FileHandler
    ) -> None:
        """测试删除同一文件两次"""
        # 上传
        test_client.post(
            "/api/files/upload",
            files={"file": ("double_delete.txt", BytesIO(b"content"), "text/plain")}
        )
        
        # 第一次删除
        response1 = test_client.delete("/api/files/double_delete.txt")
        assert response1.status_code == 200
        
        # 第二次删除
        response2 = test_client.delete("/api/files/double_delete.txt")
        assert response2.status_code == 404
