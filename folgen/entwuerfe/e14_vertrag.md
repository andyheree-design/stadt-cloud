# E14: umowa między agentami
Wzór = film `~/tiktok-ref/ziel/video.mp4`, granice ujęć `~/tiktok-ref/ziel/cuts.json` (60 ujęć, numeracja od 0). Układ scen: `folgen/entwuerfe/e14_wzor.md`. Styl i zawartość jak we wzorze, tylko ze światem Montego. Nic ponad wzór.

## Miary (three.js: metry, y w górę, kamera od +z; w Blenderze przód = −y)
- Monte stoi w (0,0,0), wysokość 1,8 m, twarzą do +z. Podłoga y = 0. Tło ok. z = −4, szerokość ±4 m, wysokość ≥ 6 m. Między kamerą a postacią pusto.
- Pliki: `public/stadt/w14/<nazwa>.glb`, każdy ≤ 40 MB (30.12: limit podniesiony na życzenie użytkownika, jakość ważniejsza), tekstury w środku (do 2048 px), bez świateł i kamer. Elementy ruchome jako osobne węzły o czytelnych nazwach, punkt obrotu w zawiasie.
- Kolor tła zawsze w kontraście do czarnego ubrania. Znak GET ON MY LVL = `marke()` z `tools/blender/monte_marke.py` (własny rysunek). Inne marki: własne rysunki, bez prawdziwych logo.

## Zasady pracy
- Laptop ma mało RAM: Blender, rendery i rozpoznawanie mowy tylko w chmurze (`python -X utf8 tools/chmura.py <zadanie> "<arg>"`). Każdy ma własne zadanie i nie używa cudzego: `held`, `kulisse_a`, `kulisse_b`, `mowa`. Zadania `monte` nie uruchamiać.
- Commit tylko swoich plików: `python -X utf8 tools/schloss.py "opis" plik …`. Nigdy `git add -A`, reset, stash, checkout. Repo jest PUBLICZNE: żadnych cudzych nagrań, klatek ani zdjęć.
- Bez płatnych usług (ElevenLabs, vidIQ, RunPod), bez publikowania, bez kasowania cudzych plików, bez zmian w `folgen/e14.json`, `tools/folge.py`, `monte*.py` (chyba że zadanie mówi inaczej).
- Obrazy oglądać jako jeden arkusz w małej rozdzielczości. Wady poprawiać samemu; gdy coś nie działa po 3 próbach, napisać to wprost w raporcie.
- Raport ≤ 300 słów: ścieżki plików, co sprawdzone i jak, co nie działa.
