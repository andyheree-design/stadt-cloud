"""Blokada dla git, gdy pracuje kilku agentów naraz: with schloss(): add/commit/push. Skrypt: python -X utf8 tools/schloss.py "opis" plik … (commit + push tylko wymienionych plików)."""
import contextlib, os, subprocess, sys, time, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent; L = ROOT / ".git" / "stadt.lock"
@contextlib.contextmanager
def schloss(max_s=180):
    t = time.time()
    while True:
        try: os.close(os.open(L, os.O_CREAT | os.O_EXCL)); break
        except FileExistsError:
            with contextlib.suppress(FileNotFoundError):
                if time.time() - L.stat().st_mtime > max_s: L.unlink(); continue
            assert time.time() - t < max_s * 2, "blokada git zajęta"; time.sleep(1)
    try: yield
    finally: L.unlink(missing_ok=True)
if __name__ == "__main__":
    msg, F = sys.argv[1], sys.argv[2:]; assert F, __doc__; bad = [f for f in F if f.lower().endswith((".wav", ".mp3", ".mp4", ".m4a")) or "zitate" in f]; assert not bad, f"cudze nagrania nie trafiają do publicznego repo: {bad}"
    g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
    with schloss(): g("add", "--", *F); g("commit", "-qm", msg + "\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_017JsoGxTBBUCdrFR3tzYXjq", "--", *F); g("push", "-q"); print(g("rev-parse", "HEAD"))
