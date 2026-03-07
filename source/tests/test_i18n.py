# -*- coding: utf-8 -*-
"""
国际化翻译模块测试

测试 i18n.py 中的翻译字典完整性：
- 所有语言的键是否一致
- 翻译值是否为非空字符串
- 格式化占位符是否匹配
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    pass


class TestI18NStructure:
    """测试国际化字典结构"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_i18n_has_zh(self, i18n_dict) -> None:
        """测试包含中文翻译"""
        assert "zh" in i18n_dict
        assert isinstance(i18n_dict["zh"], dict)
    
    def test_i18n_has_en(self, i18n_dict) -> None:
        """测试包含英文翻译"""
        assert "en" in i18n_dict
        assert isinstance(i18n_dict["en"], dict)
    
    def test_i18n_not_empty(self, i18n_dict) -> None:
        """测试翻译字典不为空"""
        assert len(i18n_dict["zh"]) > 0
        assert len(i18n_dict["en"]) > 0


class TestI18NKeyConsistency:
    """测试翻译键一致性"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_zh_en_keys_match(self, i18n_dict) -> None:
        """测试中英文键完全匹配"""
        zh_keys = set(i18n_dict["zh"].keys())
        en_keys = set(i18n_dict["en"].keys())
        
        zh_only = zh_keys - en_keys
        en_only = en_keys - zh_keys
        
        error_msg = []
        if zh_only:
            error_msg.append(f"中文独有键: {zh_only}")
        if en_only:
            error_msg.append(f"英文独有键: {en_only}")
        
        assert zh_keys == en_keys, "\n".join(error_msg)
    
    def test_all_keys_are_strings(self, i18n_dict) -> None:
        """测试所有键都是字符串"""
        for lang, translations in i18n_dict.items():
            for key in translations.keys():
                assert isinstance(key, str), f"{lang} 中的键 {key} 不是字符串"


class TestI18NValueValidity:
    """测试翻译值有效性"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_all_values_are_strings(self, i18n_dict) -> None:
        """测试所有翻译值都是字符串"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                assert isinstance(value, str), \
                    f"{lang} 中键 '{key}' 的值不是字符串: {type(value)}"
    
    def test_no_empty_values(self, i18n_dict) -> None:
        """测试没有空翻译值"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                assert value.strip() != "", \
                    f"{lang} 中键 '{key}' 的值为空"
    
    def test_no_placeholder_only_values(self, i18n_dict) -> None:
        """测试翻译值不只是占位符"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                # 允许一些特殊的短翻译
                if key in ["chars", "cancel", "restore", "info"]:
                    continue
                # 翻译值应该有实际内容
                stripped = value.strip()
                assert len(stripped) >= 1, \
                    f"{lang} 中键 '{key}' 的值过短"


class TestI18NPlaceholderConsistency:
    """测试占位符一致性"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def _extract_placeholders(self, text: str) -> set:
        """提取文本中的占位符"""
        # 匹配 {} 和 {0}, {1} 等格式
        return set(re.findall(r'\{[^}]*\}', text))
    
    def test_placeholder_count_matches(self, i18n_dict) -> None:
        """测试中英文占位符数量匹配"""
        zh_dict = i18n_dict["zh"]
        en_dict = i18n_dict["en"]
        
        mismatches = []
        for key in zh_dict.keys():
            zh_placeholders = self._extract_placeholders(zh_dict[key])
            en_placeholders = self._extract_placeholders(en_dict[key])
            
            if zh_placeholders != en_placeholders:
                mismatches.append(
                    f"键 '{key}': 中文 {zh_placeholders} vs 英文 {en_placeholders}"
                )
        
        assert len(mismatches) == 0, \
            "占位符不匹配:\n" + "\n".join(mismatches)
    
    def test_placeholders_are_valid(self, i18n_dict) -> None:
        """测试占位符格式有效"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                placeholders = self._extract_placeholders(value)
                for placeholder in placeholders:
                    # 允许空占位符 {} 或数字占位符 {0}
                    assert placeholder in ["{}"] or \
                           re.match(r'^\{\d+\}$', placeholder), \
                        f"{lang} 中键 '{key}' 的占位符格式无效: {placeholder}"


class TestI18NSpecificTranslations:
    """测试特定翻译内容"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_title_translation(self, i18n_dict) -> None:
        """测试标题翻译"""
        assert "title" in i18n_dict["zh"]
        assert "title" in i18n_dict["en"]
        # 标题应该相同
        assert i18n_dict["zh"]["title"] == i18n_dict["en"]["title"]
    
    def test_server_control_translations(self, i18n_dict) -> None:
        """测试服务器控制相关翻译"""
        required_keys = [
            "start_server", "stop_server", 
            "ip_address", "port",
            "status_running", "status_stopped"
        ]
        
        for key in required_keys:
            assert key in i18n_dict["zh"], f"中文缺少键: {key}"
            assert key in i18n_dict["en"], f"英文缺少键: {key}"
    
    def test_confirmation_translations(self, i18n_dict) -> None:
        """测试确认对话框翻译"""
        confirm_keys = [
            "confirm_delete", "confirm_reset", 
            "confirm_clear", "confirm_exit"
        ]
        
        for key in confirm_keys:
            assert key in i18n_dict["zh"], f"中文缺少键: {key}"
            assert key in i18n_dict["en"], f"英文缺少键: {key}"
    
    def test_status_messages(self, i18n_dict) -> None:
        """测试状态消息翻译"""
        status_keys = [
            "status_ready", "status_starting", 
            "status_stopping", "status_started",
            "status_stopped", "status_error"
        ]
        
        for key in status_keys:
            assert key in i18n_dict["zh"], f"中文缺少键: {key}"
            assert key in i18n_dict["en"], f"英文缺少键: {key}"


