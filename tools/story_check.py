#!/usr/bin/env python3
"""B-28: niemiecki checker scenariusza „In dieser Stadt” (adaptacja check.mjs z viewgum/in-this-town-story-skill, CC-BY-4.0).
Wejście: plik scenariusza (1 zdanie / linia; linie refrenu „Huss! Huss! Huss!” pomijane w liczeniu)
oraz opcjonalnie linie „PLANT: słowo” (szczegół zasiany wcześnie, musi wrócić w twiście).
Użycie: python tools/story_check.py script.txt [--seconds 80] [--wpm 264]  (tempo gatunku wg repo A: 264 wpm = 4,4 sł/s)
Exit 0 = brak FAIL, 1 = FAIL."""
import re, sys, statistics
sys.stdout.reconfigure(encoding="utf-8")

WORD = re.compile(r"[\wÄÖÜäöüß][\wÄÖÜäöüß'’-]*")
REFRAIN = re.compile(r"^\W*(huss\W*){2,}$", re.I)
BANNED = [
    (r"\b(nur|alles nur) ein traum\b|\bdann bin ich aufgewacht\b|\bwachte ich auf\b", "kończy się snem"),
    (r"\bdie moral\b|\bdaraus habe ich gelernt\b|\bdie lehre\b", "morał na głos"),
    (r"\bteil (2|zwei)\b|\bfortsetzung folgt\b", "prośba o część 2"),
    (r"\bfolg(t)? mir\b|\babonnier|\blike(t)? (das|und)\b|\blass ein abo\b", "prośba o follow/like"),
]
TROUBLE = re.compile(r"^(Bis (eines|zu dem)|Eines (Tages|Morgens|Nachmittags|Abends|Nachts)|Doch eines|Aber eines|Dann kam)\b", re.I)
IDEA = re.compile(r"\b(da wurde mir klar|da verstand ich|da merkte ich|da wusste ich|da fiel mir ein|und da kam mir)\b", re.I)

HEAD = re.compile(r"^(PLANT|TWIST|LOVED|TWIST_AT|#)", re.I)
SENT = re.compile(r"(?<=[.!?…])\s+(?=[„\"A-ZÄÖÜ])")

def wc(s): return len(WORD.findall(s))

def place(lines, rx, total):
    before = 0
    for s in lines:
        if rx.search(s): return round(100 * before / max(total, 1))
        before += wc(s)
    return None

