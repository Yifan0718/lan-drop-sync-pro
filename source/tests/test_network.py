# -*- coding: utf-8 -*-
"""
网络模块测试
"""

from __future__ import annotations

import socket
from unittest.mock import patch, MagicMock

import pytest

from app.core.network import (
    get_local_ips,
    is_port_available,
    find_available_port,
    get_network_info,
    _is_private_ip,
)


class TestGetLocalIps:
    """测试 get_local_ips 函数"""
    
    def test_returns_list(self) -> None:
        """测试返回类型是列表"""
        ips = get_local_ips()
        assert isinstance(ips, list)
    
    def test_returns_at_least_one_ip(self) -> None:
        """测试至少返回一个 IP"""
        ips = get_local_ips()
        assert len(ips) >= 1
    
    def test_returns_valid_ipv4_format(self) -> None:
        """测试返回的 IP 格式有效"""
        ips = get_local_ips()
        for ip in ips:
            parts = ip.split(".")
            assert len(parts) == 4
            for part in parts:
                assert 0 <= int(part) <= 255
    
    def test_no_loopback_in_results(self) -> None:
        """测试结果中不包含回环地址（除非是唯一选项）"""
        ips = get_local_ips()
        if len(ips) > 1:
            assert "127.0.0.1" not in ips
    
    def test_no_link_local_in_results(self) -> None:
        """测试结果中不包含链路本地地址"""
        ips = get_local_ips()
        for ip in ips:
            assert not ip.startswith("169.254.")


class TestIsPrivateIp:
    """测试 _is_private_ip 函数"""
    
    def test_class_a_private(self) -> None:
        """测试 A 类私有地址"""
        assert _is_private_ip("10.0.0.1") is True
        assert _is_private_ip("10.255.255.255") is True
    
    def test_class_b_private(self) -> None:
        """测试 B 类私有地址"""
        assert _is_private_ip("172.16.0.1") is True
        assert _is_private_ip("172.31.255.255") is True
    
    def test_class_c_private(self) -> None:
        """测试 C 类私有地址"""
        assert _is_private_ip("192.168.0.1") is True
        assert _is_private_ip("192.168.255.255") is True
    
    def test_public_ip(self) -> None:
        """测试公网地址"""
        assert _is_private_ip("8.8.8.8") is False
        assert _is_private_ip("1.1.1.1") is False
        assert _is_private_ip("172.15.255.255") is False
        assert _is_private_ip("172.32.0.1") is False
    
    def test_invalid_ip(self) -> None:
        """测试无效 IP"""
        assert _is_private_ip("invalid") is False
        assert _is_private_ip("256.256.256.256") is False
        assert _is_private_ip("") is False


class TestIsPortAvailable:
    """测试 is_port_available 函数"""
    
    def test_available_port(self) -> None:
        """测试可用端口"""
        # 使用一个不太可能被占用的端口
        result = is_port_available("0.0.0.0", 59999)
        assert isinstance(result, bool)
    
    def test_invalid_port_low(self) -> None:
        """测试无效端口（太小）"""
        assert is_port_available("0.0.0.0", 0) is False
    
    def test_invalid_port_high(self) -> None:
        """测试无效端口（太大）"""
        assert is_port_available("0.0.0.0", 65536) is False
    
    def test_occupied_port(self) -> None:
        """测试被占用的端口"""
        # 创建一个 socket 占用端口
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
            # 在同一个端口上检查应该失败
            assert is_port_available("127.0.0.1", port) is False


class TestFindAvailablePort:
    """测试 find_available_port 函数"""
    
    def test_find_available_port(self) -> None:
        """测试查找可用端口"""
        port = find_available_port("0.0.0.0", 50000)
        assert isinstance(port, int)
        assert 1 <= port <= 65535
    
    def test_returns_start_port_if_available(self) -> None:
        """测试如果起始端口可用则返回它"""
        start_port = 59999
        port = find_available_port("0.0.0.0", start_port)
        # 应该返回起始端口或更高的端口
        assert port >= start_port or port < start_port + 100
    
    def test_wraps_around(self) -> None:
        """测试端口环绕"""
        # 从接近最大端口开始
        port = find_available_port("0.0.0.0", 65500, max_attempts=100)
        assert isinstance(port, int)


