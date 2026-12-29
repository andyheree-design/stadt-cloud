# E14: stan pracy (29.12, wieczór)
6 agentów padło ok. 19:15 przez zerwane połączenie. Nie wznawiać ich (duży kontekst): nowe wąskie zadania typu `stadt-bau`, najwyżej 2 naraz.

| Część | Stan | Następny krok |
|---|---|---|
| Scenografia A | GOTOWE: 8 glb, absturz14 (t00–t98) i statue14 poprawione i obejrzane | test w silniku (zwykły GLTFLoader z materiałami); brak tłumu |
| Wnętrza B | GOTOWE: 8 glb w `public/stadt/w14`, obejrzane, ≤ 6 MB; garage14 wymaga MeshoptDecoder | test w silniku |
| Figurka w silniku | DZIAŁA: eksport z 19:08 = obecny `monte_export.py`; arkusz `out/held_probe/klein.jpg` (przebieg stills 52582822034): pozy, mrugnięcie, usta do klipu „Wer redet”, hook z oka. Do poprawy: kąciki ust przy szerokim uśmiechu wychodzą za daleko, brwi za rzadkie z bliska | razem z podobieństwem |
| Klipy (`mowa`) | ostatni przebieg udany, wynik w `out/job/mowa` | wybrać klipy do ujęć |
| Podobieństwo A/B/C (`e14_aehnlichkeit.md`) | agenci ledwo zaczęli, tylko analiza | A kształt → B skóra → C ubranie, po kolei |

Potem: montaż ujęć → podgląd 10 s do użytkownika → ocena → pełny render.

Kolejność teraz: 1) podobieństwo A kształt → B skóra, brwi → C ubranie; 2) komponent sceny (GLTFLoader + MeshoptDecoder) i 16 miejsc w silniku, jeden arkusz; 3) wybór klipów; 4) podgląd 10 s.
Arkusze stills pobierać przez `tools/folge.py` → `api()` (na laptopie nie ma `gh`).

## 29.12, ok. 20:00
- Pomiar: neutralna twarz mieści się w granicach, poza wargami (+44/+23 %) i nosem (ok. 5 mm za krótki). Wielkie odchyłki z `monte_final` brały się z min (uśmiech), nie z kształtu.
- Zmienione: `monte_form.json` (nos, wargi), `monte14.py` (uśmiech węższy, powieki .80, wargi, skóra cieplejsza, 2× więcej brwi), `monte_kappe.py` (daszek wygięty), `monte_export.py` („breit” o połowę mniejszy). Przebieg `gesicht_a` → `out/job/gesicht_a`, `out/gesicht_a.log`. Po akceptacji: `python -X utf8 tools/held.py`.
- Miejsca w silniku: `src/videos/stadt/Ort14.tsx` (Ort14, Himmel14, Sonne14, KADRY14), próba `python -X utf8 tools/klatki.py Ort14Probe 0-22` → `out/klatki/Ort14Probe`.
- Klipy: 10 ujęć M ma wav i `lippen` (39,7 s): wer_redet, frueher, braucht_man, sorten, auto, meerblick, toaster, brennt_nase, camper, oh_nein. Zgodność słów niesprawdzona.
- UWAGA: `folgen/e14.json` ma jeszcze STARĄ historię; przepisać według `e14_wzor.md` przed montażem.

## 29.12, ok. 20:20: podgląd 10 s zmontowany, bez lektora
- Podobieństwo A/B/C zrobione i w silniku (14 z 16 cech w granicy). Brwi i rzęsy leżą na skórze (`treffer` w monte14.py), daszek jaśniejszy i niżej z przodu, zęby bez szpar.
- 16 miejsc sprawdzonych w silniku (`out/ort14_klein.jpg`); statue14 i garage14 poprawione w kodzie, niewyrenderowane ponownie.
- Słowa 10 klipów zgodne ze scenariuszem.
- `src/videos/stadt/StadtE14.tsx` (kompozycja `E14Vorschau`), czasy w `public/stadt/e14v/timeline.json` (lektor SZACOWANY), 6 ujęć, 10,25 s. Klatki: `python -X utf8 tools/klatki.py E14Vorschau <klatki> <pliki>`; arkusz `out/e14_klein.jpg`.
- CZEKA NA ZGODĘ użytkownika: tekst lektora + płatne nagranie głosu. Potem: głos → prawdziwe czasy → dźwięk → render 10 s → ocena → reszta ujęć.
