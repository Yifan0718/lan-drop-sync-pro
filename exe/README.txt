LAN Drop Sync Pro v1.0.0 - 独立可执行版本
================================================

=== 下载 EXE ===

由于 EXE 文件较大（约 112MB），请从 GitHub Release 页面下载：

📥 **下载地址**: https://github.com/Yifan0718/lan-drop-sync-pro/releases/tag/v1.0.0

=== 使用方法 ===

1. 从上方链接下载 LANDropSyncPro.exe
2. 双击运行程序
3. 在界面中点击"启动服务"
4. 使用手机扫描二维码或在浏览器输入显示的地址

=== 系统要求 ===

- Windows 10 或更高版本
- 网络连接（局域网）

=== 注意事项 ===

1. 首次运行可能需要允许防火墙访问
2. 如遇到"Windows 已保护你的电脑"提示：
   - 点击"更多信息"
   - 点击"仍要运行"

=== 文件保存位置 ===

- 下载的文件保存在：用户目录/Downloads/landrop/
- 配置文件保存在：用户目录/.landrop/

=== 命令行参数 ===

LANDropSyncPro.exe [选项]

选项:
  --headless    无头模式（无GUI界面）
  --port PORT   指定端口号
  --debug       调试模式

示例:
  LANDropSyncPro.exe --headless --port 8080

=== 常见问题 ===

Q: 启动后无法访问？
A: 检查防火墙设置，确保允许程序通过防火墙。

Q: 手机无法连接？
A: 确保手机和电脑在同一个 WiFi 网络下。

Q: 如何查看日志？
A: 使用命令行启动并添加 --debug 参数。

=== 如遇问题 ===

如遇到问题，请使用源码版本：
1. 安装 Python 3.10+
2. 进入 source 目录
3. 运行: pip install -r requirements.txt
4. 运行: python main.py

================================================
版本: 1.0.0
