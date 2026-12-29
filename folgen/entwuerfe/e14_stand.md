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

## 29.12, ok. 20:30: głos zablokowany
- Użytkownik ZATWIERDZIŁ tekst lektora i nagranie (29.12). `folgen/e14.json` = nowa historia (20 ujęć, stara w `folgen/entwuerfe/e14_alte_historia.json`).
- ElevenLabs: 401 `payment_issue`, nieopłacona faktura, nic nie nagrano. Po opłaceniu przez użytkownika: `python -X utf8 tools/folge_ton.py stimme e14` (449 znaków, jedno nagranie), potem czasy z `public/stadt/e14/vo.json` do `e14v/timeline.json`.
- Niemy podgląd: `python -X utf8 tools/render_warte.py E14Vorschau 20 out/e14_stumm.mp4`, log `out/render_e14.log`.

## 29.12, ok. 20:50: głos jest, miks jest
- Lektor nagrany z DARMOWEGO konta (`ELEVEN_KLUCZ=Elevenlabs.free.key.txt`), cos 0,96–0,975 do E01–E04. Przed publikacją wyjaśnić licencję (plan darmowy) albo nagrać z płatnego konta.
- `python -X utf8 tools/e14_ton.py` → prawdziwe czasy + `mix.wav` (lokalnie). Główna postać = Ben. Klip `frueher` wycięty na nowo.
- Render: `python -X utf8 tools/render_warte.py E14Vorschau 20 out/e14_stumm.mp4 0 <klatka błysku>`, potem dołożyć `public/stadt/e14v/mix.wav`.
- Całość: lektor 17,5 s + klipy ok. 38,6 s = ok. 56 s, do progu zarobku (>60 s) brakuje kilku sekund: dłuższe żarty obrazem (katastrofa, mieszkańcy).

## Stan 29.12. wieczór
- Ben: `tools/blender/ben14.py`, części `public/stadt/f12/ben_*`; podgląd wczytuje go przez `ladeModelle()` (B-105). Sprawdzić kolczyk z boku.
- Świat Montego gotowy (Buxtehude + wnętrza); `buero14` kontrast 31, próg 35: rozjaśnić przed pełnym filmem.
- Płatna karta: `python -X utf8 tools/gpu.py E14Vorschau 0 658 out/e14_gpu.mp4 3 3 4 55`; RTX 4090: 3,8 min, ok. 0,06 $. Zgoda: jedna maszyna na próbę, razem najwyżej 3 $.
- B-107: 5 zepsutych klatek na karcie, poprawka w Fx.tsx/R6.tsx, strażnik `tools/ausreisser.py`.
- Dalej: dokleić `public/stadt/e14v/mix.wav`, bramka, wysłać podgląd, czekać na ocenę.
