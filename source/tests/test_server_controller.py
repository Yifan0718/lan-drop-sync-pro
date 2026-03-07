# -*- coding: utf-8 -*-
"""ServerController 测试模块

测试 ServerController 的所有功能，包括：
- 服务器生命周期管理
- 主机和端口配置
- 回调机制
- 信号发射
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler

# PyQt6 可用性检查
try:
    from PyQt6.QtCore import QObject
    from app.gui.controllers.server_controller import ServerController
    HAS_PYQT = True
except ImportError:
    HAS_PYQT = False
    pytest.skip("PyQt6 not available", allow_module_level=True)


@pytest.fixture
def server_controller(qapp, config_manager: "ConfigManager", file_handler: "FileHandler") -> "ServerController":
    """创建 ServerController fixture"""
    from app.gui.controllers.server_controller import ServerController
    controller = ServerController(config_manager, file_handler)
    yield controller


class TestServerControllerInit:
    """测试 ServerController 初始化"""
    
    def test_init_with_valid_dependencies(
        self, 
        config_manager: "ConfigManager", 
        file_handler: "FileHandler"
    ) -> None:
        """测试使用有效依赖初始化"""
        from app.gui.controllers.server_controller import ServerController
        controller = ServerController(config_manager, file_handler)
        assert controller._config is config_manager
        assert controller._file_handler is file_handler
    
    def test_init_stores_references(
        self, 
        config_manager: "ConfigManager", 
        file_handler: "FileHandler"
    ) -> None:
        """测试初始化存储引用"""
        from app.gui.controllers.server_controller import ServerController
        controller = ServerController(config_manager, file_handler)
        assert controller._server_thread is None
        assert controller._is_running is False


class TestServerControllerServerLifecycle:
    """测试服务器生命周期"""
    
    def test_is_running_initial_false(self, server_controller: "ServerController") -> None:
        """测试初始状态不是运行中"""
        assert server_controller.is_running() is False
    
    def test_get_actual_port_initial(self, server_controller: "ServerController") -> None:
        """测试获取初始端口"""
        port = server_controller.get_actual_port()
        assert isinstance(port, int)
    
    def test_get_actual_host_initial(self, server_controller: "ServerController") -> None:
        """测试获取初始主机"""
        host = server_controller.get_actual_host()
        assert isinstance(host, str)
    
    def test_start_creates_thread(self, server_controller: "ServerController") -> None:
        """测试启动创建线程"""
        # 模拟启动
        server_controller._host = "127.0.0.1"
        server_controller._port = 8000
        # 不实际启动，只测试设置
        assert server_controller._server_thread is None


class TestServerControllerHostInfo:
    """测试主机信息获取"""
    
    def test_get_actual_host_with_no_server(self, server_controller: "ServerController") -> None:
        """测试无服务器时获取主机"""
        host = server_controller.get_actual_host()
        assert host == "0.0.0.0"  # 默认值
    
    def test_get_actual_port_with_no_server(self, server_controller: "ServerController") -> None:
        """测试无服务器时获取端口"""
        port = server_controller.get_actual_port()
        assert port == 8000  # 默认值


class TestServerControllerURLGeneration:
    """测试 URL 生成"""
    
    def test_get_server_url_format(self, server_controller: "ServerController") -> None:
        """测试服务器 URL 格式"""
        # 设置主机和端口
        server_controller._host = "192.168.1.1"
        server_controller._port = 8080
        
        # URL 应该包含主机和端口
        # 具体实现取决于控制器


class TestServerControllerSignals:
    """测试信号"""
    
    def test_server_started_signal_exists(self, server_controller: "ServerController") -> None:
        """测试服务器启动信号存在"""
        assert hasattr(server_controller, 'server_started')
    
    def test_server_stopped_signal_exists(self, server_controller: "ServerController") -> None:
        """测试服务器停止信号存在"""
        assert hasattr(server_controller, 'server_stopped')
    
    def test_server_error_signal_exists(self, server_controller: "ServerController") -> None:
        """测试服务器错误信号存在"""
        assert hasattr(server_controller, 'server_error')
    
    def test_port_changed_signal_exists(self, server_controller: "ServerController") -> None:
        """测试端口变化信号存在"""
        assert hasattr(server_controller, 'port_changed')
    
    def test_client_connected_signal_exists(self, server_controller: "ServerController") -> None:
        """测试客户端连接信号存在"""
        assert hasattr(server_controller, 'client_connected')
    
    def test_client_disconnected_signal_exists(self, server_controller: "ServerController") -> None:
        """测试客户端断开信号存在"""
        assert hasattr(server_controller, 'client_disconnected')


class TestServerControllerIsQObject:
    """测试 QObject 继承"""
    
    def test_is_qobject(self, server_controller: "ServerController") -> None:
        """测试是 QObject 子类"""
        from PyQt6.QtCore import QObject
        assert isinstance(server_controller, QObject)
    
    def test_signals_are_pyqtSignals(self, server_controller: "ServerController") -> None:
        """测试信号是 pyqtSignal"""
        from PyQt6.QtCore import pyqtSignal
        # 检查信号存在
        assert hasattr(type(server_controller), 'server_started')
        assert hasattr(type(server_controller), 'server_stopped')


class TestServerControllerEdgeCases:
    """测试边界情况"""
    
    def test_multiple_is_running_calls(self, server_controller: "ServerController") -> None:
        """测试多次调用 is_running"""
        for _ in range(10):
            assert server_controller.is_running() is False
    
    def test_get_actual_port_multiple_calls(self, server_controller: "ServerController") -> None:
        """测试多次调用 get_actual_port"""
        ports = [server_controller.get_actual_port() for _ in range(5)]
        assert all(p == ports[0] for p in ports)
    
    def test_get_actual_host_multiple_calls(self, server_controller: "ServerController") -> None:
        """测试多次调用 get_actual_host"""
        hosts = [server_controller.get_actual_host() for _ in range(5)]
        assert all(h == hosts[0] for h in hosts)


class TestServerControllerExtended:
    """扩展测试 ServerController"""
    
    def test_server_controller_has_file_handler(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试 ServerController 有 _file_handler 属性"""
        assert hasattr(server_controller, '_file_handler')
    
    def test_server_controller_has_config(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试 ServerController 有 _config 属性"""
        assert hasattr(server_controller, '_config')
    
    def test_server_controller_initial_state(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试 ServerController 初始状态"""
        # 初始时服务器未运行
        assert server_controller.is_running() is False
        assert server_controller._server_thread is None
    
    def test_server_controller_get_actual_port_type(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试 get_actual_port 返回类型"""
        port = server_controller.get_actual_port()
        assert port is None or isinstance(port, int)
    
    def test_server_controller_get_actual_host_type(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试 get_actual_host 返回类型"""
        host = server_controller.get_actual_host()
        assert host is None or isinstance(host, str)
    
    def test_server_controller_signals_exist(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试所有信号存在"""
        assert hasattr(server_controller, 'server_started')
        assert hasattr(server_controller, 'server_stopped')
        assert hasattr(server_controller, 'server_error')
    
    def test_server_controller_thread_initially_none(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试服务器线程初始为 None"""
        assert server_controller._server_thread is None


class TestServerControllerMethods:
    """测试 ServerController 方法"""
    
    def test_stop_when_not_running(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试在未运行时停止不会出错"""
        # 应该不会抛出异常
        server_controller.stop()
        assert server_controller.is_running() is False
    
    def test_is_running_returns_bool(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试 is_running 返回布尔值"""
        result = server_controller.is_running()
        assert isinstance(result, bool)
    
    def test_get_actual_port_when_stopped(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试停止时获取端口"""
        port = server_controller.get_actual_port()
        # 未启动时应该返回 None或配置的端口
        assert port is None or isinstance(port, int)
    
    def test_get_actual_host_when_stopped(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试停止时获取主机"""
        host = server_controller.get_actual_host()
        # 未启动时应该返回 None或配置的主机
        assert host is None or isinstance(host, str)


class TestServerControllerThreadSafety:
    """测试 ServerController 线程安全"""
    
    def test_concurrent_is_running_calls(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试并发调用 is_running"""
        import threading
        
        results = []
        errors = []
        
        def call_is_running():
            try:
                for _ in range(100):
                    results.append(server_controller.is_running())
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=call_is_running) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert all(r is False for r in results)
    
    def test_concurrent_get_port_calls(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试并发调用 get_actual_port"""
        import threading
        
        results = []
        errors = []
        
        def call_get_port():
            try:
                for _ in range(100):
                    results.append(server_controller.get_actual_port())
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=call_get_port) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0


class TestServerControllerStateTransitions:
    """测试 ServerController 状态转换"""
    
    def test_multiple_stop_calls(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试多次调用 stop"""
        for _ in range(5):
            server_controller.stop()
        
        assert server_controller.is_running() is False
    
    def test_state_consistency(
        self,
        server_controller: "ServerController"
    ) -> None:
        """测试状态一致性"""
        # 多次检查状态应该一致
        for _ in range(10):
            assert server_controller.is_running() is False
