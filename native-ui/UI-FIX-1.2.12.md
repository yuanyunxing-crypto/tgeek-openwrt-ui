# TGEEK UI V1.2.12 — Logo 恢复与默认品牌

修复 LuCI E() 将 disabled:false 仍输出为布尔属性的问题，使用 DOM disabled 属性设置可用状态。有写权限且存在自定义 Logo 时启用恢复按钮，无写权限仍禁止，原 RPC ACL 不变。恢复仅删除 UI 独立图片；默认预览、顶部及 favicon 使用主题已有 TGEEK logo.svg（蓝色 T、橙色点缀），保留主机名。UI 不再自动继承登录插件图片，登录插件自身不修改。保留上传压缩、签名、所有其他功能。新增测试，实机验证待完成。
