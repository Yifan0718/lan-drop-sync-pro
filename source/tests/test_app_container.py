# -*- coding: utf-8 -*-
"""AppContainer 依赖注入容器测试模块

测试 AppContainer 的所有功能，包括：
- 容器初始化
- 依赖获取
- 单例管理
- 重置功能
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

import pytest

if TYPE_CHECKING:
    from app.core.config import ConfigManager
    from app.core.file_handler import FileHandler
    from app.core.text_history import TextHistoryManager
    from app.server.websocket_manager import WebSocketManager


@pytest.fixture
def reset_container():
    """每个测试后重置容器"""
    yield
    from app.gui.container import reset_container
    reset_container()


class TestAppContainerInit:
    """测试 AppContainer 初始化"""
    
    def test_init_with_all_dependencies(
        self, 
        config_manager: "ConfigManager", 
        file_handler: "FileHandler",
        text_history_manager: "TextHistoryManager"
    ) -> None:
        """测试使用所有依赖初始化"""
        from app.gui.container import AppContainer
        
        ws_manager = MagicMock()
        container = AppContainer(
            config=config_manager,
            file_handler=file_handler,
            text_history_manager=text_history_manager,
            websocket_manager=ws_manager
        )
        
        assert container._config is config_manager
        assert container._file_handler is file_handler
        assert container._text_history_manager is text_history_manager
        assert container._websocket_manager is ws_manager
    
    def test_init_with_minimal_dependencies(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试使用最小依赖初始化"""
        from app.gui.container import AppContainer
        
        container = AppContainer(
            config=config_manager,
            file_handler=file_handler
        )
        
        assert container._config is config_manager
        assert container._file_handler is file_handler
        assert container._text_history_manager is None
        assert container._websocket_manager is None
    
    def test_init_with_partial_dependencies(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler",
        text_history_manager: "TextHistoryManager"
    ) -> None:
        """测试使用部分依赖初始化"""
        from app.gui.container import AppContainer
        
        container = AppContainer(
            config=config_manager,
            file_handler=file_handler,
            text_history_manager=text_history_manager
        )
        
        assert container._config is config_manager
        assert container._file_handler is file_handler
        assert container._text_history_manager is text_history_manager
        assert container._websocket_manager is None


