"""Wycinki z TikToka → tekst z czasami słów + podobieństwo głosu do wzorca (cos). Uruchamia tools/job/mowa.sh w GitHub Actions."""
import sys, json, subprocess, pathlib, tempfile
import numpy as np, torch
from demucs.pretrained import get_model
from demucs.apply import apply_model
from faster_whisper import WhisperModel
from resemblyzer import VoiceEncoder, preprocess_wav
T = pathlib.Path(tempfile.mkdtemp()); L = [z.split() for z in sys.argv[1].split(";") if z.strip()]; A, H, zle = {}, {}, []
for k, i, a, b, n in L:
    v = T / f"{i}.mp4"
    if not v.exists(): subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "b", "-o", str(v), f"https://www.tiktok.com/@{k}/video/{i}"])
    if not v.exists(): zle.append(n); continue
    S = [z.split("-") for z in a.split(",")] if b == "-" else [(a, b)]   # "od-do,od-do -" = kilka odcinków sklejonych
    pcm = lambda p, q, sr, ch: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", p, "-to", q, "-i", str(v), "-vn", "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    A[n] = np.concatenate([pcm(p, q, 16000, 1) for p, q in S]); H[n] = np.concatenate([pcm(p, q, 44100, 2) for p, q in S]).reshape(-1, 2).T.copy()
dm = get_model("htdemucs"); dm.eval()
def tlo(x):   # o ile dB głos jest głośniejszy od wszystkiego pod nim (muzyka, hałas)
    t = torch.from_numpy(x); ref = t.mean(0); mu, sd = ref.mean(), ref.std() + 1e-8
    s = apply_model(dm, ((t - mu) / sd)[None], device="cpu", split=True)[0] * sd; k = dm.sources.index("vocals"); g = s[k]; r = s.sum(0) - g
    return round(float(10 * torch.log10((g ** 2).sum() / ((r ** 2).sum() + 1e-9))), 1)
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8"); E = VoiceEncoder("cpu", verbose=False); V = {n: E.embed_utterance(preprocess_wav(x, 16000)) for n, x in A.items()}; ref = next((V[n] for n in V if n.startswith("ref")), None); out = {}
for n, x in A.items():
    W = [(round(w.start, 2), round(w.end, 2), w.word.strip()) for s in m.transcribe(x, language="de", word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
    c = None if ref is None else round(float(ref @ V[n]), 2); t = tlo(H[n]); out[n] = dict(glos=c, tlo_db=t, w=W); print(f"{n} | {len(x) / 16000:.1f} s | głos {c} | tło {t} dB | " + " ".join(f"{w}[{a}-{b}]" for a, b, w in W), flush=True)
pathlib.Path("wynik").mkdir(exist_ok=True); pathlib.Path("wynik/mowa.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
if zle: sys.exit("nie pobrano: " + ", ".join(zle))
