# 洛克人 3 Improvement 简体中文整合补丁

**Mega Man 3 Improvement 3.1 + 中文开场，一次打补丁。** 当前整合发行版：**v0.2.0-alpha**。

[下载整合补丁](https://github.com/luopc1218/megaman3-improvement-zh/releases/tag/v0.2.0-alpha) · [剩余汉化清单](docs/localization-inventory.md) · [上游与许可说明](UPSTREAM-NOTICE.md)

这是基于 kuja killer 的 Mega Man 3 Improvement 3.1 制作的社区汉化项目。目前完成新增开场的 **13 页剧情**和 **16×16 中文字库**。标题、密码、选关、武器、后续过场、结局及制作人员表尚未汉化，详见盘点清单。**这是开场汉化 Alpha，不是完整汉化版。**

v0.2.0 是整合发行和构建工具的版本：输出游戏内容与已验证的中文开场 v0.1.1 相同。

## 玩家使用：只应用一次整合 IPS

准备未修改的 **Mega Man 3 (USA).nes** 和 Release 中的：

```
MegaMan3-Improvement3.1-zhCN-v0.2.0-alpha.ips
```

使用 IPS 工具将它应用于原版 ROM 的副本，即得到包含 Improvement 和中文开场的版本。**不要先打 Improvement，也不要再叠加旧中文补丁。**

Release 附带 SHA-256 校验及构建清单。请使用以下完整 ROM 校验，不能仅凭文件名判断版本：

| 项目 | 要求 |
| --- | --- |
| 输入文件大小 | 393232 字节，包含 16 字节 iNES 文件头 |
| 输入完整文件 CRC32 | `452D8089` |
| 输入游戏数据 CRC32（不含文件头） | `603AAA57` |
| 输入完整文件 SHA-256 | `eddbe571cf0a201ba9d090fbace9843c9c9dd4053051649f2575b088752f4675` |
| 输出完整文件 SHA-256 | `1f4cc46e657929c5b6ef4ec76aff858e87820296e837820b2b273f0e2075f108` |

也可使用仓库自带的校验工具，无需安装第三方 Python 库：

```sh
python3 tools/apply.py '/path/to/Mega Man 3 (USA).nes' \
  --output '/path/to/Mega Man 3 Improvement zh-CN.nes'
```

它先校验原版、补丁和结果，只在全部匹配后写入新文件，不修改输入。

## 开发者：从译文与字库重建

仓库包含原始上游美版 IPS、汉化构建代码、中文译文、所需字形子集及许可说明。准备自行持有的匹配原版 ROM 后，可运行：

```sh
python3 tools/build.py '/path/to/Mega Man 3 (USA).nes' \
  --improvement-patch vendor/megaman3-improvement-3.1-usa.ips \
  --output '/path/to/Mega Man 3 Improvement zh-CN.nes' \
  --combined-patch '/path/to/combined.ips'
```

脚本顺序应用上游 Improvement，再从译文构建中文内容，最后生成针对原版的一次性整合 IPS。仅依赖 Python 3 标准库。输出必须与输入不同。

开发时还可用 `--patch '/path/to/intro-only.ips'` 生成仅供已应用 Improvement 版本使用的增量补丁；它与整合 IPS 的输入要求不同，玩家应优先使用整合版。

## 已实现与验证

- 汉化开场 13 页剧情，保留原有页数和演出时序，每页两行，每行最多十个 16×16 中文字。
- 使用空闲 CHR 区域；开场模式下恢复插图字库，不替换关卡共用字体。
- 在脚本实际入队时锁存可见页号，修复上一句提前变成下一页字形的问题。
- 在标准美版上构建后，已用 Mesen ARM64 核心确认开场、图片过渡和标题；用户确认当前开场效果正常。
- 整合 IPS 应用于原版后，与此前验证的分步构建结果逐字节相同。

尚未完成通关测试，其他模拟器和实机尚未验证。并不要求额外超频；Mesen 可先使用 Overclock None，是否解除精灵限制按个人偏好设置。

## 汉化路线

剩余项目不全是简单替换英文：主界面、过场和结局使用不同字符编码，部分文字直接组成图形，还涉及共享字库和定宽布局。

建议顺序：标题 / 密码 / 游戏结束 / 选关 → Boss 与武器 / 暂停菜单 → 后续过场与结局 → 制作人员职位及可选标题图形。详见 [汉化覆盖盘点](docs/localization-inventory.md)。

## 许可与署名

- 本仓库新增代码、中文译文和文档按 MIT 开源，见 `LICENSE`。
- GNU Unifont 字形子集按 SIL OFL 1.1 使用，见 `assets/FONT-NOTICE.md`、`assets/OFL.txt`。
- 原改版作者 kuja killer 等允许公开使用及后续 Mega Man 3 / Rockman 3 改版；上游 IPS 原样保存在 `vendor/`，不是 MIT 许可的源码，见 `UPSTREAM-NOTICE.md`。
- 未获得或纳入 Improvement 的完整可构建汇编源码；“开源”指本项目新增实现，不表示原游戏或整个 Improvement 被重新授权。

本项目与 Capcom、Nintendo 及上游作者无官方隶属关系。原游戏、图片、音乐、角色及公司标识的权利归各自权利人。仓库及 Release **不包含完整 ROM**。
