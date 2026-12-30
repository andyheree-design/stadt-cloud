"""Mini-short z gotowego odcinka. python tools/teaser.py NAZWA FILM OD DO "HOOK" ["KONIEC"]
Bierze OD-DO (s), dokłada hook u góry i 1,1 s stopklatki z KONIEC, głośność -13 LUFS. Wynik: out/teaser/NAZWA.mp4 + arkusz."""
import json, pathlib, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
W = pathlib.Path(__file__).resolve().parents[1]; O = W / "out/teaser"; O.mkdir(parents=True, exist_ok=True)
name, film, a, b, hook = sys.argv[1:6]; ende = sys.argv[6] if len(sys.argv) > 6 else "GANZE FOLGE|AUF DEM KANAL"
a, b = float(a), float(b); STOP = 1.1; L = b - a + STOP
assert re.fullmatch(r"[\w-]+", name) and 5 <= L <= 15, f"długość {L:.1f} s poza 5–15"
FONT = "public/fonts/pro/LilitaOne-Regular.ttf"  # ścieżka względna, bo dwukropek dysku psuje filtr
def text(t, y, size, farbe, wann):
    out = []
    for i, z in enumerate(t.split("|")):
        assert not re.search(r"[':\\%,;\[\]]", z), "znak specjalny w tekście"
        assert len(z) * size * .56 < 960, f"za szeroki napis: {z}"
        out.append(f"drawtext=fontfile={FONT}:text='{z}':fontsize={size}:fontcolor={farbe}:borderw=12:bordercolor=black:x=(w-tw)/2:y={y + i * int(size * 1.08)}:enable='{wann}'")
    return ",".join(out)
t = b - a
vf = f"trim={a}:{b},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={STOP}," + text(hook, 150, 92, "white", f"lt(t,{t})") + "," + text(ende, 150, 104, "yellow", f"gte(t,{t})") + ",fps=60,format=yuv420p"
af = f"atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=out:st={t - .04}:d=0.04,apad=pad_dur={STOP},loudnorm=I=-13:TP=-1.5:LRA=9,aresample=48000"
out = O / f"{name}.mp4"
def run(c):
    r = subprocess.run(c, cwd=W, capture_output=True, text=True, encoding="utf-8", errors="replace"); assert r.returncode == 0, r.stderr[-900:]; return r
run(["ffmpeg", "-v", "error", "-y", "-i", film, "-filter_complex", f"[0:v]{vf}[v];[0:a]{af}[a]", "-map", "[v]", "-map", "[a]", "-t", f"{L:.3f}", "-c:v", "libx264", "-preset", "medium", "-b:v", "7500k", "-maxrate", "9000k", "-bufsize", "14000k", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
p = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration,size", "-of", "json", str(out)]).stdout)
v = next(s for s in p["streams"] if s["codec_type"] == "video"); mb = int(p["format"]["size"]) / 1e6
assert (v["width"], v["height"], v["r_frame_rate"]) == (1080, 1920, "60/1") and any(s["codec_type"] == "audio" for s in p["streams"]) and abs(float(p["format"]["duration"]) - L) < .15
lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128", "-f", "null", "-"]).stderr)[-1]
assert -16 < float(lufs) < -11, f"głośność {lufs}"
run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", f"fps=8/{L:.3f},scale=180:-1,tile=8x1", "-frames:v", "1", str(O / f"{name}.jpg")])
print(f"OK {out} {L:.1f} s {mb:.1f} MB {lufs} LUFS" + ("" if mb < 9.5 else "  (>9,5 MB: wrzutka w kawałkach)"))
