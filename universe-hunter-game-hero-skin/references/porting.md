# 打包并接入游戏

在 vibe-game 根目录参照 `art/chara-studio/README.md`。从工作台当前角色 JSON 或已确认配方的 `document`（schema 2）开始。英雄与底模分开选，例如粟惊秋是 `pippa`，她使用的墨璃底模是 `moli`。

- 新增独立皮肤用工作台「加入游戏」，或运行 `node art/astra/register-skin.mjs --recipe 角色.json --hero 英雄ID --id 新皮肤ID --name 皮肤名`。核对 `assets/astra/skins.json`、`assets/astra/<id>/<hero>.glb` 和 `assets/ui/faces/<id>-<hero>.png`。精修已有皮肤时沿用对应导出入口，不重复注册。
- 仅在明确更新星座默认装时，从 `art/astra/data/constellation-gnm/group-NN.json` 确认目标配方，将该组文件复制到临时目录 `target/skin/recipes/`，避免覆盖原组清单。用 `node art/astra/constellation-bake.mjs --recipe-dir target/skin/recipes --group group-NN --ids 英雄ID --out-assets target/skin/assets --qa-dir target/skin/qa` 单独导出。核对后只同步目标的配方、GLB、头像、身高和清单摘要，保留同组其他记录。
- 回读最终 GNM GLB。核对动作、蒙皮、武器、`GNM HairDrape`、两眼独立网格与眼骨、内嵌虹膜和衣发贴图。确认 `GNM Body.extras.targetNames` 的 25 个表情通道顺序和形变有效，含泪痕与消退。检查 `extras.gnmLandmarks` 的 114 点，包括 Google GNM 的 `head_sparse_68`、工作台补充的 22 个头面点和 24 个身体点。拆分手臂后复核图元、索引和权重。缺件先查 `art/astra/chara-human-export.mjs` 和注册脚本。独立骨架按各自模型约定处理。
