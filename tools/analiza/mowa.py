"""Mowa → text.json obok filmu (czasy słów). Dźwięk czyta ffmpeg, bo PyAV 19 nie współpracuje z faster-whisper 1.2.1 (29.12: cicho dawało pusty tekst).
python -X utf8 tools/analiza/mowa.py katalog [katalog…]   (w każdym video.mp4)"""
import sys, json, pathlib, subprocess
import numpy as np
from faster_whisper import WhisperModel
ton = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
for d in map(pathlib.Path, sys.argv[1:]):
    if not (d / "text.json").exists():
        s, _ = m.transcribe(ton(d / "video.mp4"), language="de", word_timestamps=True, condition_on_previous_text=False)
        S = [dict(s=round(x.start, 2), e=round(x.end, 2), t=x.text.strip(), w=[(round(w.start, 2), round(w.end, 2), w.word.strip()) for w in x.words]) for x in s]
        if not S: sys.exit(f"{d}: pusty tekst — sprawdź dźwięk")
        (d / "text.json").write_text(json.dumps(S, ensure_ascii=False), encoding="utf-8")
    print("##", d.name); [print(f"{x['s']:.1f} {x['t']}") for x in json.loads((d / "text.json").read_text(encoding="utf-8"))]
