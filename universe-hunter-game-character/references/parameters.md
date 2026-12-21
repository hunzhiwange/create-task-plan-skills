# 角色参数手册

适用于技能的 `character export --recipe`。输入为单个 JSON 对象或非空数组。可从 [四套配方](sets.json) 复制一个对象，或直接导出整份数组。下表默认值取自空配方的 normalizeRecipe()，编辑器启动用青羽，二者不同。

## 身份、头部与部件

|字段|默认或必填|取值和效果|
|---|---|---|
|id|技能导出必填|仅英文字母、数字、下划线、连字符。批内忽略大小写后唯一，避开 manifest、contact_sheet 和其他角色的 -icon 文件名。|
|archetype|anime_female|当前技能唯一母模板，男女共用。western_female 和 silver_female 属于其他生成路径，不能作为本命令的母模板。|
|targetHero|sola|[英雄名册](heroes.md) 中的骨骼与动作 ID。缺少对应 GLB 时烘焙回退到 sola。|
|faceSource|省略|普通模块化头。可显式填 silver_wave 或 anime_boy，详见下文。|
|face / eyes / brows / mouth / ears|oval / almond / arch / cherry / human|依次为脸、眼、眉、嘴、耳的款式 ID，见[五官款式](features.md)。|
|frontHair / backHair / accessory|side_swept / long_wave / feather_gem|前发、后发或整套发型、头饰。整套发型填入 backHair。|
|outfit / weapon|plaid_gothic / astral_staff|服装和武器。base_body 为基础素体，none 为空手。见[穿搭目录](equipment.md)。|
|bodyPreset / palettePreset|女款 slender、男款 male_balanced / moonlight_gothic|见[体型和配色](presets.md)。也可用 body.preset、palette.preset，顶层预设优先。|
|body / palette|按预设补齐|嵌套对象，逐字段覆盖预设。只换预设时删去不想保留的旧显式值。|
|visibility|各项 true|布尔对象，键为 head、body、frontHair、backHair、accessory、outfit、weapon。仅布尔 false 关闭对应槽位。|
|externalParts|[]|外部挂件数组，格式见下文。|

- 普通头要同时省略 faceSource 并避开 face=silver_wave。face 为 silver_wave 时会自动切换银澜头，除非明确指定 anime_boy。
- 银澜头使用 faceSource=silver_wave。编辑器首次切换时将 face、eyes、brows、mouth 均设为 silver_wave，ears 为 human。导出时仅指定来源不会自动将 face 改成银澜。未显式给色时肤、瞳、唇采用 #edc6bb、#587697、#c86670。
- 男性卡通使用 faceSource=anime_boy，支持脸型、眼睛、眉毛、嘴巴和耳朵五类款式，以及 18 项捏脸比例。导出保留 DawnFace 的 25 个表情形态键。
- hiddenParts 不由此母模板的 normalizeRecipe 保留。款式表的几何系数是素材内部数据，不能用配方任意覆盖。

## 男性配方与复制

编辑器在「五官」选择「男性卡通」。男女沿用同一个 `anime_female` 母模板，当前角色的性别决定「身材」、发型和服装可选项。切换性别时，编辑器为同一角色在当前会话中分别记忆男女身材。

- 原样复制男性角色时，取烘焙后的单人 JSON 或 `manifest.characters[].recipe`，深拷贝后只换唯一的 `id`，保留 `faceSource`、各选项和显式 `body`、`palette`。做局部变体时在副本上改指定字段。
- 转成男性时，先取 `character schema --face-source anime_boy` 的兼容目录和 `defaults`。将 `faceSource` 改为 `anime_boy`，从男性目录选 `bodyPreset`，同步核对 `frontHair`、`backHair`、`outfit`。要套用新体型就移除原来的 `body`，再补需要保留的比例。要用默认男脸时移除旧五官 ID 和脸部滑块。
- 男性默认五官是 `oval`、`almond`、`sword`、`thin`、`human`。工作室首次切换的肤、瞳、唇为 `#f9d2b5`、`#8f5328`、`#ac6450`。要固定这些颜色就在 `palette` 显式填写。男性导出将 `body.bust` 固定为 1，`body.bustShape` 固定为 0。

## 身体比例

以下字段均写入 body。数值以 1 为基准，胸形以 0 为基准。编辑器部分滑块比导出接受的范围窄。长度调整会影响关节位置和总身高。

|字段|含义|默认|导出范围|编辑器范围|
|---|---|---|---|---|
|height|身高|1|0.86–1.14|0.88–1.12|
|neckLength|颈长|1|0.8–1.2|同左|
|neckThickness|颈粗|1|0.8–1.2|同左|
|shoulder|肩宽|1|0.88–1.14|同左|
|shoulderThickness|肩厚|1|0.8–1.2|同左|
|armThickness|全臂粗细|1|0.75–1.25|同左|
|upperArmLength|上臂长度|1|0.85–1.15|同左|
|upperArmThickness|上臂粗细|1|0.8–1.2|同左|
|forearmLength|前臂长度|1|0.85–1.15|同左|
|forearmThickness|前臂粗细|1|0.8–1.2|同左|
|bust|胸部大小|1|0.78–1.32|0.8–1.28|
|bustShape|胸形|0|-1–1|同左|
|waist|腰围|0.96|0.76–1.24|0.78–1.2|
|hip|臀围|1|0.8–1.3|0.82–1.26|
|legRatio|腿长比例|1|0.9–1.1|0.92–1.08|
|legThickness|全腿粗细|1|0.75–1.25|同左|
|thighLength|大腿长度|1|0.85–1.15|同左|
|thighThickness|大腿粗细|1|0.8–1.2|同左|
|calfLength|小腿长度|1|0.85–1.15|同左|
|calfThickness|小腿粗细|1|0.8–1.2|同左|

## 挂件

每个 externalParts 元素支持以下字段。仅载入任务所需且来源可信的模型。

|字段|格式|行为|
|---|---|---|
|path|字符串|相对游戏仓库根目录的 GLB 路径。缺省跳过，文件不存在报错。|
|attachTo|字符串|Head 头、Torso 躯干、HandR 右手、HandL 左手。默认和未知值均用 Head。|
|offset|[x,y,z]|局部平移，默认 [0,0,0]|
|rotation|[x,y,z,w]|旋转四元数，默认 [0,0,0,1]|
|scale|数字|统一缩放，默认 1|

挂件刚性绑定到关节。复制网格和基础颜色，跳过原骨骼权重，不能依赖原材质贴图和动画随挂件导入。
