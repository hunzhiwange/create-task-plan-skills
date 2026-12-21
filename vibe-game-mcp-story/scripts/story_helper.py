#!/usr/bin/env python3
"""Helper for vibe-game MCP storyboarding: TTS timing, fast dry-run + occlusion audit, and movie shooting."""

import argparse
import base64
import itertools
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

SYSTEM_VOICE_MAP = {
    "tingting": "Tingting",
    "zf_xiaoyi": "Tingting",
    "zf_xiaobei": "Tingting",
    "meijia": "Meijia",
    "zf_xiaoxiao": "Meijia",
    "zf_xiaoni": "Meijia",
    "eddy": "Eddy (中文（中国大陆）)",
    "zm_yunjian": "Eddy (中文（中国大陆）)",
    "zm_yunxi": "Eddy (中文（中国大陆）)",
    "zm_yunxia": "Eddy (中文（中国大陆）)",
    "zm_yunyang": "Eddy (中文（中国大陆）)",
}


def resolve_local_tts_engine(requested: str) -> tuple[str, Path]:
    base = Path(os.getenv("YUNQUE_TTS_DIR", "target/tts")).resolve()
    py = base / "env/bin/python"
    worker = Path("art/astra/speech/tts.py").resolve()

    def ready(eng: str) -> bool:
        return (
            py.is_file()
            and worker.is_file()
            and subprocess.run(
                [str(py), str(worker), "--base", str(base), "--engine", eng, "--check"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            ).returncode
            == 0
        )

    pref = requested
    if pref == "auto":
        env_pref = os.getenv("YUNQUE_TTS", "auto").strip().lower()
        if env_pref in ("cosyvoice", "kokoro", "system"):
            pref = env_pref

    if pref == "system":
        return "system", base
    if pref == "kokoro":
        return ("kokoro" if ready("kokoro") else "system"), base
    if ready("cosyvoice"):
        return "cosyvoice", base
    if ready("kokoro"):
        return "kokoro", base
    return "system", base


def find_ffmpeg():
    env = os.getenv("YUNQUE_FFMPEG")
    if env:
        return env
    bundled = Path("target/ffmpeg")
    if bundled.is_file():
        return str(bundled)
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise RuntimeError("未找到 ffmpeg（请设置 YUNQUE_FFMPEG 或在项目根目录准备 target/ffmpeg）")


def iter_lines(script):
    tick = 1
    for b_idx, batch in enumerate(script.get("batches", []), 1):
        for c_idx, cue in enumerate(batch.get("cues", [])):
            act = cue.get("action", {})
            if act.get("op") == "say":
                at = cue.get("at", 0)
                yield {
                    "batch": b_idx,
                    "cue": c_idx,
                    "start_tick": tick + 1 + at,
                    "at": at,
                    "batch_ticks": batch["ticks"],
                    "seat": cue["seat"],
                    "speaker": act.get("speaker"),
                    "voice": act.get("voice", "tingting"),
                    "prompt": act.get("prompt"),
                    "instruct": act.get("instruct"),
                    "text": act["text"],
                    "duration": act["duration"],
                }
        tick += batch["ticks"]


def cmd_tts(args):
    script = json.loads(args.script.read_text(encoding="utf-8"))
    ffmpeg = find_ffmpeg()
    engine, tts_base = resolve_local_tts_engine(args.tts)
    print(f"使用语音引擎测算时长: {engine} (requested={args.tts})")
    all_lines = list(iter_lines(script))
    issues = 0
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        if engine in ("cosyvoice", "kokoro"):
            req = []
            for idx, item in enumerate(all_lines):
                if item["voice"] == "silent":
                    continue
                req.append({
                    "index": idx,
                    "text": item["text"],
                    "voice": item["voice"],
                    "speaker": item["speaker"] or "",
                    "prompt": item["prompt"],
                    "instruct": item["instruct"],
                    "out": str(td / f"{idx}.wav"),
                })
            if req:
                rf = td / "req.json"
                rf.write_text(json.dumps(req, ensure_ascii=False), encoding="utf-8")
                subprocess.run([
                    str(tts_base / "env/bin/python"),
                    str(Path("art/astra/speech/tts.py").resolve()),
                    "--base", str(tts_base),
                    "--engine", engine,
                    "--request", str(rf),
                ], check=True)

        for idx, item in enumerate(all_lines, 1):
            v = item["voice"]
            if v == "silent":
                print(f"#{idx:02d} [B{item['batch']} @{item['start_tick']:4d}] silent      "
                      f"plan={item['duration']:3d} | {item['text']}")
                continue
            if engine in ("cosyvoice", "kokoro"):
                audio_path = td / f"{idx - 1}.wav"
            else:
                sys_voice = SYSTEM_VOICE_MAP.get(v)
                if not sys_voice:
                    raise ValueError(f"未知音色: {v}")
                txt = td / "line.txt"
                audio_path = td / "line.aiff"
                txt.write_text(item["text"], encoding="utf-8")
                subprocess.run(["/usr/bin/say", "-v", sys_voice, "-r", "185",
                                "-f", str(txt), "-o", str(audio_path)], check=True)
            pcm = subprocess.check_output([
                ffmpeg, "-nostdin", "-loglevel", "error",
                "-i", str(audio_path), "-ac", "1", "-ar", "24000", "-f", "s16le", "-"
            ])
            natural = (len(pcm) // 2 + 799) // 800
            ratio = natural / max(1, item["duration"])
            flag = "OK"
            if ratio > 2.0:
                flag = "FAIL(>2.0x)"
                issues += 1
            elif ratio > 1.05:
                flag = f"FAST({ratio:.2f}x)"
            spk = item["speaker"] if item["speaker"] is not None else f"seat{item['seat']}"
            print(f"#{idx:02d} [B{item['batch']} @{item['start_tick']:4d}] {v:11s} "
                  f"natural={natural:3d} plan={item['duration']:3d} {flag:12s} | {spk}: {item['text']}")
    if issues:
        print(f"发现 {issues} 句台词超过 2 倍速上限，请增加对应 duration。", file=sys.stderr)
        return 1
    return 0


class McpClient:
    def __init__(self, server=None):
        cmd = [server] if server else ["cargo", "run", "--quiet", "--features", "mcp", "--bin", "game-mcp"]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.ids = itertools.count(1)
        self.request("initialize", {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "vibe-story-helper", "version": "1.0"},
        })
        self.request("notifications/initialized", {}, notify=True)

    def request(self, method, params, notify=False):
        msg = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            msg["id"] = next(self.ids)
        print(json.dumps(msg), file=self.proc.stdin, flush=True)
        if notify:
            return None
        for line in self.proc.stdout:
            resp = json.loads(line)
            if "id" not in resp:
                continue
            if resp["id"] != msg["id"] or "error" in resp:
                raise RuntimeError(resp)
            return resp["result"]
        raise RuntimeError("game-mcp 提前关闭了标准输出")

    def call(self, tool, **arguments):
        res = self.request("tools/call", {"name": tool, "arguments": arguments})
        if res.get("isError"):
            raise RuntimeError(f"{tool} 调用失败: {res['content']}")
        return res["structuredContent"]

    def close(self):
        if self.proc.stdin and not self.proc.stdin.closed:
            self.proc.stdin.close()
        rc = self.proc.wait(timeout=10)
        if rc:
            raise RuntimeError(f"game-mcp 退出码异常: {rc}")


def audit_static(script, allow_overlap=False):
    warnings = []
    actors = {a["seat"]: a for a in script.get("setup", {}).get("actors", [])}
    dawn_enabled = any(a.get("skin") == "dawn" and a.get("hero") == "sola" for a in actors.values())
    dawn_seats = {s for s, a in actors.items() if dawn_enabled and a.get("hero") == "sola"}

    spoken = []
    for item in iter_lines(script):
        if item["at"] + item["duration"] > item["batch_ticks"]:
            warnings.append(f"Batch {item['batch']} 台词越界: at={item['at']} + duration={item['duration']} > {item['batch_ticks']}")
        if item["voice"] != "silent" and item["seat"] in dawn_seats and item["speaker"] in ("旁白", ""):
            warnings.append(f"tick {item['start_tick']} 旁白台词挂在了曦羽席位 seat {item['seat']} 上，会误触发主角口型！")
        if item["voice"] != "silent":
            spoken.append(item)

    if not allow_overlap:
        spoken.sort(key=lambda x: x["start_tick"])
        for a, b in zip(spoken, spoken[1:]):
            end_a = a["start_tick"] + a["duration"]
            if end_a > b["start_tick"]:
                warnings.append(
                    f"对白重叠: '{a['text'][:14]}' (结束于 {end_a}) 与 '{b['text'][:14]}' (开始于 {b['start_tick']})"
                )
    return warnings


def check_closeup_occlusion(actors_state, subject_seat, offset_xz):
    if not subject_seat or not offset_xz:
        return []
    by_seat = {a["seat"]: a for a in actors_state if "position" in a}
    subj = by_seat.get(subject_seat)
    if not subj:
        return []
    vx, vz = offset_xz
    dist = math.hypot(vx, vz)
    if dist < 0.2 or dist > 3.6:
        return []
    ux, uz = vx / dist, vz / dist
    sx, sz = subj["position"]
    hits = []
    for seat, other in by_seat.items():
        if seat == subject_seat:
            continue
        ox, oz = other["position"]
        rx, rz = ox - sx, oz - sz
        along = rx * ux + rz * uz
        across = abs(rx * (-uz) + rz * ux)
        if 0.15 < along < dist + 0.45 and across < 0.95:
            hits.append(f"seat {seat} ({other['hero']}) 位于 seat {subject_seat} 近景镜头连线上 "
                        f"(前方 {along:.2f}m, 横偏 {across:.2f}m)")
    return hits


def cmd_dryrun(args):
    script = json.loads(args.script.read_text(encoding="utf-8"))
    warnings = audit_static(script, allow_overlap=args.allow_overlap)
    listed_seats = [a["seat"] for a in script.get("setup", {}).get("actors", [])]

    client = McpClient(args.server)
    try:
        state = client.call("start_game", **script["setup"])
        print(f"开局成功: tick={state['tick']}, 受检演员席位={listed_seats}")
        for b_idx, batch in enumerate(script["batches"], 1):
            closeups = []
            for cue in batch.get("cues", []):
                act = cue.get("action", {})
                if act.get("op") == "shot" and not act.get("with_seat"):
                    off = act.get("offset")
                    if off:
                        closeups.append((cue.get("at", 0), cue["seat"], (off[0], off[2])))
                    elif act.get("preset") == "close_up":
                        closeups.append((cue.get("at", 0), cue["seat"], (0.0, 3.1)))
            b_copy = dict(batch)
            b_copy.setdefault("expected_tick", state["tick"])
            state = client.call("advance", **b_copy)
            bad = [r for r in state["reports"] if r["result"] not in ("submitted", "购买成功")]
            if bad:
                warnings.append(f"Batch {b_idx} 存在异常执行报告: {bad}")
            print(f"\n--- Batch {b_idx} 结束 @ tick {state['tick']} ({(state['tick']-1)/30:.2f}s) ---")
            for a in state["actors"]:
                if a["seat"] in listed_seats:
                    items = [x for x in a.get("items", []) if x]
                    pos = [round(x, 2) for x in a.get("position", [])]
                    print(f"  seat {a['seat']:2d} ({a['hero']:8s}) pos={pos} "
                          f"hp={a.get('hp')}/{a.get('max_hp')} items={items}")
                    if a.get("hp", 0) < a.get("max_hp", 0):
                        warnings.append(f"Batch {b_idx} seat {a['seat']} 受到伤害 ({a.get('hp')}/{a.get('max_hp')})，请检查是否靠近防御塔/兵线/野怪或跨阵营误伤")
            for at_off, subj_seat, off_xz in closeups:
                for occ in check_closeup_occlusion(state["actors"], subj_seat, off_xz):
                    warnings.append(f"Batch {b_idx} (at={at_off}) 近景遮挡风险: {occ}")
    finally:
        client.close()

    if warnings:
        print("\n=== 预演告警 ===", file=sys.stderr)
        for w in warnings:
            print(" -", w, file=sys.stderr)
        return 1 if args.strict else 0
    print("\n预演全部通过：0 异常指令、0 掉血、0 对白冲突、0 遮挡告警。")
    return 0


def pick_sample_ticks(script, total_frames):
    samples = set()
    tick = 1
    for batch in script.get("batches", []):
        for cue in batch.get("cues", []):
            act = cue.get("action", {})
            at = cue.get("at", 0)
            start = tick + 1 + at
            if act.get("op") == "say":
                mid = min(total_frames, start + max(1, act["duration"] // 2))
                samples.add(mid)
            elif act.get("op") == "shot":
                samples.add(min(total_frames, start + max(4, act.get("transition", 0) + 6)))
        tick += batch["ticks"]
    return sorted(t for t in samples if 1 <= t <= total_frames)


def cmd_shoot(args):
    script = json.loads(args.script.read_text(encoding="utf-8"))
    client = McpClient(args.server)
    try:
        state = client.call("start_game", **script["setup"])
        for idx, batch in enumerate(script["batches"], 1):
            b_copy = dict(batch)
            b_copy.setdefault("expected_tick", state["tick"])
            state = client.call("advance", **b_copy)
            bad = [r for r in state["reports"] if r["result"] not in ("submitted", "购买成功")]
            print(f"Batch {idx} -> tick {state['tick']}, bad_reports={bad}", flush=True)

        render_kwargs = {"name": args.movie, "keep_frames": args.keep_frames}
        if args.tts:
            render_kwargs["tts"] = args.tts
        job = client.call("render_movie", **render_kwargs)
        last = -1
        while job["state"] == "rendering":
            cap = job.get("captured", 0)
            if cap != last:
                last = cap
                print(f"Rendering {cap} / {job['frames']}", flush=True)
            time.sleep(2.5)
            job = client.call("movie_status", name=args.movie)
        if job["state"] != "done":
            raise RuntimeError(f"渲染失败: {json.dumps(job, ensure_ascii=False)}")

        print("成片输出完成:", json.dumps(job, ensure_ascii=False), flush=True)
        out_dir = Path(job["directory"])
        ticks = args.ticks or pick_sample_ticks(script, job["frames"])
        for t in ticks:
            res = client.request("tools/call", {"name": "movie_frame", "arguments": {"name": args.movie, "tick": t}})
            blk = res["content"][0]
            if blk.get("type") != "image":
                raise RuntimeError(f"抽帧 tick={t} 失败: {res}")
            (out_dir / f"inspect_{t:04d}.jpg").write_bytes(base64.b64decode(blk["data"]))
        print(f"已导出 {len(ticks)} 张抽检画面至 {out_dir}/inspect_*.jpg: {ticks}", flush=True)
    finally:
        client.close()
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_tts = sub.add_parser("tts", help="按目标语音引擎(cosyvoice/kokoro/system)实测各句台词自然帧数")
    p_tts.add_argument("script", type=Path)
    p_tts.add_argument("--tts", choices=("auto", "cosyvoice", "kokoro", "system"), default="auto")

    p_dry = sub.add_parser("dryrun", help="无渲染快速跑完 game-mcp 模拟，核对走位、购装、血量与近景遮挡")
    p_dry.add_argument("script", type=Path)
    p_dry.add_argument("--server", help="可选独立 game-mcp 可执行文件路径")
    p_dry.add_argument("--allow-overlap", action="store_true", help="允许刻意安排的多人同时说话")
    p_dry.add_argument("--strict", action="store_true", help="有预演告警时返回非零退出码")

    p_shoot = sub.add_parser("shoot", help="通过 game-mcp 渲染有声成片并自动按台词/切镜中点导出抽检图")
    p_shoot.add_argument("script", type=Path)
    p_shoot.add_argument("--movie", required=True, help="新输出目录名（英文、数字、下划线或短横线）")
    p_shoot.add_argument("--server", help="可选独立 game-mcp 可执行文件路径")
    p_shoot.add_argument("--keep-frames", action="store_true", help="保留无字幕原始 PNG 序列帧")
    p_shoot.add_argument("--tts", choices=("auto", "cosyvoice", "kokoro", "system"), help="指定离线配音引擎（默认 auto 优先 cosyvoice）")
    p_shoot.add_argument("--ticks", type=int, nargs="*", help="自定义抽帧列表；省略则自动覆盖所有台词与切镜")

    args = ap.parse_args()
    if args.cmd == "tts":
        return cmd_tts(args)
    if args.cmd == "dryrun":
        return cmd_dryrun(args)
    if args.cmd == "shoot":
        return cmd_shoot(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
