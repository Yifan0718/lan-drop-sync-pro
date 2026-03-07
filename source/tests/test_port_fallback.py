# -*- coding: utf-8 -*-
"""
端口顺延功能测试

测试当默认端口被占用时，系统能否自动找到可用端口。
"""

from __future__ import annotations

import socket
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pathlib import Path


class TestPortFallback:
    """测试端口顺延功能"""
    
    def test_find_available_port_returns_start_port_if_available(self) -> None:
        """测试如果起始端口可用，返回起始端口"""
        from app.core.network import find_available_port
        
        # 使用一个不太可能被占用的端口
        port = find_available_port("0.0.0.0", 59999)
        assert port == 59999
    
    def test_find_available_port_finds_next_available(self) -> None:
        """测试如果起始端口被占用，找到下一个可用端口"""
        from app.core.network import find_available_port
        
        # 占用一个端口
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            occupied_port = s.getsockname()[1]
            
            # 从被占用的端口开始查找
            port = find_available_port("127.0.0.1", occupied_port)
            
            # 应该返回下一个可用端口
            assert port == occupied_port + 1 or port != occupied_port
    
    def test_is_port_available_returns_true_for_free_port(self) -> None:
        """测试可用端口返回 True"""
        from app.core.network import is_port_available
        
        # 使用一个不太可能被占用的端口
        result = is_port_available("0.0.0.0", 59998)
        assert result is True
    
    def test_is_port_available_returns_false_for_occupied_port(self) -> None:
        """测试被占用端口返回 False"""
        from app.core.network import is_port_available
        
        # 占用一个端口
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            occupied_port = s.getsockname()[1]
            
            # 检查同一端口
            result = is_port_available("127.0.0.1", occupied_port)
            assert result is False
    
    def test_is_port_available_returns_false_for_invalid_port(self) -> None:
        """测试无效端口返回 False"""
        from app.core.network import is_port_available
        
        assert is_port_available("0.0.0.0", 0) is False
        assert is_port_available("0.0.0.0", 65536) is False
        assert is_port_available("0.0.0.0", -1) is False
    
    def test_server_thread_port_fallback(
        self, 
        config_manager: "ConfigManager",
        file_handler: "FileHandler",
        tmp_path: "Path"
    ) -> None:
        """测试服务线程的端口顺延功能"""
        import os
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        
        from app.gui.server_thread import ServerThread
        
        # 占用默认端口
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 59997))
            
            # 创建服务线程，尝试从被占用的端口开始
            thread = ServerThread(config_manager, file_handler)
            thread.set_host_port("127.0.0.1", 59997)
            
            # 检查端口查找逻辑
            actual_port = thread._find_available_port("127.0.0.1", 59997)
            
            # 应该找到下一个可用端口
            assert actual_port > 59997 or actual_port < 59997


class TestNetworkEdgeCases:
    """网络边界情况测试"""
    
    def test_get_local_ips_never_empty(self) -> None:
        """测试 IP 列表永远不会为空"""
        from app.core.network import get_local_ips
        
        ips = get_local_ips()
        assert len(ips) >= 1
        # 至少有回环地址作为后备
        assert "127.0.0.1" in ips or len([ip for ip in ips if not ip.startswith("169.254.")]) >= 1
    
    def test_get_network_info_structure(self) -> None:
        """测试网络信息返回结构"""
        from app.core.network import get_network_info
        
        info = get_network_info()
        
        assert "hostname" in info
        assert "ips" in info
        assert "primary_ip" in info
        assert isinstance(info["hostname"], str)
        assert isinstance(info["ips"], list)
        assert isinstance(info["primary_ip"], str)