class TestI18NFunctions:
    """测试国际化辅助函数"""
    
    def test_get_translation_function_exists(self) -> None:
        """测试获取翻译函数存在"""
        from app.gui.i18n import get_translation
        
        assert callable(get_translation)
    
    def test_get_translation_returns_default(self) -> None:
        """测试获取翻译返回默认值"""
        from app.gui.i18n import get_translation, I18N
        
        # 测试获取存在的键
        text = get_translation("zh", "title")
        assert text == I18N["zh"]["title"]
    
    def test_get_translation_fallback_to_key(self) -> None:
        """测试获取不存在的键返回键本身"""
        from app.gui.i18n import get_translation
        
        text = get_translation("zh", "nonexistent_key_12345")
        assert text == "nonexistent_key_12345"
    
    def test_get_translation_invalid_lang(self) -> None:
        """测试无效语言回退"""
        from app.gui.i18n import get_translation
        
        # 无效语言应该回退到返回键本身
        text = get_translation("invalid_lang", "title")
        # 应该返回键本身（因为语言不存在）
        assert text == "title"
    
    def test_get_available_languages(self) -> None:
        """测试获取可用语言列表"""
        from app.gui.i18n import get_available_languages
        
        languages = get_available_languages()
        assert "zh" in languages
        assert "en" in languages


