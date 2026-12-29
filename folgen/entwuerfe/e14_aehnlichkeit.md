# E14: figurka ma być jeszcze podobniejsza do prawdziwego Montego
Użytkownik 29.12: „zatwierdzam, ale ma wyglądać bardzo, bardzo jak MontanaBlack, jednak odstaje”. Styl figurki jak René Redo we wzorze zostaje (duża głowa, klockowaty korpus).
## Materiał
Prawdziwe klatki: `~/tiktok-ref/zitate/montanablack/*.mp4` + `gesicht_kadry.json` (plik, klatka, lustro 0/1; selfie są odbite). Nasz stan: `out/monte_final/monte0–3.png`. Pomiar punktów twarzy: `tools/analiza/gesicht.py`, `gesicht_form.py`.
## Podział plików (każdy zmienia tylko swoje)
- A, kształt: `tools/blender/monte14.py`, `tools/blender/monte_form.json`; zadanie chmury `gesicht_a`.
- B, skóra, brwi, włosy, tatuaże, kolor oczu: `tools/blender/monte_haut.py` + nowy `tools/blender/monte_haar.py` (gdy potrzebny, linijkę wczytującą dopisuje A na prośbę w raporcie; do tego czasu exec na końcu monte_haut.py); zadanie `gesicht_b`.
- C, czapka, ubranie, dłonie, proporcje ciała: `tools/blender/monte_kappe.py`, `tools/blender/monte_marke.py`; zadanie `gesicht_c`.
- `monte_bild.py`, `monte_front.py` i `monte.sh` zostają bez zmian: wszyscy porównują te same kadry.
## Uruchamianie
`python -X utf8 tools/chmura.py gesicht_a "export bild"` (4 kadry, ok. 5 min), `"test"` (przód, 3/4, bok na neutralnym tle), `"front"`. Wynik w `out/job/<zadanie>/wynik_0/`. Chmura bierze całe `tools/`, więc plik zapisuj dopiero, gdy przechodzi `python -m py_compile` (treść wklejana przez tausch: sprawdzić, że każdy tausch trafia).
## Granice
Rzeźba i ręcznie malowana tekstura, stylizowana figurka: żadnego rzutowania zdjęć ani fotorealistycznego sobowtóra. Tatuaże: własny rysunek w tym samym miejscu, wielkości i charakterze. Prawdziwe klatki nie trafiają do repo ani do żadnej usługi.
