#!/usr/bin/env python3
"""Create same-language SRT subtitles with local Faster-Whisper (no paid API).

The spoken language is auto-detected by default. The detected language is kept;
this tool does not translate subtitles into English or any other language.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

def stamp(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1_000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--output", type=Path, help="SRT output path (default: video-name.srt)")
    parser.add_argument("--model", default="small", choices=("tiny", "base", "small", "medium", "large-v3"),
                        help="Larger models are more accurate but need more RAM and time.")
    parser.add_argument("--language", default="auto",
                        help="Spoken language code such as bn, hi, en, es; default auto-detect.")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--compute-type", default="int8",
                        help="CPU default int8; for CUDA try float16.")
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--json", type=Path, help="Optional language/transcription metadata JSON path.")
    args = parser.parse_args()

    if not args.video.is_file():
        parser.error(f"Video not found: {args.video}")
    if args.beam_size < 1:
        parser.error("--beam-size must be at least 1")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Missing dependency. Install with: python -m pip install faster-whisper", file=sys.stderr)
        return 2

    model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
    language = None if args.language.lower() == "auto" else args.language.lower()
    segments, info = model.transcribe(str(args.video), language=language,
                                      beam_size=args.beam_size, vad_filter=True)
    output = args.output or args.video.with_suffix(".srt")
    rows = []
    for segment in segments:
        text = clean(segment.text)
        if text:
            rows.append((float(segment.start), float(segment.end), text))
    if not rows:
        print("No speech segments detected; no subtitle file written.", file=sys.stderr)
        return 1

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="\n") as handle:
        for index, (start, end, text) in enumerate(rows, 1):
            handle.write(f"{index}\n{stamp(start)} --> {stamp(end)}\n{text}\n\n")

    detected = getattr(info, "language", "unknown")
    probability = float(getattr(info, "language_probability", 0.0))
    metadata = {
        "source_video": args.video.name,
        "subtitle_file": str(output),
        "detected_spoken_language": detected,
        "language_probability": round(probability, 4),
        "translation": False,
        "subtitle_policy": "Keep subtitles in the detected spoken language; do not translate for the US target market.",
        "segments": len(rows),
        "model": args.model,
    }
    json_path = args.json or output.with_suffix(".language.json")
    json_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    if probability < 0.60:
        print("WARNING: Language confidence is low. Review the detected language and SRT manually.", file=sys.stderr)
    print("Review names, punctuation, timing and language before publishing.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