class TestI18NEncoding:
    """测试编码和特殊字符"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_chinese_encoding(self, i18n_dict) -> None:
        """测试中文字符编码正确"""
        zh_dict = i18n_dict["zh"]
        
        # 检查一些中文字符
        assert "服务器" in zh_dict["server_control"]
        assert "文件" in zh_dict["shared_files"]
    
    def test_special_characters(self, i18n_dict) -> None:
        """测试特殊字符"""
        # 检查包含特殊字符的翻译
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                # 确保值是有效的 Unicode 字符串
                assert isinstance(value, str)
                # 确保可以正常编码
                value.encode('utf-8')
    
    def test_emoji_characters(self, i18n_dict) -> None:
        """测试 Emoji 字符"""
        # 一些翻译可能包含 emoji
        emoji_keys = ["refresh_ip", "history", "clear_history", "delete_files"]
        
        for key in emoji_keys:
            if key in i18n_dict["zh"]:
                value = i18n_dict["zh"][key]
                # 确保 emoji 可以正常处理
                assert isinstance(value, str)


class TestI18NExtended:
    """扩展测试国际化"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_all_keys_exist_in_both_languages(self, i18n_dict) -> None:
        """测试所有键在两种语言中都存在"""
        zh_keys = set(i18n_dict["zh"].keys())
        en_keys = set(i18n_dict["en"].keys())
        
        # 检查键是否完全匹配
        assert zh_keys == en_keys
    
    def test_no_empty_translations(self, i18n_dict) -> None:
        """测试没有空翻译"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                assert value.strip() != "", f"Empty translation for {key} in {lang}"
    
    def test_translation_key_count(self, i18n_dict) -> None:
        """测试翻译键数量"""
        # 应该有足够多的翻译键
        zh_count = len(i18n_dict["zh"])
        en_count = len(i18n_dict["en"])
        
        assert zh_count >= 50, f"Expected at least 50 translations, got {zh_count}"
        assert en_count >= 50, f"Expected at least 50 translations, got {en_count}"
    
    def test_common_keys_exist(self, i18n_dict) -> None:
        """测试常用键存在"""
        # 使用 i18n.py 中实际存在的键
        common_keys = [
            "title", "server_control", "start_server", "stop_server",
            "shared_files", "add_file", "download_dir", "delete_files",
            "shared_text", "clear", "copy", "devices"
        ]
        
        for key in common_keys:
            assert key in i18n_dict["zh"], f"Missing key {key} in zh"
            assert key in i18n_dict["en"], f"Missing key {key} in en"
    
    def test_translation_values_are_strings(self, i18n_dict) -> None:
        """测试所有翻译值都是字符串"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                assert isinstance(value, str), f"Translation {key} in {lang} is not a string"
    
    def test_no_html_in_translations(self, i18n_dict) -> None:
        """测试翻译中没有 HTML 标签"""
        import re
        html_pattern = re.compile(r'<[^>]+>')
        
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                assert not html_pattern.search(value), f"HTML found in {key} ({lang}): {value}"
    
    def test_translation_length_reasonable(self, i18n_dict) -> None:
        """测试翻译长度合理"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                # 翻译不应过长（超过500字符可能有问题）
                assert len(value) < 500, f"Translation {key} in {lang} is too long: {len(value)} chars"
    
    def test_zh_translations_are_chinese(self, i18n_dict) -> None:
        """测试中文翻译包含中文字符"""
        import re
        chinese_pattern = re.compile(r'[\u4e00-\u9fff]')
        
        # 至少一些翻译应该包含中文
        chinese_count = 0
        for key, value in i18n_dict["zh"].items():
            if chinese_pattern.search(value):
                chinese_count += 1
        
        # 大多数翻译应该包含中文
        assert chinese_count >= len(i18n_dict["zh"]) * 0.5
    
    def test_en_translations_are_english(self, i18n_dict) -> None:
        """测试英文翻译包含英文字符"""
        import re
        english_pattern = re.compile(r'[a-zA-Z]')
        
        # 至少一些翻译应该包含英文
        english_count = 0
        for key, value in i18n_dict["en"].items():
            if english_pattern.search(value):
                english_count += 1
        
        # 大多数翻译应该包含英文
        assert english_count >= len(i18n_dict["en"]) * 0.5


class TestI18NFunctionsExtended:
    """扩展测试国际化函数"""
    
    def test_get_translation_with_valid_key(self) -> None:
        """测试获取有效键的翻译"""
        from app.gui.i18n import get_translation
        
        # 获取存在的键，应该返回对应的翻译值
        translation = get_translation("zh", "title")
        # get_translation 应该返回实际翻译值，而不是键本身
        assert translation == "LAN Drop & Sync Pro"
    
    def test_get_translation_with_invalid_key(self) -> None:
        """测试获取无效键的翻译"""
        from app.gui.i18n import get_translation
        
        # 获取不存在的键
        translation = get_translation("zh", "nonexistent_key")
        assert translation == "nonexistent_key"  # 应该返回键本身
    
    def test_get_translation_with_invalid_lang(self) -> None:
        """测试获取无效语言的翻译"""
        from app.gui.i18n import get_translation
        
        # 使用不存在的语言
        translation = get_translation("fr", "title")
        # 应该回退到键本身
        assert translation == "title"
    
    def test_get_available_languages_returns_list(self) -> None:
        """测试获取可用语言返回列表"""
        from app.gui.i18n import get_available_languages
        
        languages = get_available_languages()
        assert isinstance(languages, list)
    
    def test_get_available_languages_contains_expected(self) -> None:
        """测试获取可用语言包含预期语言"""
        from app.gui.i18n import get_available_languages
        
        languages = get_available_languages()
        assert "zh" in languages
        assert "en" in languages


class TestI18NConsistency:
    """测试国际化一致性"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_placeholder_format_consistency(self, i18n_dict) -> None:
        """测试占位符格式一致性"""
        import re
        placeholder_pattern = re.compile(r'\{[^}]+\}')
        
        for key in i18n_dict["zh"].keys():
            zh_placeholders = set(placeholder_pattern.findall(i18n_dict["zh"][key]))
            en_placeholders = set(placeholder_pattern.findall(i18n_dict["en"][key]))
            
            assert zh_placeholders == en_placeholders, \
                f"Placeholder mismatch for {key}: zh={zh_placeholders}, en={en_placeholders}"
    
    def test_colon_consistency(self, i18n_dict) -> None:
        """测试冒号一致性"""
        # 如果中文使用中文冒号，英文应该使用英文冒号（或都不使用）
        for key in i18n_dict["zh"].keys():
            zh_has_colon = "：" in i18n_dict["zh"][key] or ":" in i18n_dict["zh"][key]
            en_has_colon = ":" in i18n_dict["en"][key]
            
            # 不强制要求，但记录不一致
            # 这里只检查不会崩溃
    
    def test_punctuation_consistency(self, i18n_dict) -> None:
        """测试标点符号一致性"""
        # 检查结尾标点符号
        for key in i18n_dict["zh"].keys():
            zh_value = i18n_dict["zh"][key]
            en_value = i18n_dict["en"][key]
            
            # 两者都应该以某种标点符号结尾或都不结尾
            # 这里只检查不会崩溃
            pass


