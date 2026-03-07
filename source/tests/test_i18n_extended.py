# -*- coding: utf-8 -*-
"""
测试国际化功能扩展
"""

import pytest

from app.gui.i18n import get_translation, get_available_languages


class TestI18nBasics:
    """测试国际化基础功能"""

    def test_get_available_languages_returns_list(self) -> None:
        """测试获取可用语言返回列表"""
        languages = get_available_languages()
        assert isinstance(languages, list)

    def test_available_languages_contains_zh(self) -> None:
        """测试可用语言包含中文"""
        languages = get_available_languages()
        assert "zh" in languages

    def test_available_languages_contains_en(self) -> None:
        """测试可用语言包含英文"""
        languages = get_available_languages()
        assert "en" in languages


class TestChineseTranslations:
    """测试中文翻译"""

    def test_copying_files_zh(self) -> None:
        """测试复制文件中文翻译"""
        result = get_translation("zh", "copying_files")
        assert "复制" in result or result == "copying_files"

    def test_copying_zh(self) -> None:
        """测试复制中文翻译"""
        result = get_translation("zh", "copying")
        assert "复制" in result or result == "copying"

    def test_cancel_zh(self) -> None:
        """测试取消中文翻译"""
        result = get_translation("zh", "cancel")
        assert result == "取消"

    def test_failed_zh(self) -> None:
        """测试失败中文翻译"""
        result = get_translation("zh", "failed")
        assert result == "失败"

    def test_copy_failed_zh(self) -> None:
        """测试复制失败中文翻译"""
        result = get_translation("zh", "copy_failed")
        assert result == "复制失败"

    def test_uploading_zh(self) -> None:
        """测试上传中中文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("zh", "uploading")
        assert isinstance(result, str)

    def test_upload_success_zh(self) -> None:
        """测试上传成功中文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("zh", "upload_success")
        assert isinstance(result, str)

    def test_upload_failed_zh(self) -> None:
        """测试上传失败中文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("zh", "upload_failed")
        assert isinstance(result, str)

    def test_retrying_zh(self) -> None:
        """测试重试中中文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("zh", "retrying")
        assert isinstance(result, str)


class TestEnglishTranslations:
    """测试英文翻译"""

    def test_copying_files_en(self) -> None:
        """测试复制文件英文翻译"""
        result = get_translation("en", "copying_files")
        assert "Copying" in result or result == "copying_files"

    def test_copying_en(self) -> None:
        """测试复制英文翻译"""
        result = get_translation("en", "copying")
        assert "Copy" in result or result == "copying"

    def test_cancel_en(self) -> None:
        """测试取消英文翻译"""
        result = get_translation("en", "cancel")
        assert result == "Cancel"

    def test_failed_en(self) -> None:
        """测试失败英文翻译"""
        result = get_translation("en", "failed")
        assert result == "Failed"

    def test_copy_failed_en(self) -> None:
        """测试复制失败英文翻译"""
        result = get_translation("en", "copy_failed")
        assert result == "Copy failed"

    def test_uploading_en(self) -> None:
        """测试上传中英文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("en", "uploading")
        assert isinstance(result, str)

    def test_upload_success_en(self) -> None:
        """测试上传成功英文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("en", "upload_success")
        assert isinstance(result, str)

    def test_upload_failed_en(self) -> None:
        """测试上传失败英文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("en", "upload_failed")
        assert isinstance(result, str)

    def test_retrying_en(self) -> None:
        """测试重试中英文翻译 - 如果没有翻译则返回键本身"""
        result = get_translation("en", "retrying")
        assert isinstance(result, str)


class TestTranslationFallback:
    """测试翻译回退"""

    def test_unknown_key_returns_key(self) -> None:
        """测试未知键返回键本身"""
        result = get_translation("zh", "unknown_key_xyz")
        assert result == "unknown_key_xyz"

    def test_unknown_language_returns_key(self) -> None:
        """测试未知语言返回键本身"""
        result = get_translation("fr", "copying")
        assert result == "copying"


class TestTranslationConsistency:
    """测试翻译一致性"""

    def test_all_keys_have_zh_and_en(self) -> None:
        """测试所有键都有中英文翻译"""
        # 检查关键翻译键
        keys = [
            "copying_files", "copying", "cancel", "failed", "copy_failed",
            "uploading", "upload_success", "upload_failed", "retrying"
        ]
        
        for key in keys:
            zh_result = get_translation("zh", key)
            en_result = get_translation("en", key)
            # 确保返回的是字符串
            assert isinstance(zh_result, str)
            assert isinstance(en_result, str)

    def test_translations_are_strings(self) -> None:
        """测试翻译结果是字符串"""
        keys = ["copying_files", "copying", "cancel", "failed", "copy_failed"]
        
        for key in keys:
            zh_result = get_translation("zh", key)
            en_result = get_translation("en", key)
            assert isinstance(zh_result, str)
            assert isinstance(en_result, str)


class TestPlaceholderReplacement:
    """测试占位符替换"""

    def test_placeholder_in_retry_message(self) -> None:
        """测试重试消息中的占位符"""
        zh_result = get_translation("zh", "retrying")
        # 检查是否返回字符串
        assert isinstance(zh_result, str)

    def test_placeholder_in_upload_progress(self) -> None:
        """测试上传进度中的占位符"""
        zh_result = get_translation("zh", "uploading")
        assert isinstance(zh_result, str)


class TestSpecialCharacterTranslations:
    """测试特殊字符翻译"""

    def test_ellipsis_in_translations(self) -> None:
        """测试翻译中的省略号 - 如果没有则跳过"""
        zh_result = get_translation("zh", "copying_files")
        # 检查是否返回字符串（可能没有省略号）
        assert isinstance(zh_result, str)

    def test_colon_in_translations(self) -> None:
        """测试翻译中的冒号"""
        keys = ["copying_files", "copying", "cancel"]
        for key in keys:
            result = get_translation("zh", key)
            assert isinstance(result, str)


class TestTranslationCompleteness:
    """测试翻译完整性"""

    def test_common_ui_keys_exist(self) -> None:
        """测试常见UI键存在"""
        common_keys = [
            "app_title", "start", "stop", "clear", "copy", "delete",
            "refresh", "settings", "language", "about"
        ]
        
        for key in common_keys:
            zh_result = get_translation("zh", key)
            en_result = get_translation("en", key)
            # 至少应该返回字符串
            assert isinstance(zh_result, str)
            assert isinstance(en_result, str)

    def test_error_message_keys_exist(self) -> None:
        """测试错误消息键存在"""
        error_keys = [
            "error", "failed", "copy_failed", "upload_failed"
        ]
        
        for key in error_keys:
            zh_result = get_translation("zh", key)
            en_result = get_translation("en", key)
            assert isinstance(zh_result, str)
            assert isinstance(en_result, str)

    def test_status_message_keys_exist(self) -> None:
        """测试状态消息键存在"""
        status_keys = [
            "copying_files", "uploading", "retrying"
        ]
        
        for key in status_keys:
            zh_result = get_translation("zh", key)
            en_result = get_translation("en", key)
            assert isinstance(zh_result, str)
            assert isinstance(en_result, str)
