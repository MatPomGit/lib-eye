# lib-eye: roadmapa

**Wersja planu:** 1.5.0 · **Data:** 2026-12-09

| Pakiet | Zakres | Stan |
| --- | --- | --- |
| T01 | Neutralny importer v1, walidacja, podstawowe metryki, syntetyczny przykład | IMPLEMENTED; integrated baseline CI PASS |
| T02 | Rekord kalibracji v2 i jawna konwencja osi | IMPLEMENTED; integrated baseline CI PASS |
| T03 | Dyspersja fiksacji, I-VT/I-DT, przerwy i metryki sesji | PLANNED |
| T04 | Mapowanie rzeczywistego eksportu APP, adaptery i jednostki fizyczne | PLANNED |
| T05 | Build i clean install w CI; audyt zależności, niezależna recenzja | Build/clean install PASS on integrated baseline; audit/review pending |
| T06 | Web Playground: lokalna analiza okulograficzna w przeglądarce (GitHub Pages, Pyodide/WASM) | PLANNED |

T01 odnosi się do [kontraktu APP](https://github.com/MatPomGit/app-mobile-eyetracking/blob/5abf2e81e81c7018f5be1d8c2971fa4de1c00da9/docs/measurement_contract.md), bez twierdzenia o zgodności z rzeczywistym eksportem. Walidacja urządzenia, zgoda na badanie, publikacja oraz wydanie pozostają odrębnymi bramkami.

## Dowody i kolejność prac

E8.0: main `bdee5c1ed53c8a6109134fd83148480429f6e329`, [push CI 48395860779](https://github.com/MatPomGit/lib-eye/actions/runs/48395860779): 74/74 testów, build sdist/wheel, czysta instalacja i smoke test API PASS. PR #6 scalono bez zarejestrowanej niezależnej recenzji (odstępstwo R2). PR #7 usuwa rozbieżność pinów build w CI; naprawa na SHA 53af08d8efbce9d423c56b66f6c9250f7d302577: [CI 48397873201](https://github.com/MatPomGit/lib-eye/actions/runs/48397873201), 75/75 testów i izolowany build/clean install PASS; niezależna recenzja pozostaje otwarta, nowa rewizja planu wymaga ponownego CI. Następnie T03. Wydanie, rzeczywisty eksport APP i walidacja urządzenia pozostają osobnymi bramkami.

## T06: Web Playground

Cel: demonstrator kanonicznego API lib-eye wykonywanego lokalnie w przeglądarce, bez serwera obliczeniowego i bez kopiowania algorytmów do JavaScript. GitHub Pages dostarcza wyłącznie statyczne zasoby. T06a–T06c mogą rozpocząć się po integracji PR #7; funkcje T06d zależą od ukończenia T03. Adaptery T04 są osobnym zakresem.

| Etap | Zakres i kryterium odbioru |
| --- | --- |
| T06a | ADR i prototyp: przypięty Pyodide/WASM zgodny z Python >=3.11; import wheel z tego samego SHA, sprawdzenie licencji, hashy, rozmiaru i możliwości hostowania w zatwierdzonym budżecie. Porównanie wyników z CPython dla fixture v1/v2. |
| T06b | Minimalny interfejs HTML/CSS/JS: wybór lokalnego JSON, syntetyczny przykład, walidacja, metryki błędu i kompletności, eksport wyników JSON/CSV. Obliczenia w Web Worker; czytelny błąd, anulowanie, limit danych i reset stanu. Bez kont, backendu, kamery i telemetrii. |
| T06c | Wizualizacja: trajektoria w znormalizowanym układzie ekranu, punkty celu, jawne przerwy i statusy próbek. Osie i jednostki zgodne z kontraktem; v1 wymaga potwierdzenia konwencji przez użytkownika. |
| T06d | Po T03: wizualizacja fiksacji/sakkad, parametry I-VT/I-DT, mapa cieplna z jawną metodą agregacji; wyniki wyłącznie z kanonicznego API Python. |
| T06e | Testy przeglądarkowe Chromium/Firefox, zgodność z CPython (syntetyczne fixture, jawna tolerancja liczbowa), przypadki negatywne, brak wysyłania danych wejściowych, kontrola pamięci, responsywność i obsługa klawiaturą. Bez zapisu danych uczestników i artefaktów testów w Git. |
| T06f | Przegląd odrębnej polityki zasobów JS/WASM, allowlista i hashe, licencje, model zagrożeń, test gotowego statycznego pakietu, jawne zatwierdzenie publikacji i rollback. Deployment dopiero po odrębnej zgodzie właściciela. |

Bramki: przypięty runtime i zasoby o sprawdzonych licencjach; brak niekontrolowanego CDN; domyślnie zasoby z tego samego origin, po sprawdzeniu budżetu; brak wysyłania danych badawczych, brak automatycznego zapisu w storage; walidacja rozmiaru i czasu przetwarzania. Jeżeli runtime nie mieści się w zatwierdzonych limitach, wstrzymaj publikację i przedstaw wariant bez łamania zero-spend. Nie zmieniaj obecnej polityki Pages przed zatwierdzeniem projektu bezpieczeństwa. Status T06 pozostaje PLANNED do faktycznego wykonania.
