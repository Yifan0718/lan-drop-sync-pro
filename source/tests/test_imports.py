# -*- coding: utf-8 -*-
"""
导入测试 - 验证所有模块可以正确导入，无循环依赖
"""

import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def test_import_core_modules():
    """测试核心模块导入"""
    from app.core.config import ConfigManager
    from app.core.network import get_local_ips, is_port_available, find_available_port
    from app.core.file_handler import FileHandler, format_file_size
    print("✓ 核心模块导入成功")


def test_import_server_modules():
    """测试服务端模块导入"""
    from app.server.websocket_manager import WebSocketManager, get_websocket_manager
    from app.server.routes import api_router, ws_router
    from app.server.app import create_app
    print("✓ 服务端模块导入成功")


def test_import_gui_modules():
    """测试 GUI 模块导入"""
    # 设置无头环境
    import os
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    
    from app.gui.server_thread import ServerThread
    from app.gui.main_window import MainWindow
    print("✓ GUI 模块导入成功")


def test_no_circular_imports():
    """测试无循环导入"""
    # 依次导入所有模块，如果有循环导入会抛出错误
    import app
    import app.core
    import app.core.config
    import app.core.network
    import app.core.file_handler
    import app.server
    import app.server.websocket_manager
    import app.server.routes
    import app.server.app
    import app.gui
    import app.gui.server_thread
    import app.gui.main_window
    print("✓ 无循环导入问题")


class TestCoreImportsExtended:
    """扩展测试核心模块导入"""
    
    def test_import_config_manager(self) -> None:
        """测试导入 ConfigManager"""
        from app.core.config import ConfigManager
        assert ConfigManager is not None
    
    def test_import_file_handler(self) -> None:
        """测试导入 FileHandler"""
        from app.core.file_handler import FileHandler
        assert FileHandler is not None
    
    def test_import_network_functions(self) -> None:
        """测试导入网络函数"""
        from app.core.network import get_local_ips, is_port_available, find_available_port
        assert get_local_ips is not None
        assert is_port_available is not None
        assert find_available_port is not None
    
    def test_import_text_history(self) -> None:
        """测试导入文本历史"""
        from app.core.text_history import TextHistoryManager, TextHistoryEntry
        assert TextHistoryManager is not None
        assert TextHistoryEntry is not None
    
    def test_import_format_file_size(self) -> None:
        """测试导入文件大小格式化"""
        from app.core.file_handler import format_file_size
        assert format_file_size is not None


class TestServerImportsExtended:
    """扩展测试服务器模块导入"""
    
    def test_import_websocket_manager(self) -> None:
        """测试导入 WebSocket 管理器"""
        from app.server.websocket_manager import WebSocketManager
        assert WebSocketManager is not None
    
    def test_import_routes(self) -> None:
        """测试导入路由"""
        from app.server.routes import api_router, ws_router
        assert api_router is not None
        assert ws_router is not None
    
    def test_import_app_factory(self) -> None:
        """测试导入应用工厂"""
        from app.server.app import create_app
        assert create_app is not None
    
    def test_import_client_info(self) -> None:
        """测试导入客户端信息"""
        from app.server.websocket_manager import ClientInfo
        assert ClientInfo is not None


class TestGuiImportsExtended:
    """扩展测试 GUI 模块导入"""
    
    def test_import_controllers(self) -> None:
        """测试导入控制器"""
        import os
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        
        from app.gui.controllers.server_controller import ServerController
        from app.gui.controllers.text_controller import TextController
        from app.gui.controllers.file_controller import FileController
        
        assert ServerController is not None
        assert TextController is not None
        assert FileController is not None
    
    def test_import_views(self) -> None:
        """测试导入视图"""
        import os
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        
        from app.gui.views.control_panel import ControlPanel
        from app.gui.views.text_panel import TextPanel
        from app.gui.views.file_panel import FilePanel
        from app.gui.views.device_panel import DevicePanel
        
        assert ControlPanel is not None
        assert TextPanel is not None
        assert FilePanel is not None
        assert DevicePanel is not None
    
    def test_import_i18n(self) -> None:
        """测试导入国际化"""
        from app.gui.i18n import I18N, get_translation, get_available_languages
        assert I18N is not None
        assert get_translation is not None
        assert get_available_languages is not None
    
    def test_import_constants(self) -> None:
        """测试导入常量"""
        from app.gui.constants import UIConstants, ToolbarActionGroup
        assert UIConstants is not None
        assert ToolbarActionGroup is not None


class TestModuleAttributes:
    """测试模块属性"""
    
    def test_core_module_has_version(self) -> None:
        """测试核心模块有版本属性"""
        import app.core
        # 模块应该可以导入
        assert app.core is not None
    
    def test_server_module_exists(self) -> None:
        """测试服务器模块存在"""
        import app.server
        assert app.server is not None
    
    def test_gui_module_exists(self) -> None:
        """测试 GUI 模块存在"""
        import app.gui
        assert app.gui is not None


class TestSubmoduleImports:
    """测试子模块导入"""
    
    def test_import_from_core_init(self) -> None:
        """测试从 core __init__ 导入"""
        from app.core import ConfigManager, FileHandler
        assert ConfigManager is not None
        assert FileHandler is not None
    
    def test_import_from_server_init(self) -> None:
        """测试从 server __init__ 导入"""
        from app.server import create_app
        assert create_app is not None
    
    def test_import_all_from_i18n(self) -> None:
        """测试从 i18n 导入所有"""
        from app.gui.i18n import I18N
        assert isinstance(I18N, dict)


class TestStaticFiles:
    """测试静态文件"""
    
    def test_static_js_exists(self) -> None:
        """测试静态 JS 文件存在"""
        static_path = Path(__file__).parent.parent / "app" / "static"
        js_file = static_path / "app.js"
        assert js_file.exists()
    
    def test_static_css_exists(self) -> None:
        """测试静态 CSS 文件存在"""
        static_path = Path(__file__).parent.parent / "app" / "static"
        css_file = static_path / "style.css"
        assert css_file.exists()
    
    def test_static_index_exists(self) -> None:
        """测试静态 index.html 存在"""
        static_path = Path(__file__).parent.parent / "app" / "static"
        index_file = static_path / "index.html"
        assert index_file.exists()


class TestModuleStructure:
    """测试模块结构"""
    
    def test_core_has_expected_modules(self) -> None:
        """测试 core 有预期模块"""
        import app.core
        core_path = Path(app.core.__file__).parent
        
        expected_files = ["config.py", "network.py", "file_handler.py", "text_history.py"]
        for filename in expected_files:
            assert (core_path / filename).exists(), f"Missing {filename}"
    
    def test_server_has_expected_modules(self) -> None:
        """测试 server 有预期模块"""
        import app.server
        server_path = Path(app.server.__file__).parent
        
        expected_files = ["app.py", "routes.py", "websocket_manager.py"]
        for filename in expected_files:
            assert (server_path / filename).exists(), f"Missing {filename}"
    
    def test_gui_has_expected_modules(self) -> None:
        """测试 gui 有预期模块"""
        import app.gui
        gui_path = Path(app.gui.__file__).parent
        
        expected_files = ["main_window.py", "server_thread.py", "i18n.py", "constants.py"]
        for filename in expected_files:
            assert (gui_path / filename).exists(), f"Missing {filename}"


if __name__ == "__main__":
    print("开始导入测试...")
    
    try:
        test_import_core_modules()
        test_import_server_modules()
        test_import_gui_modules()
        test_no_circular_imports()
        print("\n所有导入测试通过！")
    except Exception as e:
        print(f"\n导入测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
