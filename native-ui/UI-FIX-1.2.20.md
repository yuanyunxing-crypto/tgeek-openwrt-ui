# V1.2.20 MosDNS 仓库修复

仅内置 TGEEK MosDNS 改为新仓库动态查询，默认最新正式版，手动选择 RC 或最近 30 个 Release 中带有效 SHA256 的历史版本。下载时重新核对 GitHub API 资产 digest，复用下载校验和 /tmp 暂存，不执行脚本。API 不可用或缺少摘要时失败关闭，不回退到未知版本。其他内置应用、PVE、拓扑、原版 MosDNS 不改。实机下载待验证。
