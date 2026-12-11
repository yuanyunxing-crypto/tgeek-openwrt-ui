# V1.0.6 Preview

- 终端页独立布局规则优先于 r50 内联紧凑布局，解除 height:0，按真实剩余窗口高度设置 max-height。少量设备自然展开，超出才滚动；保留展开状态和采集规则。
- Login、DDNS、WAN Guard：补充实际发布的 SHA256 锁定公钥，先在临时 keyring 验证 APK 及依赖，再导入发布者公钥安装。无签名绕过。
- GitHub HTTPS 超时依然需要可达网络；不会修改 DNS 或代理。Nikki、MosDNS、OAF 等组合包和 unsigned 设备分流 APK 尚未自动安装，不宣称全部完成。
