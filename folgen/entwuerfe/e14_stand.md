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
- 21:40: poprawka B-107 NIEsprawdzona na karcie. RTX 5090 (COMMUNITY) po 8 min nadal się instalowała, maszyna skasowana. `out/e14_gpu*.mp4` = wersja z 5 zepsutymi klatkami, NIE wysyłać. Najpierw sprawdzić darmowy render: `out/render_e14.log`, `out/e14_podglad_stadt.mp4` + `tools/ausreisser.py`.
- Podgląd `out/e14_podglad_stadt.mp4` (darmowy render, 0 zepsutych klatek, bramka OK) wysłany 29.12, CZEKAĆ NA OCENĘ użytkownika przed resztą ujęć.

## Pełny E14 po zgodzie na render
- Użytkownik zlecił pełny render GPU. Podkład E02 i E03 to ten sam lokalny remotion-shorts/public/stadt/e01v3/music_orig.wav. Nowy miks i timeline w e14film, WAV wyłączony z gita. Preview e14v pozostaje.
- Commit 0f3d90f, StadtE14, 3784 klatki 60fps, 47 ujęć, 20 kwestii, 63,07 s, miks -13,5 LUFS. TSC i py_compile OK. Wystartował RunPod RTX 4090 Secure, limit procesu 2 USD. Log out/e14_film_gpu2.log, obraz out/e14_film_gpu.mp4. Docelowy WAV public/stadt/e14film/mix.wav. Głos z free do oceny, do monetyzacji wygenerować na płatnym planie.
- Korekta 38e3bb6 przesuwa pauzę w napisach po ab. Pierwsze 605 klatek z GPU miało B-107 na 389 i 391. Sprawdzić cały film, naprawić tylko uszkodzone części. GPU skrypt rozumie STADT_PARTS (początki części co 55).
- E14_stadt_review.mp4 to pierwszy montaż, nie wysyłać. GPU 11,1 min ok. 0,16 USD, potwierdzone WebGL hardware accelerated. 3784 klatki z 69 części. Bramka OK. B-107 wykrył 389/391, 2055, 2361, 3091, 3163, 3638. 839 to ruch ust. Poprawki na 4090 (20 części, P=3 CONC=2) z d16fdaf, log e14_gpu_fix.log. Składanie python out/e14_mux.py E14_stadt.mp4 e14_gpu_fix, potem sprawdzenie python out/e14_scan.py out/E14_stadt.mp4 oraz tools/stadt_gate.py --sidecar.
- Drugi render 20 części 5,1 min ok. 0,08 USD. Wersja E14_stadt.mp4 też robocza. Nowy test pasów w tools/ausreisser.py wyłapał pasy przez 3 kolejne klatki 1942–1944 oraz błędy dogrywki 398, 2325, 2553. Dogrywka szeregowa P=1 CONC=1 z e14_gpu_serial przed e14_gpu_fix.

## Pełna wersja gotowa do oceny
- Ostateczny plik out/E14_Wir_leben_auf_Montes_Kappe.mp4, 285298170 B. 1080×1920, stałe 60/1, 3784 klatki, oba strumienie 63,066667 s, AAC 256k. Miks z oryginalnym lokalnym music_orig.wav z E02 i E03. Nie publikowano.
- Render RTX 4090 Secure, ostatnie 220 klatek P=1 CONC=1, 2,5 min około 0,04 USD. Trzy zadania razem szacunkowo 0,28 USD na podstawie czasów i stawki 0,89 USD/h. API po zakończeniu pokazuje zero podów. Na przyszłość testować P=1 CONC=1, trzy procesy dały uszkodzenia.
- Składanie ze źródeł lokalnych: python -X utf8 out/e14_mux.py NOWA_NAZWA.mp4 e14_gpu_serial e14_gpu_fix. 69 części, 21 z dogrywek. Nie używać plików review ani E14_stadt.
- Bramka tools/stadt_gate.py --sidecar bez błędów, -13,5 LUFS, YAVG 75/104/156. Test pasów czysty. tools/ausreisser.py oznacza tylko klatkę 839 (24 piksele). Ręcznie sprawdzono 837–841 w gotowym MP4, zmiana to otwarcie ust na Nö, obraz poprawny. Nie wyłączono tego ostrzeżenia.
- Nagranie ElevenLabs Free nie ma licencji komercyjnej. Przed monetyzacją podmienić lektora i sprawdzić prawa do podkładu i cytatów. Link https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform

## E14 V2 — korekta na życzenie widza
- Punkt wyjścia out/E14_Wir_leben_auf_Montes_Kappe.mp4 nietknięty. Kopia źródeł i miksu w out/e14_v1_backup.
- Oryginalne 10 nagrań, ograniczona regulacja wysokości z zachowaniem formantów, dopasowanie widma i kompresja poszczególnych fraz. Cztery miejskie wstawki Adam/e14stadt2 z konta Free w lokalnym JARVIS-STUDIO.
- Ben i jeż w pierwszej i przedostatniej scenie, Buxtehude na czapce, wyścig Hase und Igel i 3. miejsce Bena jako przejście do CTA. Przebudowane wszystkie sceny Bena, nowe przejścia.