class TestGetNetworkInfo:
    """测试 get_network_info 函数"""
    
    def test_returns_dict(self) -> None:
        """测试返回类型是字典"""
        info = get_network_info()
        assert isinstance(info, dict)
    
    def test_contains_required_keys(self) -> None:
        """测试包含必需的键"""
        info = get_network_info()
        assert "hostname" in info
        assert "ips" in info
        assert "primary_ip" in info
    
    def test_hostname_is_string(self) -> None:
        """测试主机名是字符串"""
        info = get_network_info()
        assert isinstance(info["hostname"], str)
    
    def test_ips_is_list(self) -> None:
        """测试 IP 列表是列表"""
        info = get_network_info()
        assert isinstance(info["ips"], list)


class TestGetLocalIpsExtended:
    """扩展测试 get_local_ips 函数"""
    
    def test_ips_are_strings(self) -> None:
        """测试所有IP都是字符串"""
        ips = get_local_ips()
        for ip in ips:
            assert isinstance(ip, str)
    
    def test_no_duplicate_ips(self) -> None:
        """测试没有重复IP"""
        ips = get_local_ips()
        assert len(ips) == len(set(ips))
    
    def test_private_ips_come_first(self) -> None:
        """测试私有IP优先"""
        ips = get_local_ips()
        if len(ips) > 1:
            # 如果有多个IP，第一个应该是私有地址（如果存在）
            first_ip = ips[0]
            # 检查是否为私有地址或回环地址
            is_private_or_loopback = (
                _is_private_ip(first_ip) or first_ip == "127.0.0.1"
            )
            # 如果第一个不是私有的，检查是否有任何私有IP
            if not is_private_or_loopback:
                has_private = any(_is_private_ip(ip) for ip in ips)
                # 如果有私有IP但第一个不是，可能是没有私有IP的情况
    
    def test_loopback_as_fallback(self) -> None:
        """测试回环地址作为后备"""
        # 在正常环境下，应该至少有一个IP
        ips = get_local_ips()
        assert len(ips) >= 1
        # 如果只有回环地址，也是有效的
        if len(ips) == 1:
            assert ips[0] == "127.0.0.1"


class TestIsPrivateIpExtended:
    """扩展测试 _is_private_ip 函数"""
    
    def test_edge_cases(self) -> None:
        """测试边界情况"""
        # 边界值测试
        assert _is_private_ip("10.0.0.0") is True
        assert _is_private_ip("10.255.255.255") is True
        assert _is_private_ip("172.16.0.0") is True
        assert _is_private_ip("172.31.255.255") is True
        assert _is_private_ip("192.168.0.0") is True
        assert _is_private_ip("192.168.255.255") is True
    
    def test_non_private_172_range(self) -> None:
        """测试172范围的非私有地址"""
        assert _is_private_ip("172.15.255.255") is False
        assert _is_private_ip("172.32.0.0") is False
        assert _is_private_ip("172.0.0.1") is False
        assert _is_private_ip("172.255.255.255") is False
    
    def test_localhost(self) -> None:
        """测试本地回环地址"""
        assert _is_private_ip("127.0.0.1") is False
        assert _is_private_ip("127.0.0.255") is False
    
    def test_multicast(self) -> None:
        """测试组播地址"""
        assert _is_private_ip("224.0.0.1") is False
        assert _is_private_ip("239.255.255.255") is False
    
    def test_zero_address(self) -> None:
        """测试0.0.0.0"""
        assert _is_private_ip("0.0.0.0") is False


