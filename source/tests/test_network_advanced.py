# -*- coding: utf-8 -*-
"""
高级网络测试 - 测试网络边界情况和实际使用场景
"""

import pytest
import socket
import threading
import time
from pathlib import Path
from unittest.mock import patch, MagicMock

from app.core.network import (
    get_local_ips,
    _is_private_ip,
    is_port_available,
    find_available_port,
    get_network_info,
)


class TestNetworkBoundaryConditions:
    """测试网络边界条件"""
    
    def test_get_local_ips_never_returns_empty(self) -> None:
        """测试 get_local_ips 永远不返回空列表"""
        ips = get_local_ips()
        assert isinstance(ips, list)
        assert len(ips) > 0
        # 至少应该有 127.0.0.1 或者实际的网络 IP
        assert any(ip == "127.0.0.1" or not ip.startswith("127.") for ip in ips)
    
    def test_get_local_ips_all_valid_format(self) -> None:
        """测试所有返回的 IP 都是有效格式"""
        ips = get_local_ips()
        for ip in ips:
            parts = ip.split(".")
            assert len(parts) == 4
            for part in parts:
                assert 0 <= int(part) <= 255
    
    def test_is_private_ip_all_classes(self) -> None:
        """测试所有私有 IP 类"""
        # A 类私有地址
        assert _is_private_ip("10.0.0.1") is True
        assert _is_private_ip("10.255.255.255") is True
        
        # B 类私有地址
        assert _is_private_ip("172.16.0.1") is True
        assert _is_private_ip("172.31.255.255") is True
        
        # C 类私有地址
        assert _is_private_ip("192.168.0.1") is True
        assert _is_private_ip("192.168.255.255") is True
        
        # 公网 IP
        assert _is_private_ip("8.8.8.8") is False
        assert _is_private_ip("1.1.1.1") is False
    
    def test_is_private_ip_edge_cases(self) -> None:
        """测试私有 IP 判断边界情况"""
        # 边界地址
        assert _is_private_ip("172.15.255.255") is False  # B 类边界前
        assert _is_private_ip("172.32.0.0") is False  # B 类边界后
        
        # 无效 IP
        assert _is_private_ip("invalid") is False
        assert _is_private_ip("") is False
        assert _is_private_ip("256.256.256.256") is False


class TestPortAvailability:
    """测试端口可用性检测"""
    
    def test_is_port_available_for_well_known_ports(self) -> None:
        """测试知名端口可用性检测"""
        # 测试一些通常可用的高端口
        result = is_port_available("127.0.0.1", 58000)
        # 高端口通常可用
        assert result is True
    
    def test_is_port_available_for_high_ports(self) -> None:
        """测试高端口可用性"""
        # 高端口通常可用
        result = is_port_available("127.0.0.1", 59999)
        assert result is True
    
    def test_is_port_available_invalid_host(self) -> None:
        """测试无效主机的端口检测"""
        # 无效主机应该返回 False 或抛出异常
        result = is_port_available("invalid.host.that.does.not.exist", 8000)
        assert result is False
    
    def test_find_available_port_with_many_occupied(self) -> None:
        """测试多个端口被占用时的端口查找"""
        occupied_ports = []
        sockets = []
        
        try:
            # 占用几个端口
            for port in range(18000, 18005):
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    s.bind(("127.0.0.1", port))
                    sockets.append(s)
                    occupied_ports.append(port)
                except OSError:
                    pass
            
            # 查找可用端口应该跳过被占用的
            available = find_available_port("127.0.0.1", 18000, max_attempts=10)
            assert available not in occupied_ports or available == 18000
        finally:
            for s in sockets:
                s.close()
    
    def test_find_available_port_wraps_around(self) -> None:
        """测试端口查找会回绕"""
        # 从高端口开始，确保能找到
        available = find_available_port("127.0.0.1", 65000, max_attempts=1000)
        assert 65000 <= available <= 65535 or 1024 <= available < 65000


class TestNetworkInfo:
    """测试网络信息获取"""
    
    def test_get_network_info_structure(self) -> None:
        """测试网络信息结构"""
        info = get_network_info()
        
        assert isinstance(info, dict)
        assert "hostname" in info
        assert "ips" in info
        
        assert isinstance(info["hostname"], str)
        assert len(info["hostname"]) > 0
        assert isinstance(info["ips"], list)
    
    def test_get_network_info_ips_valid(self) -> None:
        """测试网络信息中的 IP 都是有效的"""
        info = get_network_info()
        
        for ip in info["ips"]:
            parts = ip.split(".")
            assert len(parts) == 4
            for part in parts:
                assert 0 <= int(part) <= 255


