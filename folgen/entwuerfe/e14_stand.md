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