- V2 montaż 3974 klatki, 66,23 s. 10 głosów +2,9 do +3,8 dB na porównywanych odcinkach miksu, średnia około +3,4 dB. Po odsłuchu poprawiono ostatnie wow, kolejność napisów w garażu i ogon nein. Ruch ust auto, sorten, oh_nein przeliczony. Kontrola Bena przez node out/checkBen14.cjs (StadtE14 używa SZENEN, nie e14Shots). Projekt przeszedł tsc.
- Pierwsze źródło obrazu V2: 9af691d, RTX 5090, pliki out/e14_v2_gpu/part_*.mp4 po 110 klatek. Miks V2 lokalny. Zapis roboczy po korekcie napisów i ustawienia Bena przy liście. Nie sklejać z częściami V1.

## 30.12: V2 sklejona i sprawdzona
- Plik `out/E14_V2c_Montes_Kappe.mp4` (3974 kl., 66,23 s, -11,3 LUFS), lekka kopia `out/E14_V2_podglad.mp4`. Bramka bez błędów. NIE używać `E14_V2_Montes_Kappe.mp4` (biały błysk B-49 w 4,57 s) ani `out/e14_v2_wisch`.
- B-49: piana w przejściu „live” (Bux14.tsx) przyciemniona, część 220 z RTX 5090, 0,08 $. Składanie: `python -X utf8 out/e14_v2_mux.py NOWA.mp4 e14_v2_gpu3 e14_v2_clean e14_v2_redo`.
- ausreisser: 0, 246, 839, 2201, 2308, 2400 obejrzane = cięcia, mrugnięcia, usta; obraz poprawny.
- Użytkownik 30.12: rendery robić na płatnej karcie. CZEKA NA OCENĘ V2. Nie publikowano.

## 30.12 12:15
Tekst V3 w e14_v3_text.md czeka na zgodę. Agenci: Ben, mieszkańcy, garaż, kształt twarzy, skóra, Fall14, Auftakt14, studio14 (kulisse_c). Podgląd probe3 padł (heldInfo przed ladeHeld), naprawione w StadtE14 (niezacommitowane); przed kartą zawsze darmowa klatka.

## 30.12 ok. 12:35
Auftakt14 wpięty (klatki 0-189, własny ThreeCanvas; STADT_PARTS musi mieć granicę 190). Render ruchu: out/auftakt_gpu1.mp4. BenNeu14, twarz Montego (gesicht_a/b), Fall14 v3, studio14 w toku. Klatki v3e w toku.

## 30.12 po południu
- Nowy Ben (BenNeu14) podmieniony globalnie przez BEN_ERSATZ w R6; ładuje go ladeLeute14.
- studio14.glb w public, w StadtE14 zastępuje buehne14, ryby pływają (FISCHE).
- Twarz runda 2 obejrzana (monte_gesicht_a2.jpg), eksport held w toku (out/held_v3.log), potem tools/held.py i ponowny pomiar wysokości czapki.
- Tekst i lektor gotowe: e14_v3_text.md. Następne: klip z chlebem, nowa oś czasu, sceny ucho/gołąb/willa/camper.
- 30.12 13:20: V3 kompletna w StadtE14 (sceny: Riese14, Strasse14, Finale14, villa14, taube14). Ben i mieszkańcy KLOCKOWI (Roblox, B-114). Oś i miks: out/e14_v4_ton/ (66,8 s). Płatny render całości: out/e14_v3_a.mp4, log out/gpu_v3_a.log, kawałki out/e14_v3_a/part_*.mp4 (CHUNK 95; poprawka = STADT_PARTS=początki kawałków, nowy plik wyjściowy).
- Potem: leer.py, ausreisser.py, arkusz całości, złożenie z mix.wav (deliver), stadt_gate, wysłanie. NIE publikować bez zgody.
- 30.12 13:45: V3 CAŁA wyrenderowana i poprawiona: out/e14_v3_c.mp4 (4008 kl., 39 Mb/s; = a + 12 kawałków b). E14 razem ok. 1,67 $ z 3 $. Klatka 423 (pasy, jednorazowy błąd karty) naprawiona. Oddanie: out/oddanie/StadtE14_V3.mp4 (≤30 MB) i StadtE14_V3_HQ.mp4 (pełna jakość, do wrzucenia). Dalej: bramka, wysłanie użytkownikowi, NIE publikować bez zgody.
- 30.12 14:05: bramka V3 zielona (−13,6 LUFS), film wysłany użytkownikowi. Czekam na ocenę. Przed publikacją: głos lektora z darmowego konta ElevenLabs nie ma licencji komercyjnej.
- 30.12: OPUBLIKOWANY na YouTube na prośbę użytkownika: https://youtube.com/shorts/IAdc6Hxm0qc (publiczny, playlista alle Folgen, AI-use = Yes, prawa autorskie bez uwag). Plik: out/oddanie/StadtE14_V3_YT.mp4. TikTok wrzuca użytkownik. Statystyki 31.12 i 1.01. Bez mieszkańców z komentarzy.
