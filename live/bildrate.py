"""Prawdziwa płynność nagrania: ile NOWYCH klatek na sekundę i najdłuższy postój. python bildrate.py film.mp4 [od=5] [ile=20]
mpdecimate zawyżał (28.12: 22 zamiast ok. 3), bo szum kodera liczył jako ruch; tu liczy się >0,1 % pikseli zmienionych o >12 na obrazie 180×320."""
import subprocess, sys, numpy as np
f, od, ile = sys.argv[1], *(sys.argv[2:4] + ["5", "20"][len(sys.argv) - 2:])[:2]
R = round(eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()))
p = subprocess.run(["ffmpeg", "-v", "error", "-ss", od, "-t", ile, "-i", f, "-vf", "scale=180:320:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
b = np.frombuffer(p, np.uint8).reshape(-1, 320, 180).astype(np.int16); neu = (np.abs(np.diff(b, axis=0)) > 12).mean(axis=(1, 2)) > .001; i = np.flatnonzero(neu); je = [int(neu[k:k + R].sum()) for k in range(0, len(neu) - int(R) + 1, int(R))]
print(f"nowe klatki: {len(i) / (len(b) / R):.1f}/s z {R:.0f}; najdluzszy postoj {np.diff(np.r_[0, i, len(b)]).max() / R:.2f} s; na sekunde: {je}" + ("" if len(i) / (len(b) / R) >= 25 else " | BRAMKA: ZA WOLNO (cel >= 25)"))
