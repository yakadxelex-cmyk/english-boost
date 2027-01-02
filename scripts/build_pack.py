#!/usr/bin/env python3
"""
英语精进 · 练习包生成与真实原声切分脚本

用法示例：
1) 根据 spec.json 生成保底练习包（Edge TTS 合成 + ffmpeg 拼接 + 精确分句时间戳）：
   python scripts/build_pack.py tts packs/2026-12-24-audit-meeting/spec.json

2) 从本地真实播客/视频/音频文件截取 1-2 分钟片段，生成真实原声练习包骨架：
   python scripts/build_pack.py clip --input "D:/audio/podcast.mp3" --start 00:02:10 --end 00:03:35 --id 2026-12-27-wsj-clip --title "WSJ Tech News Clip" --category "商业/职场"
"""

import argparse
import asyncio
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
PACKS_DIR = ROOT / "packs"

VOICE_MAP = {
    "Andrew": "en-US-AndrewNeural",
    "Ava": "en-US-AvaNeural",
    "Brian": "en-US-BrianNeural",
    "Emma": "en-US-EmmaNeural",
    "Sonia": "en-GB-HollieNeural",
    "Ryan": "en-GB-OliverNeural",
}


def run_cmd(cmd: list[str]) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return res.stdout.strip()


def probe_duration(audio_path: Path) -> float:
    out = run_cmd([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ])
    return float(out)


async def synth_line(text: str, voice: str, out_path: Path, rate: str = "+0%", retries: int = 3) -> None:
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
            await asyncio.wait_for(comm.save(str(out_path)), timeout=25)
            return
        except Exception as err:
            last_err = err
            if attempt < retries:
                await asyncio.sleep(1.0 * attempt)
    raise last_err


