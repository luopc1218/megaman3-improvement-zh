# 上游来源、授权说明与署名

## Mega Man 3 Improvement 3.1

- 原项目：https://www.romhacking.net/hacks/992/
- 作者：kuja killer；原包另列 Mike [401K4svwHuWM] @ 5ch Remodelling Rockman Thread。
- 版本：3.1，更新记录日期 2025-05-10。
- 本项目构建使用原包中的美版 `Megaman3 Improvement.ips`，未使用日版补丁。
- 上游美版 IPS 原样收录于 `vendor/megaman3-improvement-3.1-usa.ips`，用于复现整合构建，不包含完整游戏或原包中的 Windows 编辑器。
- 上游 IPS SHA-256：`2f06aab8374bd5f0aba84dd3b267529f3c605c3ebd3d376b0e4d6a73f7ae0ecc`。

作者在原始 `Megaman 3 Improvement.rtf` 中说明：

> This is free for public use, and any future mega 3/rock 3 romhacks.

本整合补丁基于该公开使用及后续改版说明发布，不将这一说明改写为 MIT、GPL 或其他上游未指定的标准开源许可。本仓库未找到或纳入原项目的完整可构建汇编源码，因此不能宣称“Improvement 的全部源码已开源”。

原项目更新说明还为开场和底层改进列出 PStart、MegaManUSA、Thanatos-Zero、Puresabe、Rock5easily、Quantam 等贡献者。本项目保留这些贡献者的署名，不声称独立创作了原版改良功能。完整原始署名与更新记录请查原项目发布包。

## 本项目的许可边界

- 新增 Python 工具、中文译文与新增文档：MIT，见 `LICENSE`。
- GNU Unifont 子集：SIL OFL 1.1，见 `assets/FONT-NOTICE.md` 与 `assets/OFL.txt`。
- Improvement 的原始改动：保留上游作者权利，依据上述使用说明整合。
- 原游戏、画面、音乐、角色、公司标识和原游戏代码：不因本项目而获得 MIT 许可。

整合 IPS 是游戏数据的差分文件，不是完整游戏。仓库和 Release 不上传完整 ROM；使用者自行准备匹配的原版文件。
