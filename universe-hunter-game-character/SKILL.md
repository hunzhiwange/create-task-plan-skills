---
name: universe-hunter-game-character
description: 在宇宙猎人游戏的 vibe-game 仓库中使用 Chara Studio 角色生成器，查询当前体型、配色、发型、服装和英雄目录，按种子生成男女角色，复制与调整 JSON 配方，筛选变体并导出 GLB 和预览图。适用于角色资产制作，独立英雄皮肤接入和对局操作另行处理。
---

# 宇宙猎人游戏角色生成

## 参数和套系索引

先用实时目录确认可用的预设和款式，再查阅技能内的对应资料。用户指定套系时以原配为起点，保留未要求修改的部分。要混搭时按槽位选 ID，区分整套发型与分件后发。

|需要查什么|技能内资料|
|---|---|
|全部配方字段、头部来源、20 项身体比例、7 个显示开关、外部挂件|[参数手册](references/parameters.md)|
|青羽、日翎、月华浮梦、夜合，男女体型、预设配色、常用瞳色|[套系与预设](references/presets.md) · [四套原配 JSON](references/sets.json)|
|18 个捏脸滑块，36 种脸型、36 种眼睛、33 种眉毛、33 种嘴巴、30 种耳朵|[捏脸与五官](references/features.md)|
|前后发、完整发型、发饰、服装、武器与性别筛选|[穿搭目录](references/equipment.md)|
|200 位英雄的中文名和 targetHero|[英雄名册](references/heroes.md)|
|16 个实时控件、表情、手指和风动通道|[预览与通道](references/preview.md)|

## 命令与版本核对

在含有 `art/astra/chara-gen.mjs` 的游戏仓库根目录执行。当前机器的仓库在 `/Users/xiangmin/worker/code/vibe-game`。使用 Node.js 和该仓库 art/astra 的依赖。命令随技能提供，仅在当前 shell 添加路径。如果从源码目录使用技能，把路径换成当前 SKILL.md 同级的 scripts 目录。

```bash
export PATH="$HOME/.agents/skills/universe-hunter-game-character/scripts:$PATH"
universe-hunter-game character schema
```

schema 每次读取当前工作区的 catalog、faceControls、defaults。素材新增后直接重新查询。加 `--face-source anime_boy` 可查看与男性卡通兼容的发型、服装和体型，以及男性默认配方。目录没有对应 ID 的概念图暂不可选。男女共用 `archetype: "anime_female"`，由 `faceSource` 选择头部来源。其他母模板走各自的生成路径。

## 生成与精修

random 的 --count 默认为 1，--seed 接受字符串。标准输出是配方数组，种子写入标准错误。export 接受 --recipe 和 --out。

在新目录保存候选，避免覆盖旧配方。示例中的种子用于复现，用户希望每次不同就省略 --seed 并记录标准错误输出中的种子。

```bash
mkdir -p target
work=$(mktemp -d target/characters.XXXXXXXX)
universe-hunter-game character random --seed 42 --count 4 > "$work/recipes.json"
```

脚本逐个调用 randomRecipe 生成候选，并在选中的体型基准上微调肢体、颈部和脸部参数。用完整配方复现最终造型，种子只能复现同一版本的初始候选。

生成男性时为 random 加 `--face-source anime_boy`。复制已有男性角色时，深拷贝导出的角色 JSON 或 `manifest.characters[].recipe`，赋予新 ID，保留 `faceSource: "anime_boy"`，再改用户指定的字段。将现有角色改成男性时，按 [男性配方](references/parameters.md#男性配方与复制) 同步处理体型、发型和服装。

- 有明确约束时，在导出前用 JSON 操作逐项写入指定值。例如银发蓝眼可修改 palette.hair 与 palette.iris，保留其余配色。完整配方里的显式颜色和身体数值会覆盖预设。
- 局部变体从原配方深拷贝，每个副本赋予唯一 id，只改用户指定的字段。脸部滑块位于顶层，体型位于 body。按 faceControls 和 art/astra/chara-parts.mjs 的 normalizeRecipe 确认范围。对照原配方检查锁定字段。
- 每个 id 只用英文字母、数字、下划线和连字符。输入可为单份配方或非空数组。

## 导出与筛选

```bash
universe-hunter-game character export --recipe "$work/recipes.json" --out "$work/models"
```

输出目录应为已有父目录下的新目录。导出失败时保留配方和错误信息，修正后使用新目录，避免把部分产物当成完整结果。核对 manifest.json 的数量、实际配方和文件，尤其注意非法素材 ID 可能回退到默认值。

需要视觉筛选时查看 contact_sheet.png，按 manifest.characters 顺序对应角色，再打开单人 PNG 检查脸、发型和服装。图片看不到的角度或动作不作结论。交付所选角色的 GLB、JSON 和预览路径，说明未满足的约束。导出不会自动接入游戏名册。
