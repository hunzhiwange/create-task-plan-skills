#!/usr/bin/env python3
"""Read-only checks for a constant-rate hero capture and its optional face track."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from collections import deque
from fractions import Fraction


def check_images(directory, count):
    numbers = {int(p.stem) for p in directory.glob("*.png")
               if re.fullmatch(r"\d{6}", p.stem) and p.is_file() and p.stat().st_size}
    expected = set(range(1, count + 1))
    if expected != numbers:
        raise ValueError(f"序列帧缺少或为空 {sorted(expected - numbers)[:12]}，"
                         f"多出 {sorted(numbers - expected)[:12]}")
    print(f"序列帧编号 1 至 {count} 连续且文件非空")


def check_track(path, count):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or len(data) != count:
        raise ValueError(f"口型轨道应有 {count} 帧")
    seats = len(data[0]) if isinstance(data[0], list) else 0
    if not seats:
        raise ValueError("没有座位数据")
    active = set()
    for i, frame in enumerate(data, 1):
        if not isinstance(frame, list) or len(frame) != seats:
            raise ValueError(f"第 {i} 帧座位数异常")
        for seat, values in enumerate(frame, 1):
            if (not isinstance(values, list) or len(values) != 6 or
                    not all(type(v) in (float, int) and math.isfinite(v) for v in values)):
                raise ValueError(f"第 {i} 帧第 {seat} 席需要六个有限口型值")
            if any(values):
                active.add(seat)
    print(f"口型轨道 {count} 帧，非零座位 {sorted(active)}（需与对白表核对）")


def check_video(args):
    binary = (args.ffmpeg or os.getenv("YUNQUE_FFMPEG") or
              ("target/ffmpeg" if Path("target/ffmpeg").is_file() else shutil.which("ffmpeg")))
    if not binary:
        raise ValueError("请指定 --ffmpeg 或设置 YUNQUE_FFMPEG")
    cmd = [binary, "-nostdin", "-hide_banner", "-xerror", "-nostats", "-i",
           str(args.video.resolve()), "-map", "0:v:0", "-map", "0:a:0?",
           "-vf", "showinfo=checksum=0", "-fps_mode", "passthrough", "-f", "null", "-"]
    tail = deque(maxlen=6)
    audio = False
    count = 0
    sizes = set()
    fps = None
    bad_time = None
    with subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL,
                          text=True, errors="replace") as proc:
        for line in proc.stderr:
            tail.append(line.strip())
            if "Stream #0:" in line and "Audio:" in line:
                audio = True
            if "Parsed_showinfo_" not in line:
                continue
            rate = re.search(r"frame_rate:\s*(\d+)/([1-9]\d*)", line)
            if rate:
                fps = Fraction(int(rate[1]), int(rate[2]))
            frame = re.search(r"\bn:\s*\d+.*?\bpts_time:\s*(\S+).*?\bs:(\d+x\d+)", line)
            if frame:
                sizes.add(frame[2])
                try:
                    t = float(frame[1])
                except ValueError:
                    t = math.nan
                if bad_time is None and (not math.isfinite(t) or abs(t * args.fps - count) > .25):
                    bad_time = count + 1
                count += 1
        if proc.wait():
            raise ValueError("FFmpeg 解码失败\n" + "\n".join(tail))
    if count != args.frames:
        raise ValueError(f"完整解码 {count} 帧，应有 {args.frames} 帧")
    if fps != args.fps or bad_time is not None:
        raise ValueError(f"帧率 {fps}，预期 {args.fps}，首个异常时间戳帧号 {bad_time}")
    if len(sizes) != 1 or (args.size and args.size not in sizes):
        raise ValueError(f"画面尺寸 {sorted(sizes)}，期望 {args.size or '全片一致'}")
    if args.audio != "any" and audio != (args.audio == "required"):
        raise ValueError(f"音轨存在状态 {audio}，要求 {args.audio}")
    print(f"{args.video.name}  {count} 帧  {fps} fps  {count / float(fps):.3f} 秒  "
          f"{sizes.pop()}  {'含音轨' if audio else '无音轨'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frames", required=True, type=int, help="剪辑计划的预期总帧数")
    ap.add_argument("--fps", type=Fraction, default=Fraction(30))
    ap.add_argument("--frames-dir", type=Path)
    ap.add_argument("--articulation", type=Path)
    ap.add_argument("--video", type=Path)
    ap.add_argument("--size", help="例如 2560x1440")
    ap.add_argument("--audio", choices=("required", "none", "any"), default="any")
    ap.add_argument("--ffmpeg")
    args = ap.parse_args()
    if args.frames <= 0 or args.fps <= 0:
        ap.error("帧数与帧率应为正数")
    if not (args.frames_dir or args.articulation or args.video):
        ap.error("指定 --frames-dir、--articulation 或 --video")
    if not args.video and (args.size or args.audio != "any"):
        ap.error("--size 和 --audio 需要 --video")
    try:
        if args.frames_dir:
            check_images(args.frames_dir, args.frames)
        if args.articulation:
            check_track(args.articulation, args.frames)
        if args.video:
            check_video(args)
    except (OSError, ValueError) as exc:
        print(f"未通过：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