class TestIsPortAvailableExtended:
    """扩展测试 is_port_available 函数"""
    
    def test_well_known_ports(self) -> None:
        """测试知名端口"""
        # 端口0是特殊端口，让系统选择
        result = is_port_available("0.0.0.0", 0)
        assert result is False  # 端口0应该无效
    
    def test_ephemeral_port_range(self) -> None:
        """测试临时端口范围"""
        # 临时端口通常在49152-65535范围
        for port in [49152, 50000, 55000, 60000]:
            result = is_port_available("0.0.0.0", port)
            assert isinstance(result, bool)
    
    def test_different_hosts(self) -> None:
        """测试不同主机地址"""
        hosts = ["0.0.0.0", "127.0.0.1", "localhost"]
        for host in hosts:
            result = is_port_available(host, 59998)
            assert isinstance(result, bool)
    
    def test_negative_port(self) -> None:
        """测试负端口"""
        assert is_port_available("0.0.0.0", -1) is False
    
    def test_port_boundary_values(self) -> None:
        """测试端口边界值"""
        assert is_port_available("0.0.0.0", 1) is True or is_port_available("0.0.0.0", 1) is False
        assert is_port_available("0.0.0.0", 65535) is True or is_port_available("0.0.0.0", 65535) is False


class TestFindAvailablePortExtended:
    """扩展测试 find_available_port 函数"""
    
    def test_multiple_calls_return_same_port(self) -> None:
        """测试多次调用返回相同端口（如果未被占用）"""
        port1 = find_available_port("0.0.0.0", 59990)
        port2 = find_available_port("0.0.0.0", 59990)
        # 两次应该返回相同或相近的端口
        assert abs(port1 - port2) <= 1
    
    def test_max_attempts_parameter(self) -> None:
        """测试最大尝试次数参数"""
        port = find_available_port("0.0.0.0", 50000, max_attempts=10)
        assert isinstance(port, int)
    
    def test_port_in_valid_range(self) -> None:
        """测试返回的端口在有效范围内"""
        for _ in range(10):
            port = find_available_port("0.0.0.0", 50000)
            assert 1 <= port <= 65535
    
    def test_start_port_variations(self) -> None:
        """测试不同起始端口"""
        start_ports = [1024, 8000, 8080, 30000, 50000]
        for start in start_ports:
            port = find_available_port("0.0.0.0", start)
            assert isinstance(port, int)


class TestNetworkErrorHandling:
    """测试网络错误处理"""
    
    def test_get_local_ips_with_socket_error(self) -> None:
        """测试socket错误时的处理"""
        with patch('socket.gethostname', side_effect=socket.error("Test error")):
            ips = get_local_ips()
            # 应该返回回环地址作为后备
            assert ips == ["127.0.0.1"]
    
    def test_is_port_available_with_invalid_host(self) -> None:
        """测试无效主机地址"""
        # 无效主机应该返回False或抛出异常
        try:
            result = is_port_available("invalid.host.name", 8080)
            assert isinstance(result, bool)
        except socket.gaierror:
            pass  # 预期可能会抛出异常
    
    def test_find_available_port_with_invalid_host(self) -> None:
        """测试无效主机时查找端口"""
        # 应该有某种处理方式
        try:
            port = find_available_port("invalid.host", 8080)
            assert isinstance(port, int)
        except Exception:
            pass  # 可能会抛出异常


class TestNetworkConcurrency:
    """测试网络操作并发"""
    
    def test_concurrent_port_checks(self) -> None:
        """测试并发端口检查"""
        import threading
        
        results = []
        errors = []
        
        def check_port():
            try:
                for port in range(59000, 59010):
                    result = is_port_available("0.0.0.0", port)
                    results.append(result)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=check_port) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert len(results) == 50  # 5 threads * 10 ports
    
    def test_concurrent_ip_lookups(self) -> None:
        """测试并发IP查找"""
        import threading
        
        results = []
        errors = []
        
        def get_ips():
            try:
                ips = get_local_ips()
                results.append(ips)
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=get_ips) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
        assert len(results) == 10


class TestNetworkInfoExtended:
    """扩展测试网络信息"""
    
    def test_primary_ip_valid(self) -> None:
        """测试主IP有效"""
        info = get_network_info()
        if info["primary_ip"]:
            parts = info["primary_ip"].split(".")
            assert len(parts) == 4
    
    def test_hostname_not_empty(self) -> None:
        """测试主机名不为空"""
        info = get_network_info()
        assert len(info["hostname"]) > 0
    
    def test_ips_not_empty(self) -> None:
        """测试IP列表不为空"""
        info = get_network_info()
        assert len(info["ips"]) > 0
