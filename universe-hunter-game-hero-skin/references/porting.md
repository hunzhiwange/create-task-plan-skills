# 从羲和迁移到另一个英雄

下文路径相对 vibe-game 仓库根目录。先看当前工作树和项目说明，按符号定位，路径变化时搜索调用方。目标是让新英雄也具备完整链路，保留羲和与旧皮肤行为。

## 查清真实接入点

```sh
git status --short
rg -n 'Dawn|dawn_seats|HeroId::Sola|Hero::Sola|"dawn"|"sola"' src tests examples
rg -n 'Dawn|Sola|羲和|曦羽' art/astra/README.md docs/mcp-cinema.md
```

确认中文名、内部英雄 ID、模型文件、皮肤 ID、分镜 seat 和运行时单位 ID 之间的映射。为目标英雄单独列出基准模型、骨骼层次与静止姿态、动画片段与时长、材质槽、武器和特效锚点、第一人称需求、变身形态、已有皮肤与本次输出路径。未提交的其他改动需保留。

| 环节 | 羲和样板入口 | 迁移时实际要做的事 |
|---|---|---|
| 角色与选人 | `src/view/skin.rs`、`src/hud/select.rs`、`src/session.rs` | 检查 HeroSkin、available、next、选中状态与 LineupSkins。限制正确的英雄与皮肤组合，检查旧皮切换、重复选择、重开一局和镜像阵容。原野仍是羲和默认，别给所有英雄开放同一套资源 |
| 导出 | `art/astra/dawn.mjs`、`dawn-face.mjs`、`dawn-hands.mjs`、`dawn-motion.mjs`、`dawn-occlusion.mjs` | 读取目标原模而不覆盖，单独生成新 GLB、头像与可复现源文件。适配关节索引、单位、地面、纹理图集、坐标轴和逆绑定矩阵。原画仅作造型和材质参考 |
| 绑定与动画 | `src/view/actors.rs`、`src/view/actors/dawn.rs`、`src/view/actors/dawn/cloth.rs` | 绑定头、眼、口、手和衣发。核对名称、形态键顺序与运行时权重长度。上帧附加姿态先清除，再叠加本帧表演并模拟布料。检查角色消失计时是否截断倒地，第一人称袖口与全身模型是否重复 |
| 着色 | `src/view/dawn_material.rs`、`assets/shaders/dawn.wgsl`、`src/view/astra_material.rs`、`src/view/camera.rs` | 检查 UV0、UV1、顶点色和材质分类。每个三角形的分类必须一致。隔离每个实例的材质和相机透明处理，确认引擎里真正绑定了扩展着色器。普通 GLB 查看器只能看保底外观 |
| 战斗表现 | `src/view/effects/astra/skin.rs`、`src/view/actors.rs`、角色专属效果和动作代码 | 逐招核对判定帧、手持点、发射点、命中方向、队伍识别、施法预警和遮挡。保持原技能逻辑，测试召唤物、变体或双持等实际拥有的机制 |
| 导演与录制 | `src/sim/director.rs`、`src/sim/director/{performance,state,playback,cinema}.rs`、`src/bin/movie/mod.rs` | 逐项核对演员合法性、选装、表演能力、回放恢复、音素对齐、轨道下标与角色驱动。检查 `src/view/actors/bars.rs` 的导演模式血条隔离 |

### 最容易漏掉的限制

- 羲和导出读取 `assets/astra/sola.glb` 和 `art/concepts/portraits/SolaDawn.png`，写入 `assets/astra/dawn/sola.glb`、`assets/ui/faces/dawn-sola.png`。1254 像素图集、Joint11、25 个面部通道、五个手指通道、228 个衣发控制点、15 段动作都是这个样板的数据。新英雄先测量，再选用合适的骨骼和预算。不得盲目全局替换 sola 或照抄索引。
- 样板里 `Track::dawn()`、`Game::dawn_seats()`、演出动作校验、回放时选择皮肤和电影对白对齐有羲和专属分支。只换 JSON 里的 hero 或只注册头像会导致拒绝分镜或无声无表情。新增支持时按角色、皮肤与席位判断能力，测试错误组合、同场两人和非目标英雄。不要让所有演员共用同一条表情或对白轨道。
- 检查材质是否通过 `load_internal_asset!` 内嵌。改 WGSL 后重新构建实际运行的游戏和拍摄程序，核对绝对路径、构建时间或摘要。复制过的录制程序也要更新。更改生成器后重新导出并检查 GLB、头像与资源根目录。只重跑分镜可能还在拍旧版本。
- 运行时镜头和战斗场景都要看。记录目标平台的顶点、三角面、关节、形态键、显存、单人及多角色帧耗时。重资产按实测做近景与战斗 LOD，注意过渡时眼口和武器不能跳变。只测桌面时明确移动端未验证。

## 工程验收

羲和基线可按需运行以下命令。改造其他英雄时增加该英雄对应测试，确认筛选实际命中。导出命令会写资源，仅在确实更新该皮肤时运行。对新皮肤保留独立导出入口。

```sh
node --test art/astra/test/dawn.test.mjs
target/dawn-sync/env/bin/python art/astra/speech/test_align.py
cargo test --offline --features mcp --lib --test desktop_assets --bin game-mcp -- dawn skin_glb_contract compressed_shoulder teammate_crossing bars::
cargo test --offline --features mcp --test director
cargo build --offline --bin vibe-game
cargo build --offline --features mcp --bin game-mcp
```

- 核对 glTF 校验、有效索引、归一化蒙皮、骨骼上限、形态键顺序和作用范围、动作切换复位、足部接地、材质分类、衣发控制点实际影响顶点。相同输入重复导出比较摘要，差异需定位。
- 验证新增皮肤可在选人、头像、全身预览、对局和回放中正确加载。比较原皮和新皮相同输入下的战斗状态。过肩、俯视、第一人称按角色支持范围检查。镜头测试包括遮挡、多人相交和贴近墙体。
- 所有回归通过后仍要在引擎中复拍。测试通过只能说明已覆盖的条件成立。