def check(text, seconds=None, wpm=264):
    meta = lambda key: [l.split(":", 1)[1].strip() for l in text.splitlines() if l.upper().startswith(key + ":")]
    plants = [p.lower() for p in meta("PLANT")]
    raw = [l.strip() for l in text.splitlines() if l.strip() and not HEAD.match(l)]
    lines = [s for l in raw if not REFRAIN.match(l) for s in SENT.split(l) if WORD.search(s)]
    total = sum(wc(s) for s in lines); out = []
    add = lambda lv, c, d: out.append((lv, c, d))
    first = lines[0] if lines else ""
    add("PASS" if first.lower().startswith("in dieser stadt") else "FAIL", "zasada pierwsza", first[:90])
    add("PASS" if 8 <= wc(first) <= 14 else "FAIL", "długość zasady", f"{wc(first)} słów (8–14)")
    add("PASS" if wc(lines[-1]) and lines[-1].lower().startswith("in dieser stadt") or (len(lines) > 1 and lines[-2].lower().startswith("in dieser stadt")) else "FAIL", "zasada wraca na końcu", lines[-1][:60] if lines else "")
    est = total / wpm * 60
    add("PASS", "długość", f"{total} słów ≈ {est:.0f} s przy {wpm} wpm")
    if seconds:
        off = abs(est - seconds) / seconds
        add("PASS" if off <= 0.15 else "FAIL", "długość vs cel", f"cel {seconds} s, odchyłka {off:.0%}")
    med = statistics.median([wc(s) for s in lines]) if lines else 0
    add("PASS" if med <= 9 else "FAIL", "mediana zdania", f"{med} słów (wzór 7, max 9)")
    long = [s for s in lines if wc(s) > 16]
    add("FAIL" if long else "PASS", "długie zdania", "; ".join(s[:50] for s in long) or "brak >16")
    add("PASS" if re.search(r"\b(ich|mein|meine|mir|mich)\b", text, re.I) else "FAIL", "pierwsza osoba", "narrator „ich” (27/30 wzorów)")
    t = place(lines, TROUBLE, total)
    add("PASS" if t is not None and 20 <= t <= 45 else "FAIL", "kłopot (~35%)", f"{t}%" if t is not None else "brak „Bis eines Nachmittags…”")
    i = place(lines, IDEA, total)
    add("PASS" if i is not None and 50 <= i <= 78 else "FAIL", "pomysł (~64%)", f"{i}%" if i is not None else "brak „Da wurde mir klar…”")
    n = place(lines, re.compile(r"^Jetzt\b"), total)
    add("PASS" if n is not None and n >= 80 else "FAIL", "nowa normalność", f"„Jetzt…” na {n}%" if n is not None else "brak linii „Jetzt…” na końcu")
    last = lines[-1] if lines else ""
    add("PASS" if wc(last) <= 12 else "FAIL", "ostatnia linia", f"{wc(last)} słów: {last}")
    q = len(re.findall(r"[„\"“][^\"“”]+[\"”“]", text))
    add("PASS" if q <= 6 else "WARN", "cytaty", f"{q} (wzór 3)")
    add("PASS" if len(plants) >= 2 else "FAIL", "plants", f"{len(plants)} zadeklarowane (min 2)")
    for p in plants:
        first_at = place(lines, re.compile(re.escape(p), re.I), total)
        late = [s for k, s in enumerate(lines) if p in s.lower() and sum(wc(x) for x in lines[:k]) / max(total, 1) >= 0.6]
        ok = first_at is not None and first_at <= 40 and late
        add("PASS" if ok else "FAIL", f"plant „{p}”", f"pierwszy raz {first_at}%, wraca po 60%: {'tak' if late else 'NIE'}")
    tw = meta("TWIST")
    add("PASS" if tw else "FAIL", "rodzaj twistu", tw[0] if tw else "brak linii „TWIST: …” (repo A: 7 rodzajów, 1 na odcinek)")
    lv = [x.lower() for x in meta("LOVED")]
    if not lv: add("FAIL", "stawka bliskiej osoby", "brak „LOVED: …” (kłopot ma dotknąć kogoś, kogo narrator kocha)")
    else:
        tr = place(lines, TROUBLE, total) or 0
        hit = [s for k, s in enumerate(lines) if lv[0] in s.lower() and tr - 1 <= 100 * sum(wc(x) for x in lines[:k]) / max(total, 1) <= tr + 15]
        add("PASS" if hit else "FAIL", "stawka bliskiej osoby", f"„{lv[0]}” w oknie kłopotu ({tr}–{tr+15}%): {'tak' if hit else 'NIE'}")
    ta = meta("TWIST_AT")
    if ta:
        p = place(lines, re.compile(re.escape(ta[0]), re.I), total)
        add("PASS" if p is not None and 68 <= p <= 86 else "FAIL", "pozycja twistu (~74%)", f"{p}%")
    else: add("FAIL", "pozycja twistu (~74%)", "brak „TWIST_AT: fragment zdania”")
    for rx, what in BANNED:
        hit = next((s for s in lines if re.search(rx, s, re.I)), None)
        if hit: add("FAIL", "zakaz", f"{what}: {hit[:70]}")
    return out

if __name__ == "__main__":
    a = sys.argv[1:]
    sec = float(a[a.index("--seconds") + 1]) if "--seconds" in a else None
    wpm = float(a[a.index("--wpm") + 1]) if "--wpm" in a else 264
    f = [x for k, x in enumerate(a) if not x.startswith("--") and (k == 0 or a[k - 1] not in ("--seconds", "--wpm"))][0]
    res = check(open(f, encoding="utf-8").read(), sec, wpm)
    for lv, c, d in res: print(f"{lv:4}  {c}: {d}")
    fails = sum(lv == "FAIL" for lv, _, _ in res); print(f"\n{fails} FAIL"); sys.exit(1 if fails else 0)
