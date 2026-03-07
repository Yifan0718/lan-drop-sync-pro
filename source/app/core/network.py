# -*- coding: utf-8 -*-
"""
网络工具模块 - 提供IP地址获取和端口检测功能
"""

from __future__ import annotations

import logging
import socket
from typing import Final

logger = logging.getLogger(__name__)

# 端口扫描范围限制
MAX_PORT_ATTEMPTS: Final[int] = 100
MIN_PORT: Final[int] = 1
MAX_PORT: Final[int] = 65535


def get_local_ips() -> list[str]:
    """
    获取本机所有可用的 IPv4 地址
    
    返回所有非回环、非链路本地的 IPv4 地址，按优先级排序：
    1. 私有网络地址（192.168.x.x, 10.x.x.x, 172.16-31.x.x）
    2. 其他地址
    
    Returns:
        IPv4 地址列表，如果无法获取则返回 ['127.0.0.1']
    """
    ips: list[str] = []
    preferred_ips: list[str] = []  # 私有网络地址优先
    
    try:
        # 获取主机名
        hostname = socket.gethostname()
        logger.debug(f"主机名: {hostname}")
        
        # 方法1: 通过 getaddrinfo 获取所有地址
        try:
            addr_infos = socket.getaddrinfo(hostname, None, socket.AF_INET)
            for addr_info in addr_infos:
                ip = str(addr_info[4][0])  # 确保是字符串类型
                if ip and ip != "127.0.0.1" and not ip.startswith("169.254."):
                    if _is_private_ip(ip):
                        preferred_ips.append(ip)
                    else:
                        ips.append(ip)
        except socket.gaierror:
            logger.debug("getaddrinfo 无法解析主机名")
        
        # 方法2: 通过 UDP socket 获取（更可靠）
        try:
            # 创建 UDP socket 连接外部地址（不会真正发送数据）
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                # 使用 Google DNS 服务器地址作为目标
                s.connect(("8.8.8.8", 80))
                primary_ip = s.getsockname()[0]
                if primary_ip and primary_ip != "127.0.0.1":
                    if primary_ip not in preferred_ips and primary_ip not in ips:
                        if _is_private_ip(primary_ip):
                            preferred_ips.append(primary_ip)
                        else:
                            ips.append(primary_ip)
        except OSError:
            logger.debug("UDP socket 方法获取 IP 失败")
        
        # 方法3: 遍历所有网络接口
        try:
            # 获取所有网络接口的地址
            hostname_aliases = socket.gethostbyname_ex(hostname)[2]
            for ip in hostname_aliases:
                if ip and ip != "127.0.0.1" and not ip.startswith("169.254."):
                    if ip not in preferred_ips and ip not in ips:
                        if _is_private_ip(ip):
                            preferred_ips.append(ip)
                        else:
                            ips.append(ip)
        except socket.gaierror:
            pass
        
        # 合并结果，私有地址优先
        result = preferred_ips + ips
        
        # 去重并保持顺序
        seen = set()
        unique_result = []
        for ip in result:
            if ip not in seen:
                seen.add(ip)
                unique_result.append(ip)
        
        if unique_result:
            logger.info(f"检测到 {len(unique_result)} 个可用 IP 地址: {unique_result}")
            return unique_result
        
    except Exception as e:
        logger.error(f"获取本机 IP 地址失败: {e}")
    
    # 回退到回环地址
    logger.warning("无法获取本机 IP，将使用 127.0.0.1")
    return ["127.0.0.1"]


def _is_private_ip(ip: str) -> bool:
    """
    检查是否为私有网络 IP 地址
    
    Args:
        ip: IPv4 地址字符串
        
    Returns:
        如果是私有地址返回 True
    """
    try:
        parts = [int(p) for p in ip.split(".")]
        if len(parts) != 4:
            return False
        
        # 10.0.0.0/8
        if parts[0] == 10:
            return True
        # 172.16.0.0/12
        if parts[0] == 172 and 16 <= parts[1] <= 31:
            return True
        # 192.168.0.0/16
        if parts[0] == 192 and parts[1] == 168:
            return True
        
        return False
    except (ValueError, IndexError):
        return False


def is_port_available(host: str, port: int) -> bool:
    """
    检查指定端口是否可用（未被占用）
    
    Args:
        host: 绑定的主机地址
        port: 端口号
        
    Returns:
        如果端口可用返回 True
    """
    if not (MIN_PORT <= port <= MAX_PORT):
        return False
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            # 尝试绑定端口
            s.bind((host, port))
            # 绑定成功，端口可用
            return True
    except OSError:
        # 端口被占用或绑定失败
        return False


def find_available_port(
    host: str, 
    start_port: int, 
    max_attempts: int = MAX_PORT_ATTEMPTS
) -> int:
    """
    从起始端口开始寻找可用端口
    
    如果起始端口可用则返回它，否则递增尝试后续端口。
    
    Args:
        host: 绑定的主机地址
        start_port: 起始端口号
        max_attempts: 最大尝试次数
        
    Returns:
        可用的端口号
        
    Raises:
        RuntimeError: 如果在指定范围内找不到可用端口
    """
    # 确保起始端口在有效范围内
    port = max(MIN_PORT, min(start_port, MAX_PORT))
    attempts = 0
    
    while attempts < max_attempts:
        if port > MAX_PORT:
            # 超出最大端口，从最小端口重新开始
            port = MIN_PORT
        
        if is_port_available(host, port):
            logger.info(f"找到可用端口: {port}")
            return port
        
        port += 1
        attempts += 1
    
    raise RuntimeError(
        f"无法在 {start_port}-{start_port + max_attempts - 1} 范围内找到可用端口"
    )


def get_network_info() -> dict[str, any]:
    """
    获取网络信息摘要
    
    Returns:
        包含网络信息的字典
    """
    ips = get_local_ips()
    return {
        "hostname": socket.gethostname(),
        "ips": ips,
        "primary_ip": ips[0] if ips else "127.0.0.1",
    }
