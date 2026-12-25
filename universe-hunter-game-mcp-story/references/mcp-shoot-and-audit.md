# 分镜校验、实拍抽帧与重拍

## 1. 分镜 JSON 结构与时序规则

分镜文件与 `export_replay`、`examples/mcp_director.py` 完全兼容：

```json
{
  "version": 1,
  "setup": {
    "seed": 16,
    "mode": "studio",
    "actors": [
      {"seat": 1, "hero": "sola", "skin": "dawn", "level": 12, "gold": 5000, "position": [-12.3, -11.6]},
      {"seat": 2, "hero": "brin", "level": 10, "gold": 5000, "position": [-10.9, -11.3]},
      {"seat": 3, "hero": "ice", "skin": "frost", "level": 12, "gold": 5000, "position": [-13.8, -12.0]},
      {"seat": 4, "hero": "knight", "level": 12, "gold": 5000, "position": [-9.5, -10.9]},
      {"seat": 5, "hero": "page", "level": 10, "position": [-58.0, 31.0]}
    ]
  },
  "batches": [
    {
      "expected_tick": 1,
      "ticks": 430,
      "cues": [
        {"at": 0, "seat": 1, "action": {"op": "face", "direction": [0.06, 0.998]}},
        {"at": 0, "seat": 1, "action": {"op": "shot", "with_seat": 2, "height": 1.45, "offset": [0.1, 2.5, 7.4], "fov": 42}},
        {"at": 2, "seat": 5, "action": {"op": "say", "voice": "silent", "speaker": "", "text": "剧集片名", "duration": 40}}
      ]
    }
  ]
}
```

### 关键校验约束
- **帧率与批次推进**：`30 tick = 1 秒`。初始状态 `tick = 1`；调用 `advance(ticks = N)` 后 `tick` 变为 `1 + N`，下一批 `expected_tick` 必须等于当前 `tick`。每批 `ticks` 范围 `1..1800`，单批最多 `1024` 条 `cues`。
- **动作窗口不越界**：`at` 从 `0` 开始（执行帧为 `当前 tick + 1 + at`）。同一批内的 `move`、`wasd`、`fly`、`say`、`emote`、`viseme`、`perform` 以及 `shot` 的 `transition` 和 `duration`，均须满足 `at + duration <= ticks`，否则整批被拒绝。
- **台词文本规范**：`say.text` 最多 120 字，`speaker` 最多 24 字，不得包含控制字符或 `[]<>{}\`。`sola`（`dawn`）的中文台词会走 TIFA 强制对齐（`--oov-handling raise`），使用标准现代汉语常用字与标点，避免罕见生僻拟声字。

## 2. 使用 `story_helper.py` 三步标准流水线

在 `vibe-game` 仓库根目录执行（脚本只依赖 Python 3 标准库）：

### 准备工作：检查离线语音环境
首次需要高自然度离线神经配音时，确认 `target/tts` 已通过 `sh art/astra/speech/setup_tts.sh` 就绪（含 `CosyVoice2-0.5B` 与 `Kokoro-82M`）；若机器未装离线模型，`game-mcp` 会自动兜底使用本机 `/usr/bin/say`。若包含 `sola`（`dawn`）中文口型戏，确认 `target/dawn-sync` 已通过 `sh art/astra/speech/setup.sh` 就绪。

### 第一步：实测离线 TTS 帧长（`tts`）
合成成片时，若语音自然时长超过 `say.duration` 的 2 倍会直接报错失败，超过 1 倍会自动加速。先按目标引擎运行（默认 `--tts auto` 优先 `cosyvoice`，也可指定 `--tts kokoro` 或 `--tts system`）：

```sh
tool="$HOME/.codex/skills/vibe-game-mcp-story/scripts/story_helper.py"
python3 "$tool" tts examples/my_story.json
python3 "$tool" tts --tts kokoro examples/my_story.json
```

核对每句台词的自然 `natural_ticks`，将分镜中的 `duration` 设为 `natural_ticks + 5~8`，并在相邻两句间留 `2~6 tick` 呼吸间隔，保证原速自然发声且字幕不重叠。

### 第二步：2 秒无渲染模拟预演与遮挡预检（`dryrun`）
不要跳过预演直接启动耗时的 GPU 录制！先跑：

```sh
python3 "$tool" dryrun examples/my_story.json
```

确认输出满足：
1. 每批 `bad_reports=[]`（无 `skill unavailable`、`disabled` 或购买失败）；
2. 所有演员期末血量 `hp == max_hp`（无防御塔/野怪/兵线偷袭）；
3. 无旁白误挂 `dawn` 席位告警、无对白重叠告警、无近景镜头前方其他演员遮挡告警。

### 第三步：单会话实拍与全镜头自动抽帧（`shoot`）
每次使用一个**全新的英文/数字/下划线名称**（`target/movies/<名称>` 已存在时会拒绝覆盖）。默认使用 `cosyvoice`（缺失时依次回退 `kokoro`、`system`），也可加 `--tts kokoro` 切换极速离线配音。录制期间保持窗口不被手动关闭或缩放：

```sh
python3 "$tool" shoot examples/my_story.json --movie my_story_01
# 或切换轻量极速 Kokoro 离线引擎：
python3 "$tool" shoot examples/my_story.json --movie my_story_kokoro_01 --tts kokoro
```

脚本会在同一个 `game-mcp` 连接中完成推进、等待 `render_movie` 结束（检查输出中的 `tts_engine` 确认实际配音引擎），并自动在每句台词和关键切镜的中点调用 `movie_frame` 导出 `target/movies/my_story_01/inspect_XXXX.jpg`。

## 3. 抽帧人工审看清单与重拍闭环

**严禁只看命令退出码为 0 就交付！** 必须实际打开/读取导出的 `inspect_*.jpg` 逐张核查：

| 检查项 | 常见症状 | 修复办法 |
| --- | --- | --- |
| **特写被挡** | 画面被其他角色肩甲、裙摆或大体型模型糊住（如多人跳水坑后站到主角 `+z` 前方） | 在群戏移动时让各席位横向 `x` 错开，或把特写相机 `offset` 移到无人的斜侧并同步调整角色 `face` |
| **背身/侧后脑说话** | 角色刚走完 `wasd` 或放完 `cast`，转身背对相机说台词 | 在移动结束或施法后摇结束帧（如 `+12~16 tick`）补一条朝向相机的 `face` |
| **群像出画** | 双人或四人同框时最左/最右演员被画面边缘切掉一半 | 改用最左与最右两席做 `seat` + `with_seat` 取中点，或适当增大 `offset.z` 与 `fov`（`42~47`） |
| **化龙时机过早** | `knight` 过早开 `R` 化龙，导致后续需要人形态表情的镜头变成巨龙 | 将人形态表情对手戏排在前面，把 `R` 化龙留给高潮或终场大全景 |
| **视频流完整性** | 需要进一步做恒定帧率与音轨解码校验 | 可配合 `vibe-game-hero-skin/scripts/check_take.py` 校验总帧数、分辨率与音轨 |

发现任何一处构图瑕疵后，修改分镜 JSON，先跑 2 秒 `dryrun` 确认新坐标，再用新目录名（如 `my_story_02`）重拍并复检受影响帧。交付前删除临时 `inspect_*.jpg` 与作废旧版目录，保持交付目录干净。
