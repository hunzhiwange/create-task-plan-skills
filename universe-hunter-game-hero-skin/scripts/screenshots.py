#!/usr/bin/env python3
"""在 vibe-game 根目录运行。用游戏 MCP 直接截取六张皮肤 PNG。"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


START = 30  # Skip the spawn tick and let the actor settle before the first portrait.


def offset(degrees, distance=1, up=0):
    angle = math.radians(degrees)
    return [distance * math.sin(angle), up, distance * math.cos(angle)]


def arrange(client, args):
    actor = dict(seat=1, hero=args.hero, level=12, position=[-3.4, -4])
    catalog = client.call("catalog", hero=args.hero)
    expressive = args.hero != "knight"
    if args.skin:
        skin = next((s for s in catalog["skins"] if s["id"] == args.skin), None)
        if not skin:
            raise ValueError("该英雄未登记此皮肤，请核对 catalog")
        actor["skin"] = args.skin
        expressive = skin["expressive"]

    state = client.call("start_game", seed=25, mode="studio", actors=[actor])
    facing = 140
    views = [("front", 7), ("profile", -70), ("full", 0), ("back", 180), ("angle", 40),
             ("smile", 7) if expressive else ("detail", -30)]
    cues = []

    def cue(at, op, **fields):
        cues.append(dict(at=at, seat=1, action=dict(op=op, **fields)))

    cue(0, "face", direction=offset(facing)[::2])
    for i, (label, yaw) in enumerate(views):
        at = START + i - 1 if i else 0
        if i == 1 and expressive:
            cue(at, "emote", emotion="smile", duration=20, intensity=1)
        angle = facing + yaw
        if label in ("full", "back"):
            cue(at, "shot", preset="medium", height=args.height * .53,
                offset=offset(angle, 3.2, .12), fov=42)
        else:
            cue(at, "shot", preset="close_up", height=args.height,
                offset=offset(angle, 1.66, .05), focus_offset=offset(facing + 90, .035)[::2],
                fov=15, f_stop=4.1, focus_bias=-.14)
    ticks = START + 20  # The complete smile must fit within the batch.
    result = client.call("advance", expected_tick=state["tick"], ticks=ticks, cues=cues)
    errors = [r for r in result["reports"] if r["result"] != "submitted"]
    if errors or result["tick"] != state["tick"] + ticks:
        raise RuntimeError(f"镜头未通过，tick={result['tick']}，{errors}")
    return client.call("export_replay"), views


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hero", help="英雄 ID")
    parser.add_argument("output", type=Path, help="新的截图目录")
    parser.add_argument("--skin", help="皮肤 ID，省略时使用默认皮肤")
    parser.add_argument("--height", type=float, default=1.89, help="特写瞄准高度（米）")
    parser.add_argument("--server", type=Path, default=Path("target/debug/game-mcp"))
    args = parser.parse_args()
    if not Path("examples/film_client.py").is_file() or not args.server.is_file():
        parser.error("请在 vibe-game 根目录运行，并指定已有的 game-mcp 程序")
    if args.output.exists():
        parser.error("请使用新目录，避免覆盖已有截图")
    sys.path.insert(0, str(Path("examples").resolve()))
    from film_client import FilmClient

    server = str(args.server.resolve())
    with FilmClient(command=[server]) as client:
        replay, views = arrange(client, args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent.resolve()) as temp:
        root = Path(temp)
        path, frames = root / "replay.json", root / "frames"
        path.write_text(json.dumps(replay), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("YUNQUE_")}
        env.update(BEVY_ASSET_ROOT=str(Path.cwd()), YUNQUE_REPLAY=str(path),
                   YUNQUE_FRAMES=str(frames), YUNQUE_FRAME_RANGE=f"{START}:{START + len(views)}")
        subprocess.run([server, "--capture", "1600", "1600"], env=env, check=True)
        receipt = json.loads((root / "frames.capture.json").read_text())
        if not receipt["complete"] or len(list(frames.glob("*.png"))) != len(views):
            raise RuntimeError("未完整截取六张图片")
        args.output.mkdir()
        for i, (label, _) in enumerate(views, 1):
            (frames / f"{i:06d}.png").rename(args.output / f"{i:02d}-{label}.png")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
