# -*- coding: utf-8 -*-
"""测试静态文件"""

import pytest
from pathlib import Path


class TestStaticFilesExist:
    """测试静态文件存在"""

    def test_static_directory_exists(self) -> None:
        """测试静态目录存在"""
        static_dir = Path("app/static")
        assert static_dir.exists()
        assert static_dir.is_dir()

    def test_index_html_exists(self) -> None:
        """测试 index.html 存在"""
        index_path = Path("app/static/index.html")
        assert index_path.exists()
        assert index_path.is_file()

    def test_app_js_exists(self) -> None:
        """测试 app.js 存在"""
        js_path = Path("app/static/app.js")
        assert js_path.exists()
        assert js_path.is_file()

    def test_style_css_exists(self) -> None:
        """测试 style.css 存在"""
        css_path = Path("app/static/style.css")
        assert css_path.exists()
        assert css_path.is_file()

    def test_jszip_min_js_exists(self) -> None:
        """测试 jszip.min.js 存在"""
        jszip_path = Path("app/static/jszip.min.js")
        assert jszip_path.exists()
        assert jszip_path.is_file()


class TestIndexHtmlContent:
    """测试 index.html 内容"""

    @pytest.fixture
    def index_content(self) -> str:
        """获取 index.html 内容"""
        index_path = Path("app/static/index.html")
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()

    def test_index_has_doctype(self, index_content: str) -> None:
        """测试 index.html 有 DOCTYPE"""
        assert "<!DOCTYPE html>" in index_content or "<!doctype html>" in index_content.lower()

    def test_index_has_html_tag(self, index_content: str) -> None:
        """测试 index.html 有 html 标签"""
        assert "<html" in index_content.lower()

    def test_index_has_head_tag(self, index_content: str) -> None:
        """测试 index.html 有 head 标签"""
        assert "<head" in index_content.lower()

    def test_index_has_body_tag(self, index_content: str) -> None:
        """测试 index.html 有 body 标签"""
        assert "<body" in index_content.lower()

    def test_index_has_title(self, index_content: str) -> None:
        """测试 index.html 有 title"""
        assert "<title" in index_content.lower()

    def test_index_links_app_js(self, index_content: str) -> None:
        """测试 index.html 链接 app.js"""
        assert "app.js" in index_content

    def test_index_links_style_css(self, index_content: str) -> None:
        """测试 index.html 链接 style.css"""
        assert "style.css" in index_content

    def test_index_links_jszip(self, index_content: str) -> None:
        """测试 index.html 链接 jszip"""
        assert "jszip" in index_content.lower()

    def test_index_has_meta_charset(self, index_content: str) -> None:
        """测试 index.html 有 charset 声明"""
        assert "charset" in index_content.lower()

    def test_index_has_meta_viewport(self, index_content: str) -> None:
        """测试 index.html 有 viewport 声明"""
        assert "viewport" in index_content.lower()


class TestAppJsContent:
    """测试 app.js 内容"""

    @pytest.fixture
    def js_content(self) -> str:
        """获取 app.js 内容"""
        js_path = Path("app/static/app.js")
        with open(js_path, "r", encoding="utf-8") as f:
            return f.read()

    def test_js_has_websocket_connection(self, js_content: str) -> None:
        """测试 app.js 有 WebSocket 连接"""
        assert "WebSocket" in js_content or "websocket" in js_content

    def test_js_has_event_listener(self, js_content: str) -> None:
        """测试 app.js 有事件监听"""
        assert "addEventListener" in js_content or "on" in js_content

    def test_js_has_fetch_or_xhr(self, js_content: str) -> None:
        """测试 app.js 有 fetch 或 XHR"""
        assert "fetch" in js_content or "XMLHttpRequest" in js_content or "$.ajax" in js_content

    def test_js_is_not_empty(self, js_content: str) -> None:
        """测试 app.js 不为空"""
        assert len(js_content.strip()) > 100

    def test_js_has_function_definition(self, js_content: str) -> None:
        """测试 app.js 有函数定义"""
        assert "function" in js_content or "=>" in js_content

    def test_js_has_dom_manipulation(self, js_content: str) -> None:
        """测试 app.js 有 DOM 操作"""
        assert "document." in js_content or "getElementById" in js_content or "querySelector" in js_content


class TestStyleCssContent:
    """测试 style.css 内容"""

    @pytest.fixture
    def css_content(self) -> str:
        """获取 style.css 内容"""
        css_path = Path("app/static/style.css")
        with open(css_path, "r", encoding="utf-8") as f:
            return f.read()

    def test_css_is_not_empty(self, css_content: str) -> None:
        """测试 style.css 不为空"""
        assert len(css_content.strip()) > 50

    def test_css_has_body_style(self, css_content: str) -> None:
        """测试 style.css 有 body 样式"""
        assert "body" in css_content

    def test_css_has_valid_syntax(self, css_content: str) -> None:
        """测试 style.css 有大括号"""
        assert "{" in css_content
        assert "}" in css_content


class TestJszipFile:
    """测试 jszip.min.js 文件"""

    def test_jszip_is_not_empty(self) -> None:
        """测试 jszip.min.js 不为空"""
        jszip_path = Path("app/static/jszip.min.js")
        with open(jszip_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert len(content.strip()) > 100

    def test_jszip_is_minified(self) -> None:
        """测试 jszip.min.js 是压缩版"""
        jszip_path = Path("app/static/jszip.min.js")
        with open(jszip_path, "r", encoding="utf-8") as f:
            content = f.read()
        # 压缩版通常有较少的换行
        lines = content.strip().split("\n")
        assert len(lines) < 50  # 压缩版通常行数较少


class TestStaticFilesEncoding:
    """测试静态文件编码"""

    def test_index_html_utf8_encoding(self) -> None:
        """测试 index.html UTF-8 编码"""
        index_path = Path("app/static/index.html")
        with open(index_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert isinstance(content, str)

    def test_app_js_utf8_encoding(self) -> None:
        """测试 app.js UTF-8 编码"""
        js_path = Path("app/static/app.js")
        with open(js_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert isinstance(content, str)

    def test_style_css_utf8_encoding(self) -> None:
        """测试 style.css UTF-8 编码"""
        css_path = Path("app/static/style.css")
        with open(css_path, "r", encoding="utf-8") as f:
            content = f.read()
        assert isinstance(content, str)


class TestStaticFilesSize:
    """测试静态文件大小"""

    def test_index_html_reasonable_size(self) -> None:
        """测试 index.html 大小合理"""
        index_path = Path("app/static/index.html")
        size = index_path.stat().st_size
        assert size > 0
        assert size < 1024 * 1024  # 小于 1MB

    def test_app_js_reasonable_size(self) -> None:
        """测试 app.js 大小合理"""
        js_path = Path("app/static/app.js")
        size = js_path.stat().st_size
        assert size > 0
        assert size < 10 * 1024 * 1024  # 小于 10MB

    def test_style_css_reasonable_size(self) -> None:
        """测试 style.css 大小合理"""
        css_path = Path("app/static/style.css")
        size = css_path.stat().st_size
        assert size > 0
        assert size < 1024 * 1024  # 小于 1MB
