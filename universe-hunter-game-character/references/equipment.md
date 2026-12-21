# 发型、发饰、服装与武器

自由搭配使用分件后发。整套发型也写入 backHair，自带前发，编辑器隐藏独立前发及发饰选择。要显示独立槽位，切回分件并检查 visibility。服装和武器分别选择，名称相似不代表自动绑定。

实时目录随工作区更新。头部来源 `anime_boy` 使用男性与中性发型和服装，其他头部来源使用女性与中性款。服装和前后发不兼容时，导出会换成兼容款，需核对 manifest 中的最终 ID。

```bash
universe-hunter-game character schema | jq '.catalog | {frontHairs, backHairs, outfits}'
universe-hunter-game character schema --face-source anime_boy | jq '.catalog | {frontHairs, backHairs, outfits}'
universe-hunter-game character schema --face-source anime_boy | jq '.catalog.backHairs[] | select(.complete)'
```

## 前发 · frontHair（7）

|ID|名称|
|---|---|
|side_swept|斜分刘海+长侧鬓|
|blunt_hime|齐刘海+公主切|
|center_part|八字气质中分|
|sun_fringe|日翎 · 外翻羽状刘海|
|moon_fringe|月华 · 中心花瓣刘海|
|silk_part|弧光偏分 · 层叠碎发|
|airy_wisps|轻盈空气碎刘海|

## 分件后发 · backHair（6）

|ID|名称|
|---|---|
|long_wave|披肩柔顺长卷发|
|sun_pony|日翎 · 银青高马尾|
|moon_cascade|月华 · 半束及膝长发|
|high_ponytail|灵动高马尾|
|twin_tails|俏皮双马尾|
|short_bob|利落内扣波波短发|

## 整套发型 · backHair

当前目录有 54 套完整发型，`complete: true` 标识整套。男性兼容款包括琥珀短发 `amber_tousle`、凌风高马尾 `samurai`、复古背头 `pompadour` 和中性狼尾 `wolf_cut`。女性完整发型包含 30 套 `world_` 世界发型。概念图目录 `concepts/male-hair` 中的图片需要有对应的实时目录 ID 才能用于配方。

## 发饰 · accessory（7）

|ID|名称|
|---|---|
|feather_gem|双羽蓝宝发饰|
|sun_coronet|日翎 · 镂空金轮朱绸|
|moon_diadem|月华 · 弦月蓝莲簪|
|jasmine_pin|夜合花簪 · 金叶流苏|
|ribbon_bow|丝缎蝴蝶结|
|star_tiara|星辉小冠冕|
|none|无发饰|

## 服装与素体 · outfit

当前目录有 117 个选项，含女性 52、男性 45、中性 20。男性示例有铜铃匠 `bell_smith`、云帆领航员 `cloud_airman`、霜原巡护员 `frostland_ranger`。中性 `base_body` 可预览基础素体，`visibility.outfit` 控制服装显隐。四套原配的服装 ID 见[套系与预设](presets.md)。

## 武器与空手 · weapon（45）

|ID|名称|
|---|---|
|astral_staff|星辉月轮法杖|
|sun_scepter|日翎 · 琉璃羽杖|
|jade_sword|流云仙剑|
|crystal_orb|灵枢星盘宝珠|
|none|空手 / 无武器|
|bellhammer|铜铃战锤|
|compass_rapier|罗盘刺剑|
|koi_glaive|锦鲤长刀|
|cloud_fan|青羽风扇|
|moon_ring|玉月环刃|
|lantern_staff|琥珀灯杖|
|swallow_bow|飞燕弓|
|coral_trident|珊瑚三叉戟|
|kiln_gauntlet|金缮拳套|
|silk_whip|朱绸长鞭|
|tide_anchor|潮汐锚锤|
|sun_daggers|曜阳双匕|
|crane_scythe|白鹤长镰|
|ink_brush|泼墨战笔|
|reed_flute|鸣玉战笛|
|meteor_flail|流星链枷|
|tortoise_shield|玄甲盾|
|mirror_grimoire|镜页魔典|
|magnolia_axe|玉兰双刃斧|
|star_parasol|星图战伞|
|tide_shell_saber|潮汐贝壳弯刀|
|ember_ceramic_maul|余烬陶瓷巨锤|
|orbital_brass_ring|星轨黄铜环刃|
|celadon_bamboo_spear|青瓷竹节长枪|
|amber_hive_gauntlet|琥珀蜂巢拳套|
|eclipse_fan|月蚀折扇|
|cedar_antler_bow|雪松鹿角弓|
|jellyglass_staff|水母玻璃法杖|
|sundial_shield|日晷塔盾|
|skywhale_scythe|云鲸骨镰|
|thunder_fork|雷雨音叉戟|
|peacock_plume_sword|孔雀尾羽剑|
|reef_coral_trident|礁红珊瑚三叉戟|
|firefly_lantern_flail|萤火提灯链枷|
|basalt_axe|玄武岩巨斧|
|flying_fish_boomerang|飞鱼回旋镖|
|spirit_bell_pestle|铜铃镇魂杵|
|glacier_rapier|冰川水晶刺剑|
|rosevine_whip|蔷薇藤鞭|
|stardust_grimoire|星砂魔导书|
