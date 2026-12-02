# Mega Man 3 Improvement 简体中文补丁

针对 kuja killer 的 **Mega Man 3 Improvement 3.1 美版**制作的开场汉化，当前版本 **v0.1.1-alpha**。

已翻译新增开场的 13 页剧情。标题、音效测试、选关、武器名称、结局与制作人员表仍为原文。这不是全游戏汉化版，也不是 Capcom 或原改版作者的官方项目。

## 从原版依次应用两个补丁

准备干净的 `Mega Man 3 (USA).nes`（游戏数据 CRC32 **603AAA57**）和作者发布的 Improvement 3.1 美版 IPS 或原始 ZIP：

```sh
python3 tools/build.py '/path/to/Mega Man 3 (USA).nes' \
  --improvement-patch '/path/to/Megaman 3 Improvement Ver 310.zip' \
  --output '/path/to/Mega Man 3 Improvement 3.1 zh-CN.nes'
```

脚本先验证美版原始数据，再应用 Improvement，最后构建中文开场；只生成最终 ROM，保留原文件。仅依赖 Python 3 标准库。输出必须与输入不同。

若已准备好干净基底生成的 Improvement 3.1 美版，可省略 `--improvement-patch`。也可以使用普通 IPS 工具对该版本应用 `patches/intro-zh-CN-v0.1.1.ips`。中文 IPS 不能直接用于原版游戏、日版、旧 Alpha 或普通汉化版。

## 本版修复

- 修复换句前旧文字短暂变成下一页字形的问题：在文字脚本实际入队时锁存可见页号，不再直接使用提前递增的剧情页号。
- 使用新确认的标准美版基底重新生成，开场结束后能够进入标题。先前非标准 ROM 上的黑屏不再复现。

## 实现

- 开场维持原有页数和演出时序，每页两行，每行最多十个 16×16 中文字。
- 每页独立分配 2 KiB 点阵字库，使用原改版空闲 CHR 区域。
- 开场专用 IRQ 字库切换跳转到固定 PRG bank 空闲区，在开场模式下逐帧恢复插图字库；离开开场后保留原有恢复条件。
- 通过 `$07FD` 锁存实际入队的文本页；开场 VRAM 命令只占 `$0780-$07DC`，不覆盖此锁存值。
- 修改开场文本指针和数据，保留图片、关卡、战斗逻辑及关卡共用字体。
- `assets/intro.zh-CN.json` 可编辑译文，`assets/unifont-subset.json` 保存所需字形。

## 验证范围

已使用 Mesen ARM64 核心连续运行新基底构建的版本，覆盖 13 页中文开场、图片过渡及标题画面。换页跟踪确认页号递增时，字库仍保留旧页，直到新脚本入队。未完成通关测试。

校验值（完整带 iNES 文件头文件的 SHA-256）：

| 文件 | SHA-256 |
| --- | --- |
| 本次使用的干净美版 | `eddbe571cf0a201ba9d090fbace9843c9c9dd4053051649f2575b088752f4675` |
| 应用 Improvement 3.1 后 | `5cc7ba03711e528f4496d93fc3a702504e4b37b95d416f871b5c24b4795830b6` |
| 应用中文 v0.1.1 后 | `1f4cc46e657929c5b6ef4ec76aff858e87820296e837820b2b273f0e2075f108` |

## 来源与许可

- 原改版：[Mega Man 3 Improvement](https://www.romhacking.net/hacks/992/)，作者 kuja killer 等。作者在 3.1 包内说明允许公开使用及用于后续 Mega Man 3 / Rockman 3 改版；这不等于原改版拥有 MIT 许可。
- 中文字形：GNU Unifont 15.1.05 子集，采用 SIL OFL 1.1，详见 `assets/FONT-NOTICE.md` 和 `assets/OFL.txt`。
- 本仓库新增 Python 代码及中文译文采用 MIT 许可；原游戏、原改版及字体分别遵循各自权利和许可。

仓库不包含原版或修改后的完整 ROM，也不包含上游补丁包或 Windows 编辑器。