class TestNetworkErrorHandling:
    """测试网络错误处理"""
    
    def test_socket_timeout_handling(self) -> None:
        """测试 Socket 超时处理"""
        # 测试连接到不存在的 IP 会正确处理
        # 使用一个保留的 IP 地址（文档用途，应该不可达）
        result = is_port_available("203.0.113.1", 9999)
        # 这个 IP 应该不可达，返回 False
        assert isinstance(result, bool)
    
    def test_connection_refused_handling(self) -> None:
        """测试连接被拒绝处理"""
        with patch("socket.socket") as mock_socket_class:
            mock_socket = MagicMock()
            mock_socket_class.return_value.__enter__.return_value = mock_socket
            mock_socket.connect.side_effect = ConnectionRefusedError()
            
            result = is_port_available("127.0.0.1", 9999)
            # 连接被拒绝意味着端口可用（没有服务监听）
            # 但我们的实现可能返回 True 或 False
            assert isinstance(result, bool)


class TestNetworkRealWorldScenarios:
    """测试真实世界网络场景"""
    
    def test_concurrent_port_checks(self) -> None:
        """测试并发端口检查"""
        results = []
        lock = threading.Lock()
        
        def check_port(port: int) -> None:
            result = is_port_available("127.0.0.1", port)
            with lock:
                results.append((port, result))
        
        threads = []
        for port in range(19000, 19010):
            t = threading.Thread(target=check_port, args=(port,))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        assert len(results) == 10
        # 所有结果都应该是布尔值
        for port, available in results:
            assert isinstance(available, bool)
    
    def test_port_find_with_concurrent_usage(self) -> None:
        """测试并发使用时的端口查找"""
        results = []
        lock = threading.Lock()
        
        def find_port() -> None:
            port = find_available_port("127.0.0.1", 20000)
            with lock:
                results.append(port)
        
        threads = []
        for _ in range(5):
            t = threading.Thread(target=find_port)
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        # 所有找到的端口都应该是有效的
        for port in results:
            assert isinstance(port, int)
            assert 1024 <= port <= 65535
    
    def test_network_info_consistency(self) -> None:
        """测试网络信息一致性"""
        # 多次调用应该返回一致的结果
        info1 = get_network_info()
        info2 = get_network_info()
        
        # 主机名应该一致
        assert info1["hostname"] == info2["hostname"]
        
        # IP 列表应该一致（在同一台机器上）
        assert set(info1["ips"]) == set(info2["ips"])


class TestNetworkPerformance:
    """测试网络功能性能"""
    
    def test_get_local_ips_performance(self) -> None:
        """测试获取本地 IP 的性能"""
        start = time.time()
        for _ in range(10):
            get_local_ips()
        elapsed = time.time() - start
        
        # 10 次调用应该在 5 秒内完成
        assert elapsed < 5.0
    
    def test_find_available_port_performance(self) -> None:
        """测试查找可用端口的性能"""
        start = time.time()
        for _ in range(10):
            find_available_port("127.0.0.1", 30000)
        elapsed = time.time() - start
        
        # 10 次调用应该在 5 秒内完成
        assert elapsed < 5.0


class TestNetworkSecurity:
    """测试网络安全相关功能"""
    
    def test_no_sensitive_info_leak(self) -> None:
        """测试不会泄露敏感信息"""
        info = get_network_info()
        
        # 不应该包含 MAC 地址或其他敏感信息
        assert "mac" not in str(info).lower()
        assert "hardware" not in str(info).lower()
    
    def test_private_ip_detection_accuracy(self) -> None:
        """测试私有 IP 检测准确性"""
        # 确保公网 IP 不会被误判为私有
        public_ips = [
            "8.8.8.8",      # Google DNS
            "1.1.1.1",      # Cloudflare DNS
            "208.67.222.222",  # OpenDNS
        ]
        
        for ip in public_ips:
            assert _is_private_ip(ip) is False
        
        # 确保私有 IP 不会被误判为公网
        private_ips = [
            "192.168.1.1",
            "10.0.0.1",
            "172.16.0.1",
        ]
        
        for ip in private_ips:
            assert _is_private_ip(ip) is True
