# 捏脸滑块与五官款式

滑块均为顶层数字，例如 {"eyeSize":1.08}。不要把滑块写进 face，face 本身是一个款式 ID。下表默认值为中性位置。超出范围会被截到边界。

|字段|含义|最小|默认|最大|
|---|---|---|---|---|
|faceWidth|脸宽|0.85|1|1.15|
|faceHeight|脸高|0.85|1|1.15|
|chinCurve|下巴弧度|-1|0|1|
|cheekSize|苹果肌大小|0.5|1|1.5|
|cheekTint|苹果肌深浅|-1|0|1|
|eyeSize|眼睛大小|0.8|1|1.2|
|eyeSpacing|眼睛间距|-1|0|1|
|eyeOffsetY|眼睛上下|-1|0|1|
|underEyeSize|卧蚕大小|0.5|1|1.5|
|underEyeTint|卧蚕深浅|-1|0|1|
|browSize|眉毛大小|0.8|1|1.2|
|browCurve|眉毛弯度|-1|0|1|
|browOffsetY|眉毛上下|-1|0|1|
|noseSize|鼻子大小|0.75|1|1.25|
|noseProjection|鼻梁挺度|-1|0|1|
|noseOffsetY|鼻子上下|-1|0|1|
|mouthSize|嘴巴大小|0.75|1|1.25|
|mouthOffsetY|嘴巴上下|-1|0|1|

## 脸型 · face（36）

|ID|名称|
|---|---|
|oval|鹅蛋成女脸|
|jade|青羽 · 柔颊尖颌|
|heart|精致瓜子脸|
|soft|甜美圆润脸|
|cool|清冷御姐脸|
|silver_wave|银澜 · 柔尖下颌|
|diamond|菱形 · 高颧尖颌|
|pear|梨形 · 窄颊宽颌|
|short_square|短方 · 宽颌短庭|
|oblong|长方 · 平颊长颌|
|slim_oval|长椭圆 · 窄颊长庭|
|apple|苹果 · 丰颊短颌|
|inverted_triangle|倒三角 · 收颊尖颌|
|short_heart|短心形 · 宽颊小尖颌|
|wide_oval|宽椭圆 · 饱满长弧|
|petite_round|小圆 · 窄颊短庭|
|willow_leaf|柳叶 · 纤颊长尖颌|
|peach_pit|桃核 · 丰颊长尖颌|
|moon_disc|满月 · 宽颊圆下庭|
|tall_square|长方阔面 · 宽颊长颌|
|short_pear|短梨 · 窄颊短宽颌|
|long_pear|长梨 · 窄颊长宽颌|
|almond_kernel|杏仁 · 窄颊短尖颌|
|fan_shell|扇贝 · 宽颊短斜颌|
|olive|橄榄 · 平颊长收颌|
|pebble|卵石 · 平颊短圆颌|
|soft_trapezoid|柔梯形 · 平颊阔下颌|
|short_kite|短风筝 · 凸颊锐尖颌|
|narrow_rectangle|窄方 · 瘦颊直下颌|
|teardrop|水滴 · 柔颊长尖颌|
|chestnut|栗子 · 丰颊短收颌|
|broad_shield|宽盾 · 阔颊饱满颌|
|slender_spindle|纺锤 · 纤颊细下颌|
|lantern|灯笼 · 丰颊长圆颌|
|small_shovel|短铲 · 收颊方下颌|
|long_bell|长钟 · 平颊微宽长颌|

## 眼睛 · eyes（36）

|ID|名称|
|---|---|
|almond|微挑杏眼|
|honey|青羽 · 蜜糖琥珀瞳|
|sun_amber|日翎 · 琥珀金瞳|
|moon_almond|月影紫瞳 · 柔弧眼尾|
|round|灵动圆瞳|
|phoenix|清冷丹凤眼|
|droopy|无辜下垂眼|
|silver_wave|银澜 · 蓝灰杏眼|
|willow_leaf|柳叶细长眼|
|kitten|圆弧猫眼|
|sleepy|慵懒半垂眼|
|peach|含笑桃花眼|
|fawn|幼鹿垂圆眼|
|level|平展长眼|
|sparrow|雀鸟小圆眼|
|lynx|猞猁斜挑眼|
|crescent_smile|弦月笑眼|
|lotus_petal|莲瓣杏眼|
|falcon|隼翼锐眼|
|puppy|幼犬圆垂眼|
|ribbon|丝带长眼|
|lantern_round|灯笼圆眼|
|swallow_tail|燕尾翘眼|
|dew_drop|露珠小杏眼|
|arched_bridge|拱桥弯眼|
|still_water|静水平眸|
|bellflower|风铃垂眼|
|chestnut|栗仁短眼|
|ginkgo|银杏扇眼|
|heron|苍鹭细眼|
|seal|海豹柔圆眼|
|sickle|镰月斜眼|
|reed_leaf|芦叶垂梢眼|
|bead|珠扣小圆眼|
|tiger|虎目阔眼|
|half_moon|半月平睑眼|

