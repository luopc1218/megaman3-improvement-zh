# Mega Man 3 Improvement 简体中文补丁

针对 kuja killer 的 **Mega Man 3 Improvement 3.1 美版**制作的实验性汉化，当前版本 **v0.1.0-alpha**。

目前仅翻译新增开场的 13 页剧情；标题、音效测试、选关、武器名称、结局与制作人员表仍为原文。这不是全游戏汉化版，也不是 Capcom 或原改版作者的官方项目。

## 使用

需要自行准备已经应用 Improvement 3.1 美版补丁的带 iNES 文件头 ROM。中文补丁不能直接用于原版游戏、日版或普通汉化版。

可用 IPS 补丁工具将 `patches/intro-zh-CN-v0.1.0.ips` 应用到 **Improvement 3.1 的副本**。推荐运行构建脚本，它会先检查依赖的代码位置和空闲区域，避免盲目修改不兼容文件：

```sh
python3 tools/build.py '/path/to/Mega Man 3 Improvement 3.1.nes' \
  --output '/path/to/Mega Man 3 Improvement 3.1 zh-CN.nes'
```

构建仅依赖 Python 3 标准库。输出必须与输入不同。

## 实现

- 开场维持原有页数和演出时序，每页两行，每行最多十个 16×16 中文字。
- 每页独立分配 2 KiB 点阵字库，使用原改版空闲 CHR 区域。
- 开场专用 IRQ 字库切换跳转到固定 PRG bank 的空闲区；在开场模式下逐帧恢复插图字库，离开开场后保留原有条件；不改关卡共用字体和战斗逻辑。
- 修改开场文本指针和文本数据，保留原有图片。
- `assets/intro.zh-CN.json` 可编辑译文，`assets/unifont-subset.json` 保存所需字形。

## 兼容性与状态

已通过 Mesen ARM64 核心直接运行并捕获 13 页中文开场；检查了代表页面的文字与插图。自动播放开场结束后，直接调用核心的测试出现黑屏，对未汉化基底运行相同流程也复现。该现象的原因尚未确定，不能宣称已验证标题过渡或完整游玩；用户此前确认基底在 RetroArch 中可正常运行。

开发基底来自用户提供的美版补丁试运行文件，其原始 ROM 校验未匹配标准 No-Intro 美版。因此目前仅确认这一基底的开场运行；不能保证所有标为 Improvement 3.1 的文件均兼容，也未完成通关测试。构建脚本检查关键字节，但不替代完整 ROM 校验。

已验证基底 SHA-256：

```
87906a522f129d6ee1def7f40fff85d876a0d7c75fbc7f3e3c9ac49e70b7d032
```

## 来源与许可

- 原改版：[Mega Man 3 Improvement](https://www.romhacking.net/hacks/992/)，作者 kuja killer 等。作者在 3.1 包内说明允许公开使用及用于后续 Mega Man 3 / Rockman 3 改版；这不等于原改版拥有 MIT 许可。
- 中文字形：GNU Unifont 15.1.05 子集，采用 SIL OFL 1.1，详见 `assets/FONT-NOTICE.md` 和 `assets/OFL.txt`。
- 本仓库新增 Python 代码及中文译文采用 MIT 许可。原游戏、原改版及字体分别遵循各自权利和许可。

仓库不包含原版或修改后的完整 ROM，也不包含上游补丁包或 Windows 编辑器。
