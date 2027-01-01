#!/usr/bin/env python3
"""Cut raw 1080p segments (no reframing, no captions) and transcribe each one with a large model.
clips.json: [{"id": "a1", "start": 10.0, "end": 25.0}, ...]"""
import argparse, json, os, subprocess
from faster_whisper import WhisperModel
def _pcm(path):
    import subprocess, numpy as np
    raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

ap = argparse.ArgumentParser()
for k in ("video", "clips", "out"):
    ap.add_argument("--" + k, required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
for c in json.load(open(a.clips)):
    out = os.path.join(a.out, f"{c['id']}.mp4")
    s, d = float(c["start"]), float(c["end"]) - float(c["start"])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s:.3f}", "-i", a.video, "-t", f"{d:.3f}",
                    "-vf", "fps=30,scale=-2:1080", "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k", out], check=True)
    segs, _ = model.transcribe(_pcm(out), language="fr", word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=True)
    words = [{"s": round(w.start, 2), "e": round(w.end, 2), "w": w.word.strip()} for g in segs for w in (g.words or [])]
    json.dump(words, open(os.path.join(a.out, f"{c['id']}.json"), "w"), ensure_ascii=False)
    print(c["id"], " ".join(w["w"] for w in words), flush=True)