## 眉毛 · brows（33）

|ID|名称|
|---|---|
|arch|柔弯柳叶眉|
|straight|平直一字眉|
|sword|英气上扬剑眉|
|soft|楚楚微垂轻眉|
|silver_wave|银澜 · 柔峰眉|
|crescent|新月细弓眉|
|silkworm|卧蚕浓眉|
|flying|飞扬长眉|
|ink_dash|短墨平眉|
|gull_wing|鸥翼挑峰眉|
|sweeping_willow|垂柳长眉|
|silk_thread|游丝细平眉|
|brushstroke|斜锋浓眉|
|reed_blade|芦叶斜眉|
|needle_tip|针锋短挑眉|
|falcon_wing|鹰翼高挑眉|
|swallow_tail|燕尾细挑眉|
|broad_saber|横刀阔眉|
|silk_ribbon|绢带平眉|
|bean_leaf|豆叶短眉|
|bamboo_slip|竹简细短眉|
|rain_willow|雨柳八字眉|
|petal_drop|落瓣短垂眉|
|silk_slope|斜丝细垂眉|
|heron_neck|鹭颈回弯眉|
|moon_gate|月门圆拱眉|
|peach_bud|桃蕾细拱眉|
|distant_hill|远山长坡眉|
|kite_peak|纸鸢尾峰眉|
|cloud_hook|云钩翘尾眉|
|shallow_boat|扁舟浅弧眉|
|moth_wing|蛾翼短峰眉|
|brush_flick|顿笔扬尾眉|

## 嘴巴 · mouth（33）

|ID|名称|
|---|---|
|cherry|樱桃小口|
|plump|饱满嘟嘟唇|
|smile|天生微笑唇|
|thin|清冷薄唇|
|silver_wave|银澜 · 弓形唇|
|rosebud|玫瑰花苞唇|
|ribbon|舒展缎带唇|
|petal|花瓣厚唇|
|crescent|弯月笑唇|
|dewdrop|水滴下丰唇|
|upper_full|上丰短唇|
|wistful|微垂柔唇|
|level_full|平直丰唇|
|fine_dash|一字细唇|
|button|豆粒小圆唇|
|willow_smile|柳梢细笑唇|
|falling_leaf|垂叶细长唇|
|peach_smile|蜜桃丰笑唇|
|small_frown|微蹙小口|
|silk_fan|扇面下丰唇|
|long_upper|长弓上丰唇|
|pursed_pearl|含珠微垂唇|
|little_crescent|小月牙笑唇|
|heavy_bow|垂弓上丰唇|
|lotus_cup|莲盏下丰笑唇|
|quiet_oval|平口椭圆唇|
|soft_pout|绒瓣厚垂唇|
|swept_bow|扬弓上丰笑唇|
|broad_pout|宽幅下垂丰唇|
|short_dash|短横薄唇|
|round_grin|圆瓣小笑唇|
|level_drop|平线坠珠唇|
|broad_grin|舒展宽笑唇|

## 耳朵 · ears（30）

|ID|名称|
|---|---|
|human|精致人耳+晶坠|
|elf|修长精灵耳|
|fae|双翼妖精耳|
|fox|绒毛灵狐耳|
|button|小巧圆耳|
|shell|扇贝招风耳|
|willow|柳叶长耳|
|teardrop|水滴垂珠耳|
|petal|花瓣宽轮耳|
|close_set|贴颊窄耳|
|pebble|鹅卵石耳|
|almond_leaf|杏叶耳|
|bellflower|风铃花耳|
|folded_rim|折边耳|
|long_bead|长珠耳|
|gingko|银杏扇耳|
|crescent_rim|弦月耳|
|reed|芦苇穗耳|
|maple|枫叶齿耳|
|double_pearl|双珠耳|
|arrowhead|箭镞耳|
|high_peak|高峰尖耳|
|hammer|横槌耳|
|oar|船桨耳|
|cloud_rim|云卷耳|
|lantern|灯笼耳|
|kite|菱鸢耳|
|ribbon|飘带耳|
|lotus_bud|莲苞耳|
|scallop|浪齿耳|
