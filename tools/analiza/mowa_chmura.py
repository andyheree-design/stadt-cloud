"""Wycinki z TikToka → tekst z czasami słów + podobieństwo głosu do wzorca (cos). Uruchamia tools/job/mowa.sh w GitHub Actions."""
import sys, json, subprocess, pathlib, tempfile
import numpy as np
from faster_whisper import WhisperModel
from resemblyzer import VoiceEncoder, preprocess_wav
T = pathlib.Path(tempfile.mkdtemp()); L = [z.split() for z in sys.argv[1].split(";") if z.strip()]; A, zle = {}, []
for k, i, a, b, n in L:
    v = T / f"{i}.mp4"
    if not v.exists(): subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "b", "-o", str(v), f"https://www.tiktok.com/@{k}/video/{i}"])
    if not v.exists(): zle.append(n); continue
    A[n] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", a, "-to", b, "-i", str(v), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8"); E = VoiceEncoder("cpu", verbose=False); V = {n: E.embed_utterance(preprocess_wav(x, 16000)) for n, x in A.items()}; ref = next((V[n] for n in V if n.startswith("ref")), None); out = {}
for n, x in A.items():
    W = [(round(w.start, 2), round(w.end, 2), w.word.strip()) for s in m.transcribe(x, language="de", word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
    c = None if ref is None else round(float(ref @ V[n]), 2); out[n] = dict(glos=c, w=W); print(f"{n} | {len(x) / 16000:.1f} s | głos {c} | " + " ".join(f"{w}[{a}]" for a, b, w in W), flush=True)
pathlib.Path("wynik").mkdir(exist_ok=True); pathlib.Path("wynik/mowa.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
if zle: sys.exit("nie pobrano: " + ", ".join(zle))