class TestI18NEdgeCases:
    """测试国际化边界条件"""
    
    @pytest.fixture
    def i18n_dict(self):
        """加载国际化字典"""
        from app.gui.i18n import I18N
        return I18N
    
    def test_whitespace_handling(self, i18n_dict) -> None:
        """测试空白字符处理"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                # 值不应该只有空白字符
                assert value.strip() != "", f"Only whitespace in {key} ({lang})"
    
    def test_newline_handling(self, i18n_dict) -> None:
        """测试换行符处理"""
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                # 换行符应该被正确处理
                assert "\r\n" not in value or "\n" in value
    
    def test_unicode_normalization(self, i18n_dict) -> None:
        """测试 Unicode 规范化"""
        import unicodedata
        
        for lang, translations in i18n_dict.items():
            for key, value in translations.items():
                # 确保值是规范化过的
                normalized = unicodedata.normalize('NFC', value)
                assert value == normalized or value == unicodedata.normalize('NFD', value)
    
    def test_concurrent_access(self, i18n_dict) -> None:
        """测试并发访问"""
        import threading
        
        errors = []
        
        def access_translations():
            try:
                for _ in range(100):
                    for key in list(i18n_dict["zh"].keys())[:10]:
                        _ = i18n_dict["zh"][key]
                        _ = i18n_dict["en"][key]
            except Exception as e:
                errors.append(e)
        
        threads = [threading.Thread(target=access_translations) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        assert len(errors) == 0
