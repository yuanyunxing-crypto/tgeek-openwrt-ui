# V1.0.11

系统 → UI 品牌设置：独立上传 PNG/JPEG/WebP，前端转 PNG，后端校验大小、尺寸及 PNG 块 CRC，固定路径原子保存，优先于 Login Logo，顶部与 favicon 同源。不修改 Login 配置；恢复自动 Logo 时只删除 UI 自己的图片。图片公开访问属品牌素材用途。

25.12.6 x86_64 / kernel 6.12.112 / Docker 29.6.1 的 Firewall Fix V1.1.3 改为直接安装，单选并确认后固定 SHA256 校验、限定解包、原版预检、--apply、verify、fw4 check。可能重启 Docker 或重载防火墙；运行中容器由原安装器拒绝，不自动停止。保留原备份及日志。24.10 V1.4.8 涉及 OAF 和时间模块迁移，仍暂存，避免猜测 install-all/upgrade。其他系统不强制兼容。实机待验证。
