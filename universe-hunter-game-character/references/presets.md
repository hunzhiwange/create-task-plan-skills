# 完整套系、体型与配色

[可直接导出的四套 JSON 配方](sets.json) 按下表顺序排列。取单套时复制对应对象。套系名用于检索，没有独立的 set 字段。四套原配均为空手，日翎如需羽杖可另选 sun_scepter。

|套系|配方 ID|英雄|后发|服装|体型|配色|
|---|---|---|---|---|---|---|
|青羽（编辑器初始）|chara_bina_jade|bina|jade_bob|sun_regalia|sun_dancer|jade_ink|
|日翎|chara_bina_solstice|bina|sun_pony|sun_regalia|sun_dancer|sun_jade|
|月华浮梦|chara_vela_moondream|vela|moon_cascade|moon_weave|slender|moon_porcelain|
|夜合|chara_vela_jasmine|vela|long_wave|jasmine_silk|slender|lilac_jasmine|

## 体型 bodyPreset

女款 25 套，男款 20 套。下表保留五款原有女款的参考值。新增预设同时定义全臂粗细 `armThickness` 和全腿粗细 `legThickness`。男女切换由 `faceSource` 控制。男性默认 `male_balanced`，还可选 `male_swimmer`、`male_powerlifter` 等。

完整比例和 ID 从实时目录读取。第二条命令只列男性体型。

```bash
universe-hunter-game character schema | jq '.catalog.bodies'
universe-hunter-game character schema --face-source anime_boy | jq '.catalog.bodies'
```

要用所选预设的全部比例，让 `bodyPreset` 提供默认值，只在 `body` 写入需要覆盖的字段。

|id|label|height|bust|waist|hip|legRatio|shoulder|
|---|---|---|---|---|---|---|---|
|slender|标准修长少女|1|1|0.96|1|1|1|
|sun_dancer|日翎 · 舞者身形|1|1.12|1.04|1.13|1.02|1.1|
|petite|娇小玲珑少女|0.92|0.86|0.92|0.92|0.95|0.93|
|tall|高挑长腿御姐|1.07|1.08|0.94|1.05|1.05|1.04|
|curvy|丰盈曲线成女|1.02|1.22|0.89|1.18|1.01|1.01|

## 配色 palettePreset

男女共用 50 套。下表保留原有 9 套供查阅。完整七色值从实时目录读取。

```bash
universe-hunter-game character schema | jq '.catalog.palettes'
```

palette 使用 #RRGGBB。skin 肤色、hair 发色、iris 瞳色、lip 唇色、primary 主色、secondary 辅色、accent 点缀色。只改 `palettePreset` 时，旧配方中仍显式填写的颜色会继续生效。特定素材可能自带固定颜色。

|id|label|skin|hair|iris|lip|primary|secondary|accent|
|---|---|---|---|---|---|---|---|---|
|moonlight_gothic|月银夜礼服 · 钴蓝|#fde0d4|#d5dbe8|#3b7df2|#d8433e|#191920|#efe2b2|#2395d8|
|jade_ink|青羽 · 墨蓝与琥珀|#ffe1c9|#303145|#e68a40|#cb7668|#212842|#faeedb|#394767|
|sun_jade|日翎 · 象牙金与孔雀青|#ffe2ce|#eee6e4|#df983b|#d98776|#363443|#f5e9dd|#267e82|
|moon_porcelain|月华浮梦 · 银瓷靛蓝|#fae6df|#e8e3f3|#9184c4|#d3979b|#34304f|#eeeaf4|#8583bf|
|lilac_jasmine|夜合花 · 银藤紫|#ffe4db|#cbbdd4|#9b79b1|#d98f92|#382b40|#f2e6df|#ac85c8|
|sakura_dream|樱粉浅春|#ffe4da|#f3c6d3|#a653c8|#e45c78|#35283c|#fbe5ec|#f28bb2|
|azure_star|冰蓝星辉|#fce3dc|#e6effa|#2dc6e8|#d65269|#1a274d|#cce8ff|#63e5ff|
|crimson_plum|绯红墨梅|#fbe0d2|#26232d|#d93848|#c92e3a|#2b1620|#f3d8b6|#e44d5c|
|emerald_elf|翠森精灵|#fde5d8|#efe2b8|#34b87a|#df5c53|#1d382d|#f4ecd2|#5be0a3|

## 编辑器常用瞳色 palette.iris

|名称|颜色|
|---|---|
|墨黑|#292634|
|栗棕|#83513a|
|琥珀|#df983b|
|翡翠|#34b87a|
|蓝灰|#587697|
|海蓝|#3b7df2|
|浅紫|#9184c4|
|绯红|#d93848|