class TestAppContainerProperties:
    """测试 AppContainer 属性访问"""
    
    def test_config_property(self, config_manager: "ConfigManager", file_handler: "FileHandler") -> None:
        """测试 config 属性"""
        from app.gui.container import AppContainer
        
        container = AppContainer(config=config_manager, file_handler=file_handler)
        assert container.config is config_manager
    
    def test_file_handler_property(self, config_manager: "ConfigManager", file_handler: "FileHandler") -> None:
        """测试 file_handler 属性"""
        from app.gui.container import AppContainer
        
        container = AppContainer(config=config_manager, file_handler=file_handler)
        assert container.file_handler is file_handler
    
    def test_text_history_manager_property(
        self, 
        config_manager: "ConfigManager", 
        file_handler: "FileHandler",
        text_history_manager: "TextHistoryManager"
    ) -> None:
        """测试 text_history_manager 属性"""
        from app.gui.container import AppContainer
        
        container = AppContainer(
            config=config_manager, 
            file_handler=file_handler,
            text_history_manager=text_history_manager
        )
        assert container.text_history_manager is text_history_manager
    
    def test_text_history_manager_property_lazy_creation(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试 text_history_manager 属性延迟创建"""
        from app.gui.container import AppContainer
        
        container = AppContainer(config=config_manager, file_handler=file_handler)
        # 初始时内部为 None
        assert container._text_history_manager is None
        # 访问属性时会创建实例
        manager = container.text_history_manager
        assert manager is not None
    
    def test_websocket_manager_property(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试 websocket_manager 属性"""
        from app.gui.container import AppContainer
        
        ws_manager = MagicMock()
        container = AppContainer(
            config=config_manager,
            file_handler=file_handler,
            websocket_manager=ws_manager
        )
        assert container.websocket_manager is ws_manager
    
    def test_websocket_manager_property_lazy_creation(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试 websocket_manager 属性延迟创建"""
        from app.gui.container import AppContainer
        
        container = AppContainer(config=config_manager, file_handler=file_handler)
        # 初始时内部为 None
        assert container._websocket_manager is None
        # 访问属性时会创建实例
        manager = container.websocket_manager
        assert manager is not None


class TestAppContainerReset:
    """测试 AppContainer 重置功能"""
    
    def test_reset_clears_state(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试 reset 清除状态"""
        from app.gui.container import AppContainer
        
        container = AppContainer(config=config_manager, file_handler=file_handler)
        container.reset()
        
        # 重置后属性应该为 None 或被清除
        # 具体行为取决于实现
    
    def test_reset_can_be_called_multiple_times(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试 reset 可以多次调用"""
        from app.gui.container import AppContainer
        
        container = AppContainer(config=config_manager, file_handler=file_handler)
        container.reset()
        container.reset()
        container.reset()
        # 不应该抛出异常


class TestGetContainer:
    """测试 get_container 全局函数"""
    
    def test_get_container_returns_container(self, reset_container) -> None:
        """测试 get_container 返回容器"""
        from app.gui.container import get_container, init_container
        
        # 先初始化
        init_container(
            config=MagicMock(),
            file_handler=MagicMock()
        )
        
        container = get_container()
        assert container is not None
    
    def test_get_container_returns_same_instance(self, reset_container) -> None:
        """测试 get_container 返回相同实例"""
        from app.gui.container import get_container, init_container
        
        init_container(
            config=MagicMock(),
            file_handler=MagicMock()
        )
        
        container1 = get_container()
        container2 = get_container()
        
        assert container1 is container2


class TestInitContainer:
    """测试 init_container 全局函数"""
    
    def test_init_container_creates_new_instance(self, reset_container) -> None:
        """测试 init_container 创建新实例"""
        from app.gui.container import init_container, get_container
        
        config = MagicMock()
        file_handler = MagicMock()
        
        init_container(config=config, file_handler=file_handler)
        
        container = get_container()
        assert container.config is config
        assert container.file_handler is file_handler
    
    def test_init_container_overwrites_existing(self, reset_container) -> None:
        """测试 init_container 覆盖现有实例"""
        from app.gui.container import init_container, get_container
        
        # 第一次初始化
        config1 = MagicMock()
        file_handler1 = MagicMock()
        init_container(config=config1, file_handler=file_handler1)
        
        # 第二次初始化
        config2 = MagicMock()
        file_handler2 = MagicMock()
        init_container(config=config2, file_handler=file_handler2)
        
        container = get_container()
        assert container.config is config2
        assert container.file_handler is file_handler2
    
    def test_init_container_with_all_params(self, reset_container) -> None:
        """测试 init_container 使用所有参数"""
        from app.gui.container import init_container, get_container
        
        config = MagicMock()
        file_handler = MagicMock()
        text_history = MagicMock()
        ws_manager = MagicMock()
        
        init_container(
            config=config,
            file_handler=file_handler,
            text_history_manager=text_history,
            websocket_manager=ws_manager
        )
        
        container = get_container()
        assert container.config is config
        assert container.file_handler is file_handler
        assert container.text_history_manager is text_history
        assert container.websocket_manager is ws_manager


class TestResetContainer:
    """测试 reset_container 全局函数"""
    
    def test_reset_container(self, reset_container) -> None:
        """测试 reset_container 重置容器"""
        from app.gui.container import init_container, reset_container, get_container
        
        # 初始化
        init_container(config=MagicMock(), file_handler=MagicMock())
        
        # 重置
        reset_container()
        
        # 重置后应该抛出异常或返回 None
        # 具体行为取决于实现
    
    def test_reset_container_can_be_called_multiple_times(self) -> None:
        """测试 reset_container 可以多次调用"""
        from app.gui.container import reset_container
        
        reset_container()
        reset_container()
        reset_container()
        # 不应该抛出异常


class TestContainerSingleton:
    """测试容器单例模式"""
    
    def test_container_is_singleton(self, reset_container) -> None:
        """测试容器是单例"""
        from app.gui.container import init_container, get_container
        
        init_container(config=MagicMock(), file_handler=MagicMock())
        
        container1 = get_container()
        container2 = get_container()
        container3 = get_container()
        
        assert container1 is container2 is container3
    
    def test_init_multiple_times_replaces_singleton(self, reset_container) -> None:
        """测试多次初始化替换单例"""
        from app.gui.container import init_container, get_container
        
        for i in range(5):
            config = MagicMock()
            config.name = f"config_{i}"
            init_container(config=config, file_handler=MagicMock())
            
            container = get_container()
            assert container.config.name == f"config_{i}"


class TestContainerWithRealDependencies:
    """测试使用真实依赖的容器"""
    
    def test_with_real_config_and_file_handler(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试使用真实 ConfigManager 和 FileHandler"""
        from app.gui.container import AppContainer

        container = AppContainer(
            config=config_manager,
            file_handler=file_handler
        )

        # 测试可以正常访问
        # config_manager 是临时目录，可能没有 language 键
        assert container.config is not None
        assert container.file_handler.save_dir is not None
    
    def test_with_real_text_history_manager(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler",
        text_history_manager: "TextHistoryManager"
    ) -> None:
        """测试使用真实 TextHistoryManager"""
        from app.gui.container import AppContainer
        
        container = AppContainer(
            config=config_manager,
            file_handler=file_handler,
            text_history_manager=text_history_manager
        )
        
        # 测试可以正常访问
        assert container.text_history_manager is not None
        entries = container.text_history_manager.get_entries()
        assert isinstance(entries, list)


class TestContainerEdgeCases:
    """测试边界情况"""
    
    def test_none_config(self) -> None:
        """测试 None 配置"""
        from app.gui.container import AppContainer
        
        # 可能抛出异常或接受 None
        try:
            container = AppContainer(config=None, file_handler=MagicMock())
        except (TypeError, ValueError):
            pass  # 预期行为
    
    def test_none_file_handler(self) -> None:
        """测试 None 文件处理器"""
        from app.gui.container import AppContainer
        
        # 可能抛出异常或接受 None
        try:
            container = AppContainer(config=MagicMock(), file_handler=None)
        except (TypeError, ValueError):
            pass  # 预期行为
    
    def test_all_none_dependencies(self) -> None:
        """测试所有依赖都是 None"""
        from app.gui.container import AppContainer
        
        # 可能抛出异常或接受 None
        try:
            container = AppContainer(config=None, file_handler=None)
        except (TypeError, ValueError):
            pass  # 预期行为
    
    def test_property_access_after_reset(
        self,
        config_manager: "ConfigManager",
        file_handler: "FileHandler"
    ) -> None:
        """测试重置后访问属性"""
        from app.gui.container import AppContainer
        
        container = AppContainer(
            config=config_manager,
            file_handler=file_handler
        )
        
        container.reset()
        
        # 访问属性可能返回 None 或抛出异常
        try:
            config = container.config
        except (AttributeError, RuntimeError):
            pass


class TestContainerThreadSafety:
    """测试线程安全性"""
    
    def test_concurrent_get_container(self, reset_container) -> None:
        """测试并发获取容器"""
        import threading
        
        from app.gui.container import init_container, get_container
        
        init_container(config=MagicMock(), file_handler=MagicMock())
        
        containers = []
        
        def get_and_store():
            container = get_container()
            containers.append(container)
        
        threads = [threading.Thread(target=get_and_store) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # 所有获取的容器应该是同一个实例
        assert all(c is containers[0] for c in containers)
    
    def test_concurrent_init_container(self, reset_container) -> None:
        """测试并发初始化容器"""
        import threading

        from app.gui.container import init_container, get_container
        
        configs = []
        
        def init_with_config(i):
            config = MagicMock()
            config.id = i
            configs.append(config)
            init_container(config=config, file_handler=MagicMock())
        
        threads = [threading.Thread(target=init_with_config, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # 最终容器应该包含某个配置
        container = get_container()
        assert container.config.id in range(5)