async def build_tts_pack(spec_path: Path) -> Path:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    pack_id = spec["id"]
    pack_dir = PACKS_DIR / pack_id
    pack_dir.mkdir(parents=True, exist_ok=True)

    pause_sec = float(spec.get("pause_sec", 0.38))
    default_voice = spec.get("default_voice", "Andrew")
    rate = spec.get("rate", "+0%")
    lines = spec["lines"]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        silence_mp3 = tmp_dir / "silence.mp3"
        run_cmd([
            "ffmpeg", "-y", "-f", "lavfi",
            "-i", "anullsrc=r=24000:cl=mono",
            "-t", str(pause_sec),
            "-c:a", "libmp3lame", "-b:a", "128k",
            str(silence_mp3),
        ])

        sem = asyncio.Semaphore(5)

        async def _synth_idx(idx: int, line: dict) -> Path:
            seg_path = tmp_dir / f"seg_{idx:03d}.mp3"
            speaker = line.get("speaker", default_voice)
            voice_id = VOICE_MAP.get(speaker, speaker if "-" in speaker else VOICE_MAP["Andrew"])
            async with sem:
                await synth_line(line["en"], voice_id, seg_path, rate=rate)
            return seg_path

        seg_paths = await asyncio.gather(*[_synth_idx(i, l) for i, l in enumerate(lines)])

        concat_entries: list[str] = []
        timed_lines: list[dict] = []
        cursor = 0.0

        for idx, (line, seg_path) in enumerate(zip(lines, seg_paths)):
            speaker = line.get("speaker", default_voice)
            dur = probe_duration(seg_path)

            start_t = round(cursor, 2)
            end_t = round(cursor + dur, 2)
            timed_lines.append({
                "index": idx + 1,
                "speaker": line.get("role", speaker),
                "chunk": line.get("chunk", ""),
                "en": line["en"],
                "zh": line.get("zh", ""),
                "linking": line.get("linking", ""),
                "vocab": line.get("vocab", []),
                "start": start_t,
                "end": end_t,
            })

            concat_entries.append(f"file '{seg_path.as_posix()}'")
            cursor += dur

            if idx < len(lines) - 1 and pause_sec > 0:
                concat_entries.append(f"file '{silence_mp3.as_posix()}'")
                cursor += pause_sec

        concat_list = tmp_dir / "concat.txt"
        concat_list.write_text("\n".join(concat_entries), encoding="utf-8")

        out_audio = pack_dir / "audio.mp3"
        run_cmd([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_list),
            "-c:a", "libmp3lame", "-b:a", "128k",
            str(out_audio),
        ])
        total_dur = round(probe_duration(out_audio), 2)

    pack_data = {
        "id": pack_id,
        "date": spec["date"],
        "mode": spec.get("mode", "dialogue"),
        "title": spec["title"],
        "subtitle": spec.get("subtitle", ""),
        "category": spec.get("category", "商业/职场"),
        "accent": spec.get("accent", "美音"),
        "source_type": spec.get("source_type", "保底精听包（自然双人/播客合成）"),
        "duration": total_dur,
        "audio": f"packs/{pack_id}/audio.mp3",
        "context": spec.get("context", ""),
        "video_clip": spec.get("video_clip", None),
        "key_expressions": spec.get("key_expressions", []),
        "quiz": spec.get("quiz", []),
        "speaking_prompts": spec.get("speaking_prompts", []),
        "lines": timed_lines,
    }
    pack_json = pack_dir / "pack.json"
    pack_json.write_text(json.dumps(pack_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Generated pack: {pack_id} ({total_dur}s, {len(timed_lines)} lines)")
    return pack_json


def build_clip_pack(args: argparse.Namespace) -> Path:
    src = Path(args.input).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input file not found: {src}")

    pack_dir = PACKS_DIR / args.id
    pack_dir.mkdir(parents=True, exist_ok=True)
    out_audio = pack_dir / "audio.mp3"

    cmd = ["ffmpeg", "-y", "-i", str(src)]
    if args.start:
        cmd.extend(["-ss", args.start])
    if args.end:
        cmd.extend(["-to", args.end])
    cmd.extend(["-vn", "-c:a", "libmp3lame", "-b:a", "128k", str(out_audio)])
    run_cmd(cmd)

    total_dur = round(probe_duration(out_audio), 2)
    pack_data = {
        "id": args.id,
        "date": args.date or args.id[:10],
        "title": args.title,
        "subtitle": args.subtitle or "真实原声投喂精听片段",
        "category": args.category,
        "accent": args.accent,
        "source_type": f"真实原声截取（来源：{src.name}）",
        "duration": total_dur,
        "audio": f"packs/{args.id}/audio.mp3",
        "context": args.context or "用户投喂的真实音频片段，可在下方补全分句脚本与连读注记。",
        "key_expressions": [],
        "speaking_prompts": [
            {
                "question": "Summarize the speaker's main argument in 3 sentences using your own words.",
                "hint": "试着先说核心观点，再补一个例子或细节。"
            }
        ],
        "lines": [
            {
                "index": 1,
                "speaker": "Speaker",
                "en": "(Pending transcript — ask Antigravity to transcribe and segment this clip.)",
                "zh": "（待补全分句脚本：直接对 Antigravity 说“拆解这个练习包”即可自动生成时间轴与表达解析）",
                "linking": "",
                "vocab": [],
                "start": 0.0,
                "end": total_dur,
            }
        ],
    }
    pack_json = pack_dir / "pack.json"
    pack_json.write_text(json.dumps(pack_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Clipped real audio pack: {args.id} ({total_dur}s)")
    return pack_json


def main() -> None:
    parser = argparse.ArgumentParser(description="英语精进练习包构建工具")
    sub = parser.add_subparsers(dest="mode", required=True)

    p_tts = sub.add_parser("tts", help="从 spec.json 合成保底精听包")
    p_tts.add_argument("spec", type=Path, help="spec.json 路径")

    p_clip = sub.add_parser("clip", help="从本地音视频截取真实原声练习包")
    p_clip.add_argument("--input", required=True, help="本地音频或视频路径")
    p_clip.add_argument("--id", required=True, help="练习包 ID，如 2026-12-27-wsj")
    p_clip.add_argument("--title", required=True, help="练习包标题")
    p_clip.add_argument("--subtitle", default="", help="副标题")
    p_clip.add_argument("--category", default="商业/职场", help="分类：商业/职场 或 科技/生活")
    p_clip.add_argument("--accent", default="原声", help="口音标签")
    p_clip.add_argument("--date", default="", help="日期 YYYY-MM-DD")
    p_clip.add_argument("--start", default="", help="开始时间，如 00:01:10")
    p_clip.add_argument("--end", default="", help="结束时间，如 00:02:35")
    p_clip.add_argument("--context", default="", help="背景说明")

    args = parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise RuntimeError("未找到 ffmpeg/ffprobe，请确认已加入 PATH。")

    if args.mode == "tts":
        asyncio.run(build_tts_pack(args.spec))
    elif args.mode == "clip":
        build_clip_pack(args)


if __name__ == "__main__":
    main()
