# UE5 蓝图跑酷系统规格

本仓库提供蓝图跑酷系统的纯文本复现规范。
核心模块面向 `UE 5.4` 及更新版本的第三人称蓝图模板。
系统支持抓边，侧移和攀越等动作。

## 交给执行代理

1. 将整个仓库交给代理。
2. 让代理先读[模块清单](ai/manifest.json)和[执行协议](ai/00_execution_protocol.md)。
3. 使用 `core_default` 预设在 Manny 模板上构建核心系统。
4. 使用 `full_with_lyra` 预设在独立的 Lyra 项目中追加集成。

合订入口见[完整规格](ai/FULL_SPEC.md)。
资产准备见[资产替换清单](human/ASSET_REPLACEMENT.md)。
编辑器读回和试玩检查见各模块的 `VERIFY` 小节。
