/**
 * LAN Drop & Sync Pro - 前端交互逻辑
 * 使用纯 Vanilla JS 实现，无外部依赖
 */

(function() {
    'use strict';

    // ============ 配置常量 ============
    const CONFIG = {
        DEBOUNCE_DELAY: 300,        // 文本防抖延迟（毫秒）
        RECONNECT_DELAY: 3000,      // WebSocket 重连延迟（毫秒）
        HEARTBEAT_INTERVAL: 30000,  // 心跳间隔（毫秒）
        NOTIFICATION_DURATION: 3000, // 通知显示时长（毫秒）
        SIZE_WARNING_THRESHOLD: 500 * 1024 * 1024,  // 大小警告阈值（500MB）- 统一用于文件和文件夹
        PROGRESS_SIZE_THRESHOLD: 20 * 1024 * 1024,  // 显示进度条的大小阈值（20MB）
        PROGRESS_FILE_COUNT_THRESHOLD: 10,  // 显示进度条的文件数量阈值
        MAX_RETRY_COUNT: 3          // 最大重试次数
    };

    // ============ WebSocket 消息类型常量 ============
    const MessageType = {
        TEXT_UPDATE: 'text_update',
        FILE_LIST_UPDATE: 'file_list_update',
        DEVICE_LIST_UPDATE: 'device_list_update',
        NOTIFICATION: 'notification',
        CLIENT_INFO: 'client_info',
        PING: 'ping',
        PONG: 'pong'
    };

    // ============ 国际化翻译 ============
    const i18n = {
        zh: {
            // 状态
            connected: '已连接',
            disconnected: '已断开',
            connecting: '连接中...',
            
            // 文本区域
            sharedText: '共享文本',
            history: '历史',
            viewHistory: '查看历史记录',
            textPlaceholder: '在此输入文本，将自动同步到所有设备...',
            chars: '字符',
            clearText: '清空文本',
            copyText: '复制文本',
            
            // 文件传输
            fileTransfer: '文件传输',
            dragFiles: '拖拽文件到此处上传',
            orClickSelect: '或点击选择文件',
            uploadFolder: '上传文件夹',
            folderZipHint: '文件夹将压缩为ZIP后上传',
            uploading: '上传中...',
            files: '个文件',
            refresh: '刷新',
            noFiles: '暂无共享文件',
            
            // 设备
            connectedDevices: '已连接设备',
            devices: '台设备',
            noOtherDevices: '暂无其他设备连接',
            currentDevice: '当前设备',
            online: '在线',
            offline: '离线',
            
            // 历史记录
            textHistory: '文本历史记录',
            noHistory: '暂无历史记录',
            records: '条记录',
            historyDetail: '历史详情',
            beforeChange: '变更前',
            afterChange: '变更后',
            restoreVersion: '恢复此版本',
            // 操作类型
            opCreate: '创建',
            opUpdate: '更新',
            opClear: '清空',
            // 历史记录相关
            noSummary: '无变更摘要',
            view: '查看',
            empty: '(空)',
            selectVersionFirst: '请先选择要恢复的版本',
            restoreConfirm: '确定要恢复到此版本吗？\n\n此操作将用历史版本的文本替换当前文本。',
            restored: '已恢复到历史版本',
            restoreFailedSimple: '恢复失败',
            getDetailFailedSimple: '获取详情失败',
            
            // 操作提示
            copied: '已复制到剪贴板',
            textCleared: '文本已清空',
            uploadSuccess: '上传成功',
            uploadFailed: '上传失败',
            downloadFailed: '下载失败',
            deleteSuccess: '删除成功',
            deleteFailed: '删除失败',
            folderUploadStart: '正在压缩文件夹...',
            folderUploadSuccess: '文件夹上传成功',
            folderUploadFailed: '文件夹上传失败',
            folderSizeWarning: '文件夹大小为 {}，超过 500MB 建议阈值，可能导致浏览器卡顿或内存不足。是否继续？',
            fileSizeWarning: '文件大小为 {}，超过 500MB，是否继续？',
            uploadFileSuccess: '文件 "{}" 上传成功',
            retryingUpload: '上传失败，正在重试 ({}/{})...',
            uploadFailedWithRetry: '上传失败: {}（已重试{}次）',
            uploadingFile: '正在上传: {}',
            getDetailFailed: '获取详情失败: {}',
            restoreFailed: '恢复失败: {}',
            folderUploadComplete: '文件夹已压缩为 "{}" 并上传成功 ({}个文件)',
            
            // 时间
            justNow: '刚刚',
            minutesAgo: '分钟前',
            hoursAgo: '小时前',
            yesterday: '昨天',
            daysAgo: '天前',
            
            // 操作
            download: '下载',
            delete: '删除',
            preview: '预览',
            cancel: '取消',
            confirm: '确认',
            deleteFileWarning: '此操作将删除电脑上的文件 "{}"，是否确认？',
            // 其他提示
            textCopiedClipboard: '文本已复制到剪贴板',
            textCopied: '文本已复制',
            uploadingWait: '正在上传中，请稍候',
            previewNotSupported: '不支持预览此文件类型',
            loadingContent: '正在加载文件内容...',
            loadFileFailed: '加载文件失败',
            textSaved: '文本已保存',
            clearTextConfirm: '确定要清空文本吗？',
            uploadingZip: '正在上传ZIP文件...',
            uploadDevice: '上传设备',
            close: '关闭',
            clientId: '客户端 ID'
        },
        en: {
            // Status
            connected: 'Connected',
            disconnected: 'Disconnected',
            connecting: 'Connecting...',
            
            // Text area
            sharedText: 'Shared Text',
            history: 'History',
            viewHistory: 'View history',
            textPlaceholder: 'Enter text here, will sync to all devices...',
            chars: 'chars',
            clearText: 'Clear text',
            copyText: 'Copy text',
            
            // File transfer
            fileTransfer: 'File Transfer',
            dragFiles: 'Drag files here to upload',
            orClickSelect: 'or click to select files',
            uploadFolder: 'Upload Folder',
            folderZipHint: 'Folder will be compressed as ZIP',
            uploading: 'Uploading...',
            files: 'files',
            refresh: 'Refresh',
            noFiles: 'No shared files',
            
            // Devices
            connectedDevices: 'Connected Devices',
            devices: 'devices',
            noOtherDevices: 'No other devices connected',
            currentDevice: 'Current Device',
            online: 'Online',
            offline: 'Offline',
            
            // History
            textHistory: 'Text History',
            noHistory: 'No history records',
            records: 'records',
            historyDetail: 'History Detail',
            beforeChange: 'Before',
            afterChange: 'After',
            restoreVersion: 'Restore this version',
            // Operation types
            opCreate: 'Create',
            opUpdate: 'Update',
            opClear: 'Clear',
            // History related
            noSummary: 'No summary',
            view: 'View',
            empty: '(Empty)',
            selectVersionFirst: 'Please select a version to restore',
            restoreConfirm: 'Are you sure you want to restore to this version?\n\nThis will replace the current text with the historical version.',
            restored: 'Restored to historical version',
            restoreFailedSimple: 'Restore failed',
            getDetailFailedSimple: 'Failed to get details',
            
            // Notifications
            copied: 'Copied to clipboard',
            textCleared: 'Text cleared',
            uploadSuccess: 'Upload successful',
            uploadFailed: 'Upload failed',
            downloadFailed: 'Download failed',
            deleteSuccess: 'Deleted successfully',
            deleteFailed: 'Delete failed',
            folderUploadStart: 'Compressing folder...',
            folderUploadSuccess: 'Folder uploaded successfully',
            folderUploadFailed: 'Folder upload failed',
            folderSizeWarning: 'Folder size is {}, exceeding the 500MB threshold. This may cause browser slowdown or memory issues. Continue?',
            fileSizeWarning: 'File size is {}, exceeding 500MB. Continue?',
            uploadFileSuccess: 'File "{}" uploaded successfully',
            retryingUpload: 'Upload failed, retrying ({}/{})...',
            uploadFailedWithRetry: 'Upload failed: {} (retried {} times)',
            uploadingFile: 'Uploading: {}',
            getDetailFailed: 'Failed to get details: {}',
            restoreFailed: 'Restore failed: {}',
            folderUploadComplete: 'Folder compressed as "{}" and uploaded successfully ({} files)',
            
            // Time
            justNow: 'Just now',
            minutesAgo: 'minutes ago',
            hoursAgo: 'hours ago',
            yesterday: 'Yesterday',
            daysAgo: 'days ago',
            
            // Actions
            download: 'Download',
            delete: 'Delete',
            preview: 'Preview',
            cancel: 'Cancel',
            confirm: 'Confirm',
            deleteFileWarning: 'This will delete the file "{}" on the computer. Continue?',
            // Other notifications
            textCopiedClipboard: 'Text copied to clipboard',
            textCopied: 'Text copied',
            uploadingWait: 'Uploading, please wait...',
            previewNotSupported: 'Preview not supported for this file type',
            loadingContent: 'Loading file content...',
            loadFileFailed: 'Failed to load file',
            textSaved: 'Text saved',
            clearTextConfirm: 'Are you sure you want to clear the text?',
            uploadingZip: 'Uploading ZIP file...',
            uploadDevice: 'Upload device',
            close: 'Close',
            clientId: 'Client ID'
        }
    };

    // 当前语言
    let currentLang = localStorage.getItem('lang') || 'zh';

    // 获取翻译文本
    function t(key) {
        return i18n[currentLang][key] || i18n['zh'][key] || key;
    }

    // 切换语言
    function toggleLanguage() {
        currentLang = currentLang === 'zh' ? 'en' : 'zh';
        localStorage.setItem('lang', currentLang);
        updateUILanguage();
    }

    // 更新界面语言
    function updateUILanguage() {
        // 更新语言切换按钮文本
        const langSwitch = document.getElementById('langSwitch');
        if (langSwitch) {
            langSwitch.textContent = currentLang === 'zh' ? 'EN' : 'CN';
        }
        
        // 更新所有 data-i18n 元素
        document.querySelectorAll('[data-i18n]').forEach(el => {
            const key = el.getAttribute('data-i18n');
            el.textContent = t(key);
        });
        
        // 更新所有 data-i18n-placeholder 元素
        document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
            const key = el.getAttribute('data-i18n-placeholder');
            el.placeholder = t(key);
        });
        
        // 更新所有 data-i18n-title 元素
        document.querySelectorAll('[data-i18n-title]').forEach(el => {
            const key = el.getAttribute('data-i18n-title');
            el.title = t(key);
        });
        
        // 更新连接状态
        if (elements.statusText) {
            const isConnected = elements.statusDot && !elements.statusDot.classList.contains('disconnected');
            elements.statusText.textContent = isConnected ? t('connected') : t('disconnected');
        }
        
        // 更新 HTML lang 属性
        document.documentElement.lang = currentLang === 'zh' ? 'zh-CN' : 'en';
    }

    // ============ DOM 元素引用 ============
    const elements = {
        // 连接状态
        connectionStatus: null,
        statusDot: null,
        statusText: null,
        
        // 文本区域
        sharedText: null,
        charCount: null,
        syncIndicator: null,
        clearTextBtn: null,
        copyTextBtn: null,
        
        // 文件上传
        dropZone: null,
        fileInput: null,
        uploadProgress: null,
        progressFill: null,
        progressText: null,
        
        // 文件列表
        fileList: null,
        fileCount: null,
        refreshFilesBtn: null,
        
        // 通知
        notificationContainer: null,
        
        // 设备列表
        deviceList: null,
        deviceCount: null,
        
        // 历史记录
        historyBtn: null,
        historyModal: null,
        historyList: null,
        historyCount: null,
        closeHistoryModal: null,
        historyDetailModal: null,
        closeHistoryDetailModal: null,
        restoreVersionBtn: null
    };

    // ============ 状态管理 ============
    const state = {
        ws: null,
        isConnected: false,
        reconnectTimer: null,
        heartbeatTimer: null,
        debounceTimer: null,
        isUploading: false,
        clientId: null,  // 客户端唯一标识，用于区分不同客户端
        deviceName: 'Browser',  // 设备名称
        deviceType: 'browser',  // 设备类型
        devices: [],  // 已连接设备列表
        historyEntries: [],  // 历史记录
        selectedHistoryEntry: null  // 选中的历史记录条目
    };

    /**
     * 生成客户端唯一 ID
     */
    function generateClientId() {
        return 'client_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    // ============ 工具函数 ============

    /**
     * 防抖函数
     */
    function debounce(func, delay) {
        return function(...args) {
            clearTimeout(state.debounceTimer);
            state.debounceTimer = setTimeout(() => func.apply(this, args), delay);
        };
    }

    /**
     * 格式化文件大小
     */
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 B';
        const k = 1024;
        const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
    }

    /**
     * 获取文件图标 SVG
     */
    function getFileIcon(filename) {
        const ext = filename.split('.').pop().toLowerCase();
        const iconMap = {
            pdf: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>',
            doc: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
            docx: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
            xls: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><path d="M8 13h8M8 17h8M12 13v4"/>',
            xlsx: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><path d="M8 13h8M8 17h8M12 13v4"/>',
            jpg: '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/>',
            jpeg: '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/>',
            png: '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/>',
            gif: '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/>',
            mp3: '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>',
            mp4: '<polygon points="23 7 16 12 23 17 23 7"/><rect x="1" y="5" width="15" height="14" rx="2" ry="2"/>',
            zip: '<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/><line x1="12" y1="11" x2="12" y2="17"/><line x1="9" y1="14" x2="15" y2="14"/>'
        };
        
        const path = iconMap[ext] || '<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><polyline points="13 2 13 9 20 9"/>';
        return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">${path}</svg>`;
    }

    /**
     * 显示通知
     */
    function showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerHTML = `
            <span class="notification-content">${escapeHtml(message)}</span>
            <button class="notification-close" aria-label="关闭">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
                    <line x1="18" y1="6" x2="6" y2="18"/>
                    <line x1="6" y1="6" x2="18" y2="18"/>
                </svg>
            </button>
        `;
        
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.addEventListener('click', () => removeNotification(notification));
        
        elements.notificationContainer.appendChild(notification);
        
        setTimeout(() => removeNotification(notification), CONFIG.NOTIFICATION_DURATION);
    }

    /**
     * 移除通知
     */
    function removeNotification(notification) {
        notification.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => notification.remove(), 300);
    }

    /**
     * HTML 转义
     */
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * 格式化时间戳
     */
    function formatTimestamp(timestamp) {
        const date = new Date(timestamp * 1000);
        return date.toLocaleString('zh-CN', {
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        });
    }

    /**
     * 格式化相对时间
     */
    function formatRelativeTime(timestamp) {
        const now = Date.now();
        const diff = now - timestamp * 1000;
        const minutes = Math.floor(diff / 60000);
        const hours = Math.floor(diff / 3600000);
        const days = Math.floor(diff / 86400000);

        if (minutes < 1) return t('justNow');
        if (minutes < 60) return `${minutes} ${t('minutesAgo')}`;
        if (hours < 24) return `${hours} ${t('hoursAgo')}`;
        return `${days} ${t('daysAgo')}`;
    }

    /**
     * 获取操作类型文本
     */
    function getOperationText(operation) {
        const opMap = {
            'create': t('opCreate'),
            'update': t('opUpdate'),
            'clear': t('opClear')
        };
        return opMap[operation] || operation;
    }

    /**
     * 获取操作类型CSS类名
     */
    function getOperationClass(operation) {
        const classMap = {
            'create': 'op-create',
            'update': 'op-update',
            'clear': 'op-clear'
        };
        return classMap[operation] || '';
    }

    /**
     * 获取设备类型图标
     */
    function getDeviceIcon(deviceType) {
        const iconMap = {
            'browser': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
            'mobile': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg>',
            'tablet': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="2" width="16" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/></svg>',
            'desktop': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
            'pc': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>'
        };
        return iconMap[deviceType] || iconMap['browser'];
    }

    // ============ WebSocket 管理 ============

    /**
     * 连接 WebSocket
     */
    function connectWebSocket() {
        if (state.ws && state.ws.readyState === WebSocket.OPEN) {
            return;
        }

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/text`;

        try {
            state.ws = new WebSocket(wsUrl);
            
            state.ws.onopen = handleWsOpen;
            state.ws.onmessage = handleWsMessage;
            state.ws.onclose = handleWsClose;
            state.ws.onerror = handleWsError;
        } catch (error) {
            console.error('WebSocket 连接失败:', error);
            scheduleReconnect();
        }
    }

    /**
     * WebSocket 打开处理
     */
    function handleWsOpen() {
        console.log('WebSocket 已连接');
        state.isConnected = true;
        updateConnectionStatus(true);
        startHeartbeat();
        
        // 发送客户端信息
        sendClientInfo();
        
        // 加载设备列表
        loadDeviceList();
    }

    /**
     * 发送客户端信息
     */
    function sendClientInfo() {
        if (state.ws && state.ws.readyState === WebSocket.OPEN) {
            // 检测设备类型
            const ua = navigator.userAgent;
            if (/mobile/i.test(ua)) {
                state.deviceType = 'mobile';
            } else if (/tablet/i.test(ua)) {
                state.deviceType = 'tablet';
            } else {
                state.deviceType = 'browser';
            }
            
            // 生成设备名称
            const browser = detectBrowser();
            state.deviceName = `${browser} (${state.deviceType})`;
            
            state.ws.send(JSON.stringify({
                type: MessageType.CLIENT_INFO,
                client_id: state.clientId,
                device_name: state.deviceName,
                device_type: state.deviceType
            }));
        }
    }

    /**
     * 检测浏览器类型
     */
    function detectBrowser() {
        const ua = navigator.userAgent;
        if (ua.includes('Chrome')) return 'Chrome';
        if (ua.includes('Firefox')) return 'Firefox';
        if (ua.includes('Safari')) return 'Safari';
        if (ua.includes('Edge')) return 'Edge';
        if (ua.includes('Opera')) return 'Opera';
        return 'Browser';
    }

    /**
     * WebSocket 消息处理
     */
    function handleWsMessage(event) {
        try {
            const message = JSON.parse(event.data);
            
            switch (message.type) {
                case MessageType.TEXT_UPDATE:
                    // 初始同步消息（source === 'init'）总是接受
                    // 或者来自其他设备的消息（sender_id !== state.clientId）
                    const isInitSync = message.source === 'init';
                    const isFromOther = message.sender_id && message.sender_id !== state.clientId;
                    
                    if (isInitSync || isFromOther) {
                        elements.sharedText.value = message.data || '';
                        updateCharCount();
                    }
                    hideSyncIndicator();
                    break;
                    
                case MessageType.FILE_LIST_UPDATE:
                    renderFileList(message.data || []);
                    break;
                    
                case MessageType.DEVICE_LIST_UPDATE:
                    renderDeviceList(message.data || []);
                    break;
                    
                case MessageType.NOTIFICATION:
                    showNotification(message.data.message, message.data.level);
                    break;
                    
                case MessageType.PONG:
                    // 心跳响应
                    break;
                    
                default:
                    console.log('未知消息类型:', message.type);
            }
        } catch (error) {
            console.error('解析消息失败:', error);
        }
    }

    /**
     * WebSocket 关闭处理
     */
    function handleWsClose(event) {
        console.log('WebSocket 已断开:', event.code, event.reason);
        state.isConnected = false;
        updateConnectionStatus(false);
        stopHeartbeat();
        scheduleReconnect();
    }

    /**
     * WebSocket 错误处理
     */
    function handleWsError(error) {
        console.error('WebSocket 错误:', error);
        state.isConnected = false;
        updateConnectionStatus(false);
    }

    /**
     * 安排重连
     */
    function scheduleReconnect() {
        if (state.reconnectTimer) {
            clearTimeout(state.reconnectTimer);
        }
        state.reconnectTimer = setTimeout(connectWebSocket, CONFIG.RECONNECT_DELAY);
    }

    /**
     * 开始心跳
     */
    function startHeartbeat() {
        stopHeartbeat();
        state.heartbeatTimer = setInterval(() => {
            if (state.ws && state.ws.readyState === WebSocket.OPEN) {
                state.ws.send(JSON.stringify({ type: MessageType.PING }));
            }
        }, CONFIG.HEARTBEAT_INTERVAL);
    }

    /**
     * 停止心跳
     */
    function stopHeartbeat() {
        if (state.heartbeatTimer) {
            clearInterval(state.heartbeatTimer);
            state.heartbeatTimer = null;
        }
    }

    /**
     * 更新连接状态显示
     */
    function updateConnectionStatus(connected) {
        if (elements.statusDot) {
            elements.statusDot.classList.toggle('disconnected', !connected);
        }
        if (elements.statusText) {
            elements.statusText.textContent = connected ? t('connected') : t('disconnected');
        }
    }

    /**
     * 显示同步指示器
     */
    function showSyncIndicator() {
        elements.syncIndicator.classList.add('active');
    }

    /**
     * 隐藏同步指示器
     */
    function hideSyncIndicator() {
        elements.syncIndicator.classList.remove('active');
    }

    // ============ 文本同步 ============

    /**
     * 发送文本更新
     */
    const sendTextUpdate = debounce(function(text) {
        if (state.ws && state.ws.readyState === WebSocket.OPEN) {
            showSyncIndicator();
            state.ws.send(JSON.stringify({
                type: MessageType.TEXT_UPDATE,
                data: text,
                client_id: state.clientId  // 发送客户端 ID
            }));
        }
    }, CONFIG.DEBOUNCE_DELAY);

    /**
     * 更新字符计数
     */
    function updateCharCount() {
        const count = elements.sharedText.value.length;
        if (elements.charCount) {
            elements.charCount.textContent = `${count} ${t('chars')}`;
        }
    }

    /**
     * 清空文本
     */
    function clearText() {
        if (elements.sharedText.value && confirm(t('clearTextConfirm'))) {
            elements.sharedText.value = '';
            updateCharCount();
            sendTextUpdate('');
        }
    }

    /**
     * 复制文本
     */
    async function copyText() {
        try {
            await navigator.clipboard.writeText(elements.sharedText.value);
            showNotification(t('textCopiedClipboard'), 'success');
        } catch (error) {
            // 回退方案
            elements.sharedText.select();
            document.execCommand('copy');
            showNotification(t('textCopied'), 'success');
        }
    }

    // ============ 文件上传 ============

    /**
     * 处理文件选择
     */
    function handleFileSelect(files) {
        if (state.isUploading) {
            showNotification(t('uploadingWait'), 'warning');
            return;
        }
        
        Array.from(files).forEach(uploadFile);
    }

    /**
     * 上传文件（支持进度显示和自动重试）
     */
    async function uploadFile(file, retryCount = 0) {
        if (!file) return;
        
        // 大文件警告（500MB）
        if (file.size > CONFIG.SIZE_WARNING_THRESHOLD) {
            const formattedSize = formatFileSize(file.size);
            const warningMsg = t('fileSizeWarning').replace('{}', formattedSize);
            if (!confirm(warningMsg)) {
                return;
            }
        }
        
        const isLargeFile = file.size >= CONFIG.PROGRESS_SIZE_THRESHOLD;
        
        state.isUploading = true;
        showUploadProgress();
        
        // 大文件显示进度信息
        if (isLargeFile) {
            elements.progressText.textContent = t('uploadingFile').replace('{}', `${file.name} (${formatFileSize(file.size)})`);
        }
        
        try {
            let result;
            
            if (isLargeFile) {
                // 大文件使用 XMLHttpRequest 支持进度显示
                result = await uploadWithProgress(file);
            } else {
                // 小文件使用 fetch（保持原有逻辑）
                result = await uploadWithFetch(file);
            }
            
            if (result.success) {
                showNotification(t('uploadFileSuccess').replace('{}', file.name), 'success');
                renderFileList(result.files || []);
            } else {
                throw new Error(result.message || t('uploadFailed'));
            }
        } catch (error) {
            console.error('Upload failed:', error);
            
            // 自动重试
            if (retryCount < CONFIG.MAX_RETRY_COUNT) {
                showNotification(t('retryingUpload').replace('{}/{}', `${retryCount + 1}/${CONFIG.MAX_RETRY_COUNT}`), 'warning');
                await new Promise(resolve => setTimeout(resolve, 1000)); // 等待1秒后重试
                state.isUploading = false;
                return uploadFile(file, retryCount + 1);
            } else {
                showNotification(t('uploadFailedWithRetry').replace('{}', error.message).replace('{}', CONFIG.MAX_RETRY_COUNT), 'error');
            }
        } finally {
            state.isUploading = false;
            hideUploadProgress();
        }
    }
    
    /**
     * 使用 fetch 上传（小文件）
     */
    async function uploadWithFetch(file) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('client_id', state.clientId);
        formData.append('device_name', state.deviceName);
        
        const response = await fetch('/api/files/upload', {
            method: 'POST',
            body: formData
        });
        
        return await response.json();
    }
    
    /**
     * 使用 XMLHttpRequest 上传（大文件，支持进度）
     */
    function uploadWithProgress(file) {
        return new Promise((resolve, reject) => {
            const xhr = new XMLHttpRequest();
            const formData = new FormData();
            formData.append('file', file);
            formData.append('client_id', state.clientId);
            formData.append('device_name', state.deviceName);
            
            // 进度回调
            xhr.upload.addEventListener('progress', (e) => {
                if (e.lengthComputable) {
                    const percent = Math.round((e.loaded / e.total) * 100);
                    elements.progressFill.style.width = `${percent}%`;
                    elements.progressText.textContent = `正在上传: ${file.name} (${percent}%)`;
                }
            });
            
            xhr.addEventListener('load', () => {
                if (xhr.status === 200) {
                    try {
                        resolve(JSON.parse(xhr.responseText));
                    } catch (e) {
                        reject(new Error('响应解析失败'));
                    }
                } else {
                    reject(new Error(`服务器错误: ${xhr.status}`));
                }
            });
            
            xhr.addEventListener('error', () => {
                reject(new Error('网络错误'));
            });
            
            xhr.addEventListener('abort', () => {
                reject(new Error('上传已取消'));
            });
            
            xhr.open('POST', '/api/files/upload');
            xhr.send(formData);
        });
    }
    
    /**
     * 格式化文件大小
     */
    function formatFileSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
        return (bytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
    }

    /**
     * 显示上传进度
     */
    function showUploadProgress() {
        elements.uploadProgress.classList.add('active');
        elements.progressFill.style.width = '0%';
        elements.progressText.textContent = t('uploading');
        
        // 模拟进度（因为 fetch API 不支持上传进度）
        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 20;
            if (progress > 90) {
                progress = 90;
                clearInterval(interval);
            }
            elements.progressFill.style.width = progress + '%';
        }, 200);
    }

    /**
     * 隐藏上传进度
     */
    function hideUploadProgress() {
        elements.progressFill.style.width = '100%';
        setTimeout(() => {
            elements.uploadProgress.classList.remove('active');
        }, 500);
    }

    // ============ 文件列表 ============

    /**
     * 加载文件列表
     */
    async function loadFileList() {
        try {
            const response = await fetch('/api/files');
            const result = await response.json();
            renderFileList(result.files || []);
        } catch (error) {
            console.error('加载文件列表失败:', error);
        }
    }

    /**
     * 渲染文件列表
     */
    function renderFileList(files) {
        elements.fileCount.textContent = `${files.length} 个文件`;
        
        if (files.length === 0) {
            elements.fileList.innerHTML = `
                <li class="file-list-empty">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>
                        <polyline points="13 2 13 9 20 9"/>
                    </svg>
                    <p>暂无共享文件</p>
                </li>
            `;
            return;
        }
        
        // 判断文件是否可预览（使用统一的getFileType函数）
        function isPreviewable(filename) {
            return getFileType(filename) !== null;
        }
        
        elements.fileList.innerHTML = files.map(file => `
            <li class="file-item" data-filename="${escapeHtml(file.name)}">
                <div class="file-icon">
                    ${getFileIcon(file.name)}
                </div>
                <div class="file-info">
                    <div class="file-name" title="${escapeHtml(file.name)}">${escapeHtml(file.name)}</div>
                    <div class="file-meta">
                        <span>${formatFileSize(file.size)}</span>
                        <span>${file.modified || ''}</span>
                        ${file.uploaded_by ? `<span class="file-uploader" title="${t('uploadDevice')}: ${escapeHtml(file.device_name || '')}">📤 ${escapeHtml(file.device_name || 'Unknown')}</span>` : ''}
                    </div>
                </div>
                <div class="file-actions">
                    ${isPreviewable(file.name) ? `
                    <button class="btn btn-secondary btn-sm preview-file-btn" data-filename="${escapeHtml(file.name)}" title="${t('preview')}">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
                            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                            <circle cx="12" cy="12" r="3"/>
                        </svg>
                        ${t('preview')}
                    </button>
                    ` : ''}
                    <a href="/api/files/download/${encodeURIComponent(file.name)}"
                       class="btn btn-primary btn-sm"
                       download="${escapeHtml(file.name)}">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                            <polyline points="7 10 12 15 17 10"/>
                            <line x1="12" y1="15" x2="12" y2="3"/>
                        </svg>
                        ${t('download')}
                    </a>
                    <button class="btn btn-danger btn-sm delete-file-btn" data-filename="${escapeHtml(file.name)}">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14">
                            <polyline points="3 6 5 6 21 6"/>
                            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
                        </svg>
                        ${t('delete')}
                    </button>
                </div>
            </li>
        `).join('');
        
        // 绑定预览按钮事件
        elements.fileList.querySelectorAll('.preview-file-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                if (window.LANDropSync) {
                    window.LANDropSync.openPreview(btn.dataset.filename);
                }
            });
        });
        
        // 绑定删除按钮事件
        elements.fileList.querySelectorAll('.delete-file-btn').forEach(btn => {
            btn.addEventListener('click', () => deleteFile(btn.dataset.filename));
        });
    }

    /**
     * 删除文件
     */
    async function deleteFile(filename) {
        const warningMsg = t('deleteFileWarning').replace('{}', filename);
        if (!confirm(warningMsg)) {
            return;
        }
        
        try {
            const response = await fetch(`/api/files/${encodeURIComponent(filename)}`, {
                method: 'DELETE'
            });
            
            const result = await response.json();
            
            if (result.success) {
                showNotification(`${t('deleteSuccess')}: ${filename}`, 'success');
                renderFileList(result.files || []);
            } else {
                throw new Error(result.message || t('deleteFailed'));
            }
        } catch (error) {
            console.error('删除失败:', error);
            showNotification(`${t('deleteFailed')}: ${error.message}`, 'error');
        }
    }

    // ============ 拖拽上传 ============

    /**
     * 初始化拖拽上传
     */
    function initDragDrop() {
        const dropZone = elements.dropZone;
        
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, preventDefaults, false);
            document.body.addEventListener(eventName, preventDefaults, false);
        });
        
        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, () => {
                dropZone.classList.add('dragover');
            }, false);
        });
        
        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, () => {
                dropZone.classList.remove('dragover');
            }, false);
        });
        
        dropZone.addEventListener('drop', (e) => {
            const files = e.dataTransfer.files;
            handleFileSelect(files);
        }, false);
        
        // 点击选择文件
        dropZone.addEventListener('click', () => {
            elements.fileInput.click();
        });
    }

    /**
     * 阻止默认事件
     */
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // ============ 设备列表 ============

    /**
     * 加载设备列表
     */
    async function loadDeviceList() {
        try {
            const response = await fetch('/api/devices');
            const result = await response.json();
            if (result.success) {
                renderDeviceList(result.devices || []);
            }
        } catch (error) {
            console.error('加载设备列表失败:', error);
        }
    }

    /**
     * 渲染设备列表
     */
    function renderDeviceList(devices) {
        state.devices = devices;
        
        // 过滤掉当前设备，只显示其他设备
        const otherDevices = devices.filter(d => d.client_id !== state.clientId);
        
        // 包括当前设备在内的总数
        elements.deviceCount.textContent = `${devices.length} ${i18n[state.language].devices}`;
        
        if (devices.length === 0) {
            elements.deviceList.innerHTML = `
                <li class="device-list-empty">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                        <circle cx="9" cy="7" r="4"/>
                        <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                        <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                    </svg>
                    <p>${i18n[state.language].noOtherDevices}</p>
                </li>
            `;
            return;
        }
        
        elements.deviceList.innerHTML = devices.map(device => {
            const isCurrentDevice = device.client_id === state.clientId;
            const deviceClass = isCurrentDevice ? 'device-item current' : 'device-item';
            const statusClass = device.connected ? 'online' : 'offline';
            
            return `
                <li class="${deviceClass}">
                    <div class="device-icon">
                        ${getDeviceIcon(device.device_type)}
                    </div>
                    <div class="device-info">
                        <div class="device-name">
                            ${escapeHtml(device.device_name)}
                            ${isCurrentDevice ? '<span class="device-badge">' + i18n[state.language].currentDevice + '</span>' : ''}
                        </div>
                        <div class="device-meta">
                            <span class="device-status ${statusClass}">
                                ${device.connected ? '🟢 ' + i18n[state.language].online : '🔴 ' + i18n[state.language].offline}
                            </span>
                            <span class="device-id" title="${t('clientId')}: ${escapeHtml(device.client_id)}">
                                ${escapeHtml(device.client_id.substring(0, 12))}...
                            </span>
                        </div>
                    </div>
                </li>
            `;
        }).join('');
    }

    // ============ 历史记录 ============

    /**
     * 加载历史记录
     */
    async function loadHistory() {
        try {
            const response = await fetch('/api/text/history');
            const result = await response.json();
            if (result.success) {
                state.historyEntries = result.entries || [];
                renderHistoryList(state.historyEntries);
            }
        } catch (error) {
            console.error('加载历史记录失败:', error);
        }
    }

    /**
     * 渲染历史记录列表
     */
    function renderHistoryList(entries) {
        elements.historyCount.textContent = `${entries.length} ${t('records')}`;
        
        if (entries.length === 0) {
            elements.historyList.innerHTML = `
                <li class="history-list-empty">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="12" cy="12" r="10"/>
                        <polyline points="12 6 12 12 16 14"/>
                    </svg>
                    <p>${t('noHistory')}</p>
                </li>
            `;
            return;
        }
        
        elements.historyList.innerHTML = entries.map(entry => `
            <li class="history-item ${getOperationClass(entry.operation)}" data-entry-id="${escapeHtml(entry.id)}">
                <div class="history-icon">
                    ${getDeviceIcon(entry.device_type)}
                </div>
                <div class="history-info">
                    <div class="history-header">
                        <span class="history-operation">${getOperationText(entry.operation)}</span>
                        <span class="history-device">${escapeHtml(entry.device_name)}</span>
                    </div>
                    <div class="history-summary">${escapeHtml(entry.diff_summary || t('noSummary'))}</div>
                    <div class="history-time" title="${formatTimestamp(entry.timestamp)}">
                        ${formatRelativeTime(entry.timestamp)}
                    </div>
                </div>
                <div class="history-actions">
                    <button class="btn btn-sm btn-secondary view-history-btn" data-entry-id="${escapeHtml(entry.id)}">
                        ${t('view')}
                    </button>
                </div>
            </li>
        `).join('');
        
        // 绑定查看按钮事件
        elements.historyList.querySelectorAll('.view-history-btn').forEach(btn => {
            btn.addEventListener('click', () => viewHistoryDetail(btn.dataset.entryId));
        });
    }

    /**
     * 查看历史记录详情
     */
    async function viewHistoryDetail(entryId) {
        try {
            const response = await fetch(`/api/text/history/${entryId}`);
            
            if (!response.ok) {
                // 处理HTTP错误响应
                let errorMessage = t('getDetailFailedSimple');
                try {
                    const errorData = await response.json();
                    errorMessage = errorData.detail || errorData.message || errorMessage;
                } catch (e) {
                    // 无法解析错误响应，使用默认消息
                }
                throw new Error(errorMessage);
            }
            
            const result = await response.json();
            
            if (result.success) {
                state.selectedHistoryEntry = result.entry;
                showHistoryDetail(result.entry);
            } else {
                throw new Error(result.message || t('getDetailFailedSimple'));
            }
        } catch (error) {
            console.error('Failed to get history detail:', error);
            showNotification(t('getDetailFailed').replace('{}', error.message), 'error');
        }
    }

    /**
     * 显示历史详情模态框
     */
    function showHistoryDetail(entry) {
        if (!entry || !elements.historyDetailModal) return;
        
        // 填充详情信息
        const detailInfo = document.getElementById('historyDetailInfo');
        if (detailInfo) {
            detailInfo.innerHTML = `
                <div class="detail-header">
                    <span class="detail-operation ${getOperationClass(entry.operation)}">${getOperationText(entry.operation)}</span>
                    <span class="detail-device">${getDeviceIcon(entry.device_type)} ${escapeHtml(entry.device_name)}</span>
                    <span class="detail-time">${formatTimestamp(entry.timestamp)}</span>
                </div>
                <div class="detail-summary">${escapeHtml(entry.diff_summary || t('noSummary'))}</div>
            `;
        }
        
        // 填充旧文本
        const oldTextContent = document.getElementById('oldTextContent');
        if (oldTextContent) {
            oldTextContent.textContent = entry.old_text || t('empty');
        }
        
        // 填充新文本
        const newTextContent = document.getElementById('newTextContent');
        if (newTextContent) {
            newTextContent.textContent = entry.new_text || t('empty');
        }
        
        // 显示模态框
        elements.historyDetailModal.classList.add('active');
    }

    /**
     * 关闭历史详情模态框
     */
    function closeHistoryDetailModal() {
        if (elements.historyDetailModal) {
            elements.historyDetailModal.classList.remove('active');
        }
        state.selectedHistoryEntry = null;
    }

    /**
     * 恢复历史版本
     */
    async function restoreHistoryVersion() {
        if (!state.selectedHistoryEntry) {
            showNotification(t('selectVersionFirst'), 'warning');
            return;
        }
        
        const entry = state.selectedHistoryEntry;
        if (!confirm(t('restoreConfirm'))) {
            return;
        }
        
        try {
            const response = await fetch(`/api/text/history/${entry.id}/restore`, {
                method: 'POST'
            });
            
            const result = await response.json();
            
            if (result.success) {
                showNotification(t('restored'), 'success');
                // 更新文本框
                elements.sharedText.value = result.text || '';
                updateCharCount();
                // 关闭详情模态框
                closeHistoryDetailModal();
                // 关闭历史模态框
                closeHistoryModal();
            } else {
                throw new Error(result.message || t('restoreFailedSimple'));
            }
        } catch (error) {
            console.error('Failed to restore history:', error);
            showNotification(t('restoreFailed').replace('{}', error.message), 'error');
        }
    }

    /**
     * 打开历史记录模态框
     */
    function openHistoryModal() {
        loadHistory();
        if (elements.historyModal) {
            elements.historyModal.classList.add('active');
        }
    }

    /**
     * 关闭历史记录模态框
     */
    function closeHistoryModal() {
        if (elements.historyModal) {
            elements.historyModal.classList.remove('active');
        }
    }

    // ============ 初始化 ============

    /**
     * 初始化 DOM 引用
     */
    function initElements() {
        elements.connectionStatus = document.getElementById('connectionStatus');
        elements.statusDot = elements.connectionStatus?.querySelector('.status-dot');
        elements.statusText = elements.connectionStatus?.querySelector('.status-text');
        
        elements.sharedText = document.getElementById('sharedText');
        elements.charCount = document.getElementById('charCount');
        elements.syncIndicator = document.getElementById('syncIndicator');
        elements.clearTextBtn = document.getElementById('clearTextBtn');
        elements.copyTextBtn = document.getElementById('copyTextBtn');
        
        elements.dropZone = document.getElementById('dropZone');
        elements.fileInput = document.getElementById('fileInput');
        elements.uploadProgress = document.getElementById('uploadProgress');
        elements.progressFill = document.getElementById('progressFill');
        elements.progressText = document.getElementById('progressText');
        
        elements.fileList = document.getElementById('fileList');
        elements.fileCount = document.getElementById('fileCount');
        elements.refreshFilesBtn = document.getElementById('refreshFilesBtn');
        
        elements.notificationContainer = document.getElementById('notificationContainer');
        
        // 设备列表元素
        elements.deviceList = document.getElementById('deviceList');
        elements.deviceCount = document.getElementById('deviceCount');
        
        // 历史记录元素
        elements.historyBtn = document.getElementById('historyBtn');
        elements.historyModal = document.getElementById('historyModal');
        elements.historyList = document.getElementById('historyList');
        elements.historyCount = document.getElementById('historyCount');
        elements.closeHistoryModal = document.getElementById('closeHistoryModal');
        elements.historyDetailModal = document.getElementById('historyDetailModal');
        elements.closeHistoryDetailModal = document.getElementById('closeHistoryDetailModal');
        elements.restoreVersionBtn = document.getElementById('restoreVersionBtn');
    }

    /**
     * 绑定事件
     */
    function bindEvents() {
        // 文本输入
        elements.sharedText?.addEventListener('input', () => {
            updateCharCount();
            sendTextUpdate(elements.sharedText.value);
        });
        
        // 文本操作按钮
        elements.clearTextBtn?.addEventListener('click', clearText);
        elements.copyTextBtn?.addEventListener('click', copyText);
        
        // 文件选择
        elements.fileInput?.addEventListener('change', (e) => {
            handleFileSelect(e.target.files);
            e.target.value = ''; // 重置以允许重复选择同一文件
        });
        
        // 刷新文件列表
        elements.refreshFilesBtn?.addEventListener('click', loadFileList);
        
        // 历史记录按钮
        elements.historyBtn?.addEventListener('click', openHistoryModal);
        
        // 关闭历史模态框
        elements.closeHistoryModal?.addEventListener('click', closeHistoryModal);
        
        // 关闭历史详情模态框
        elements.closeHistoryDetailModal?.addEventListener('click', closeHistoryDetailModal);
        
        // 恢复版本按钮
        elements.restoreVersionBtn?.addEventListener('click', restoreHistoryVersion);
        
        // 点击模态框背景关闭
        elements.historyModal?.addEventListener('click', (e) => {
            if (e.target === elements.historyModal) {
                closeHistoryModal();
            }
        });
        
        elements.historyDetailModal?.addEventListener('click', (e) => {
            if (e.target === elements.historyDetailModal) {
                closeHistoryDetailModal();
            }
        });
        
        // ESC 键关闭模态框
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                if (elements.historyDetailModal?.classList.contains('active')) {
                    closeHistoryDetailModal();
                } else if (elements.historyModal?.classList.contains('active')) {
                    closeHistoryModal();
                }
            }
        });
    }

    /**
     * 初始化语言切换功能
     */
    function initLanguage() {
        // 绑定语言切换按钮事件
        const langSwitch = document.getElementById('langSwitch');
        if (langSwitch) {
            langSwitch.addEventListener('click', toggleLanguage);
        }
        // 更新界面语言
        updateUILanguage();
    }

    /**
     * 应用初始化
     */
    function init() {
        console.log('LAN Drop & Sync Pro 初始化中...');
        
        // 生成客户端唯一 ID
        state.clientId = generateClientId();
        console.log('客户端 ID:', state.clientId);
        
        initElements();
        bindEvents();
        initDragDrop();
        
        // 初始化语言
        initLanguage();
        
        // 连接 WebSocket
        connectWebSocket();
        
        // 加载文件列表
        loadFileList();
        
        // 加载设备列表
        loadDeviceList();
        
        // 加载保存的文本
        fetch('/api/text')
            .then(r => r.json())
            .then(result => {
                if (result.success && result.data) {
                    elements.sharedText.value = result.data;
                    updateCharCount();
                }
            })
            .catch(console.error);
        
        console.log('LAN Drop & Sync Pro 初始化完成');
        
        // 初始化新功能
        initPreviewModal();
        initKeyboardShortcuts();
        requestNotificationPermission();
        initFolderUpload();
    }

    // ============ 文件预览功能 ============
    
    /**
     * 支持预览的文件类型
     * - image: 图片（浏览器原生支持）
     * - pdf: PDF文档（iframe预览）
     * - video: 视频（video标签）
     * - audio: 音频（audio标签）
     * - text: 文本/代码文件（fetch后显示）
     */
    const PREVIEWABLE = {
        image: ['jpg', 'jpeg', 'png', 'gif', 'webp', 'svg', 'bmp', 'ico'],
        pdf: ['pdf'],
        video: ['mp4', 'webm', 'ogg'],
        audio: ['mp3', 'wav', 'ogg', 'aac', 'flac', 'm4a'],
        text: [
            // 纯文本
            'txt', 'log', 'md', 'markdown',
            // 配置文件
            'json', 'xml', 'yaml', 'yml', 'toml', 'ini', 'conf', 'cfg',
            // 代码文件
            'js', 'ts', 'jsx', 'tsx', 'py', 'java', 'c', 'cpp', 'h', 'hpp',
            'css', 'scss', 'sass', 'less', 'html', 'htm',
            'sh', 'bash', 'zsh', 'bat', 'cmd', 'ps1',
            'sql', 'db', 'sqlite',
            'go', 'rs', 'rb', 'swift', 'kt', 'kts',
            'php', 'rb', 'lua', 'pl', 'pm',
            'r', 'rmd', 'dart', 'scala', 'clj', 'cljs',
            'vue', 'svelte', 'astro'
        ]
    };
    
    /**
     * 获取文件类型
     */
    function getFileType(filename) {
        const ext = filename.split('.').pop().toLowerCase();
        for (const [type, extensions] of Object.entries(PREVIEWABLE)) {
            if (extensions.includes(ext)) {
                return type;
            }
        }
        return null;
    }
    
    /**
     * 初始化预览模态框
     */
    function initPreviewModal() {
        const modal = document.getElementById('previewModal');
        const closeBtn = document.getElementById('previewClose');
        
        if (closeBtn) {
            closeBtn.addEventListener('click', closePreview);
        }
        
        if (modal) {
            modal.addEventListener('click', (e) => {
                if (e.target === modal) {
                    closePreview();
                }
            });
        }
    }
    
    /**
     * 打开文件预览
     */
    async function openPreview(filename) {
        const fileType = getFileType(filename);
        if (!fileType) {
            showNotification(t('previewNotSupported'), 'warning');
            return;
        }
        
        const modal = document.getElementById('previewModal');
        const mediaContainer = document.getElementById('previewMedia');
        const filenameEl = document.getElementById('previewFilename');
        
        if (!modal || !mediaContainer) return;
        
        const fileUrl = `/api/files/download/${encodeURIComponent(filename)}?preview=true`;
        
        // 清空之前的内容
        mediaContainer.innerHTML = '';
        
        // 根据文件类型创建预览元素
        switch (fileType) {
            case 'image':
                const img = document.createElement('img');
                img.src = fileUrl;
                img.alt = filename;
                mediaContainer.appendChild(img);
                break;
                
            case 'pdf':
                const iframe = document.createElement('iframe');
                iframe.src = fileUrl;
                mediaContainer.appendChild(iframe);
                break;
                
            case 'video':
                const video = document.createElement('video');
                video.src = fileUrl;
                video.controls = true;
                video.style.maxWidth = '100%';
                video.style.maxHeight = '80vh';
                mediaContainer.appendChild(video);
                break;
                
            case 'audio':
                const audio = document.createElement('audio');
                audio.src = fileUrl;
                audio.controls = true;
                mediaContainer.appendChild(audio);
                // 添加文件名显示
                const audioLabel = document.createElement('div');
                audioLabel.className = 'audio-label';
                audioLabel.textContent = filename;
                mediaContainer.insertBefore(audioLabel, audio);
                break;
                
            case 'text':
                // 文本文件需要fetch内容后显示
                try {
                    showNotification(t('loadingContent'), 'info');
                    const response = await fetch(fileUrl);
                    if (!response.ok) {
                        throw new Error(t('loadFileFailed'));
                    }
                    const content = await response.text();
                    
                    const pre = document.createElement('pre');
                    pre.className = 'text-preview';
                    pre.textContent = content;
                    mediaContainer.appendChild(pre);
                } catch (error) {
                    console.error('加载文本文件失败:', error);
                    showNotification(t('loadFileFailed') + ': ' + error.message, 'error');
                    return;
                }
                break;
        }
        
        if (filenameEl) {
            filenameEl.textContent = filename;
        }
        
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
    
    /**
     * 关闭文件预览
     */
    function closePreview() {
        const modal = document.getElementById('previewModal');
        const mediaContainer = document.getElementById('previewMedia');
        
        if (modal) {
            modal.classList.remove('active');
        }
        
        // 停止媒体播放
        if (mediaContainer) {
            const media = mediaContainer.querySelector('video, audio');
            if (media) {
                media.pause();
                media.src = '';
            }
            mediaContainer.innerHTML = '';
        }
        
        document.body.style.overflow = '';
    }

    // ============ 上传进度条功能 ============
    
    /**
     * 创建文件上传进度项
     */
    function createUploadProgressItem(filename, fileId) {
        const item = document.createElement('div');
        item.className = 'file-upload-progress';
        item.id = `upload-progress-${fileId}`;
        item.innerHTML = `
            <span class="file-name">${escapeHtml(filename)}</span>
            <div class="progress-bar">
                <div class="progress-fill" style="width: 0%"></div>
            </div>
            <span class="progress-percent">0%</span>
        `;
        return item;
    }
    
    /**
     * 更新上传进度
     */
    function updateUploadProgress(fileId, percent) {
        const item = document.getElementById(`upload-progress-${fileId}`);
        if (!item) return;
        
        const fill = item.querySelector('.progress-fill');
        const percentText = item.querySelector('.progress-percent');
        
        if (fill) {
            fill.style.width = `${percent}%`;
        }
        if (percentText) {
            percentText.textContent = `${percent}%`;
        }
    }
    
    /**
     * 移除上传进度项
     */
    function removeUploadProgressItem(fileId) {
        const item = document.getElementById(`upload-progress-${fileId}`);
        if (item) {
            item.classList.add('hiding');
            setTimeout(() => item.remove(), 300);
        }
    }

    // ============ 通知系统增强 ============
    
    /**
     * 请求浏览器通知权限
     */
    function requestNotificationPermission() {
        if ('Notification' in window && Notification.permission === 'default') {
            Notification.requestPermission();
        }
    }
    
    /**
     * 发送浏览器通知
     */
    function sendBrowserNotification(title, options = {}) {
        if ('Notification' in window && Notification.permission === 'granted') {
            const notification = new Notification(title, {
                icon: '/static/icon.png',
                badge: '/static/icon.png',
                ...options
            });
            
            notification.onclick = () => {
                window.focus();
                notification.close();
            };
            
            // 3秒后自动关闭
            setTimeout(() => notification.close(), 3000);
        }
    }

    // ============ 快捷键支持 ============
    
    /**
     * 初始化快捷键
     */
    function initKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl+S: 保存当前文本
            if (e.ctrlKey && e.key === 's') {
                e.preventDefault();
                const text = elements.sharedText?.value;
                if (text) {
                    sendTextUpdate(text);
                    showNotification(t('textSaved'), 'success');
                }
            }
            
            // Ctrl+Shift+C: 复制当前文本
            if (e.ctrlKey && e.shiftKey && e.key === 'C') {
                e.preventDefault();
                const text = elements.sharedText?.value;
                if (text) {
                    navigator.clipboard.writeText(text).then(() => {
                        showNotification(t('textCopiedClipboard'), 'success');
                    });
                }
            }
            
            // Escape: 关闭预览
            if (e.key === 'Escape') {
                const previewModal = document.getElementById('previewModal');
                if (previewModal?.classList.contains('active')) {
                    closePreview();
                }
            }
        });
        
        // 粘贴事件处理 - 支持粘贴文件
        document.addEventListener('paste', (e) => {
            const items = e.clipboardData?.items;
            if (!items) return;
            
            for (const item of items) {
                if (item.kind === 'file') {
                    const file = item.getAsFile();
                    if (file) {
                        e.preventDefault();
                        uploadFile(file);
                        showNotification(t('uploadingFile').replace('{}', file.name), 'info');
                        break;
                    }
                }
            }
        });
    }

    // 页面加载完成后初始化
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // 页面卸载时清理
    window.addEventListener('beforeunload', () => {
        stopHeartbeat();
        if (state.ws) {
            state.ws.close();
        }
    });

    // ============ 文件夹上传功能 ============
    
    /**
     * 初始化文件夹上传
     */
    function initFolderUpload() {
        const folderBtn = document.getElementById('folderUploadBtn');
        const folderInput = document.getElementById('folderInput');
        
        if (folderBtn && folderInput) {
            folderBtn.addEventListener('click', () => {
                folderInput.click();
            });
            
            folderInput.addEventListener('change', (e) => {
                const files = e.target.files;
                if (files.length > 0) {
                    handleFolderUpload(files);
                }
            });
        }
    }
    
    /**
     * 计算文件夹总大小
     */
    function calculateFolderSize(files) {
        let totalSize = 0;
        for (const file of files) {
            totalSize += file.size;
        }
        return totalSize;
    }
    
    /**
     * 格式化文件夹大小为人类可读格式
     */
    function formatFolderSize(bytes) {
        if (bytes < 1024) {
            return bytes + ' B';
        } else if (bytes < 1024 * 1024) {
            return (bytes / 1024).toFixed(2) + ' KB';
        } else if (bytes < 1024 * 1024 * 1024) {
            return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
        } else {
            return (bytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
        }
    }
    
    /**
     * 处理文件夹上传
     */
    async function handleFolderUpload(files) {
        if (state.isUploading) {
            showNotification(t('uploadingWait'), 'warning');
            return;
        }
        
        // 计算文件夹大小
        const folderSize = calculateFolderSize(files);
        
        // 检查是否需要显示进度条：总大小 > 20MB 或 文件数 >10
        const showProgress = (
            folderSize > CONFIG.PROGRESS_SIZE_THRESHOLD ||
            files.length > CONFIG.PROGRESS_FILE_COUNT_THRESHOLD
        );
        
        // 警告大文件夹（500MB）
        if (folderSize > CONFIG.SIZE_WARNING_THRESHOLD) {
            const formattedSize = formatFolderSize(folderSize);
            const warningMsg = t('folderSizeWarning').replace('{}', formattedSize);
            if (!confirm(warningMsg)) {
                return;
            }
        }
        
        state.isUploading = true;
        
        if (showProgress) {
            showUploadProgress();
            elements.progressText.textContent = t('folderUploadStart');
        }
        
        try {
            // 动态加载JSZip库
            if (typeof JSZip === 'undefined') {
                await loadJSZip();
            }
            
            // 创建ZIP文件
            const zip = new JSZip();
            let folderName = 'folder';
            
            // 获取文件夹名称
            if (files.length > 0) {
                const firstPath = files[0].webkitRelativePath || files[0].name;
                const pathParts = firstPath.split('/');
                if (pathParts.length > 0) {
                    folderName = pathParts[0];
                }
            }
            
            // 添加所有文件到ZIP
            for (const file of files) {
                const relativePath = file.webkitRelativePath || file.name;
                // 移除顶层文件夹名称，保留内部结构
                const pathInZip = relativePath.split('/').slice(1).join('/') || file.name;
                
                if (pathInZip) {
                    const content = await file.arrayBuffer();
                    zip.file(pathInZip, content);
                }
            }
            
            // 生成ZIP文件
            if (showProgress) {
                elements.progressText.textContent = t('uploadingZip');
            }
            const zipBlob = await zip.generateAsync({
                type: 'blob',
                compression: 'DEFLATE',
                streamFiles: true
            });
            
            // 创建带时间戳的文件名
            const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
            const zipFileName = `${folderName}_${timestamp}.zip`;
            
            // 上传ZIP文件
            const formData = new FormData();
            formData.append('file', zipBlob, zipFileName);
            formData.append('client_id', state.clientId);
            formData.append('device_name', state.deviceName);
            
            const response = await fetch('/api/files/upload', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (result.success) {
                const fileCount = files.length;
                showNotification(t('folderUploadComplete').replace('{}', zipFileName).replace('{}', fileCount), 'success');
                renderFileList(result.files || []);
            } else {
                throw new Error(result.message || t('uploadFailed'));
            }
        } catch (error) {
            console.error('Folder upload failed:', error);
            showNotification(t('folderUploadFailed').replace('{}', error.message), 'error');
        } finally {
            state.isUploading = false;
            if (showProgress) {
                hideUploadProgress();
            }
        }
    }
    
    /**
     * 动态加载JSZip库（使用本地副本，支持离线使用）
     */
    async function loadJSZip() {
        // 如果已经加载过，直接返回
        if (typeof JSZip !== 'undefined') {
            return Promise.resolve();
        }
        return new Promise((resolve, reject) => {
            const script = document.createElement('script');
            script.src = '/static/jszip.min.js';
            script.onload = resolve;
            script.onerror = () => reject(new Error('无法加载JSZip库'));
            document.head.appendChild(script);
        });
    }

    // 导出函数供外部使用
    window.LANDropSync = {
        openPreview,
        closePreview,
        showNotification,
        sendBrowserNotification,
        handleFolderUpload
    };

})();
