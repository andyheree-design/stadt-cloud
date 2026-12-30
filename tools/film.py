#!/usr/bin/env python3
"""Jeden odcinek od zlecenia do publikacji (skill stadt-film). Zawsze wiadomo, co dalej.
  python -X utf8 tools/film.py neu e16 "zdanie użytkownika"   nowy odcinek
  python -X utf8 tools/film.py e16                            etap, następna praca i komenda
  python -X utf8 tools/film.py ok e16 3 "co powstało"         zamknij etap (tylko po kolei)"""
import pathlib, re, sys, time
sys.stdout.reconfigure(encoding="utf-8"); D = pathlib.Path(__file__).resolve().parent.parent / "folgen/entwuerfe"
ETAPY = [("zlecenie zrozumiane", "wpisz pod spodem: co MUSI być, czego NIE, po czym użytkownik pozna, że to jego film"),
 ("tekst wygrał turniej", "skill stadt-witz: 3 różne historie → tools/jury.py wybor opus … → tools/hit_check.py = 0 FAIL"),
 ("ZGODA na tekst i budżet", "jedna wiadomość: pomysł, tekst, klatka 0, koszt, brakujące pliki, jedno pytanie. Czekać."),
 ("głos, dźwięki, oś czasu", "folge_ton (ElevenLabs, cos ≥ 0,95) + oryginalne memy + miks ok. −13,5 LUFS; ujęcia ≤ 3,6 s"),
 ("modele i światy", "Blender w chmurze: tools/chmura.py <zadanie>; arkusz z 4 stron obejrzany i poprawiony"),
 ("sceny w silniku", "Stadt<EP>.tsx; stadt-ruch; tsc czysty"),
 ("klatki próbne bez wad", "tools/klatki.py: początek, środek i koniec KAŻDEGO ujęcia; poprawki tu, nie po renderze"),
 ("render na karcie", "tools/preflight.py przed; tools/gpu.py <Comp> 0 <ostatnia> out/<ep>_a.mp4 <limit $> 3 4 95"),
 ("cały film obejrzany", "leer.py, ausreisser.py, arkusz co 24 klatki; poprawki przez STADT_PARTS"),
 ("bramka zielona i wysłany", "tools/deliver.py <film> <mix.wav> out/oddanie/<EP>.mp4 29.5; SendUserFile + tytuł TikTok"),
 ("opublikowany na YouTube", "dopiero po „wrzucaj”; ustawienia jak w kanal/YT-WZOR.md"),
 ("wynik po 48 h i wnioski", "kanal/MOZG-KANALU.md + poprawka skilla stadt-witz")]
def plik(ep): assert re.fullmatch(r"e\d\d", ep), "odcinek w zapisie e16"; return D / f"{ep}_film.md"
def stan(ep):
    t = plik(ep).read_text(encoding="utf-8"); z = [bool(re.search(rf"^- \[x\] {i + 1}\. ", t, re.M)) for i in range(len(ETAPY))]; return t, z
def main(a):
    if a[0] == "neu":
        p = plik(a[1]); assert not p.exists(), f"{p.name} już istnieje"
        p.write_text(f"# {a[1].upper()} · film\nZlecenie ({time.strftime('%d.%m.%Y')}): „{a[2]}”\n\nMUSI być:\nNIE wolno:\nPozna po:\n\n" + "\n".join(f"- [ ] {i + 1}. {n}" for i, (n, _) in enumerate(ETAPY)) + "\n\n## Notatki\n", encoding="utf-8", newline="\n"); a = [a[1]]
    elif a[0] == "ok":
        t, z = stan(a[1]); n = int(a[2]); assert all(z[:n - 1]), f"najpierw etap {z.index(False) + 1}: {ETAPY[z.index(False)][0]}"; assert not z[n - 1], "już zamknięty"
        t = re.sub(rf"^- \[ \] {n}\. .*$", lambda m: m[0].replace("[ ]", "[x]") + f" · {time.strftime('%d.%m %H:%M')} · {a[3]}", t, flags=re.M); plik(a[1]).write_text(t, encoding="utf-8", newline="\n"); a = [a[1]]
    t, z = stan(a[0]); print(t.split("## Notatki")[0].strip()); print("\nTERAZ:", f"{z.index(False) + 1}. {ETAPY[z.index(False)][0]} → {ETAPY[z.index(False)][1]}" if False in z else "wszystko zamknięte")
if __name__ == "__main__": main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
