# lib-eye: roadmapa

**Wersja planu:** 1.0.0 · **Data:** 2026-12-03 · **Priorytet:** P2 (uruchomić po potwierdzeniu odbiorcy lub środowiska)
**Szacunek:** 3–4 po wyborze odbiorcy PR do odbioru zaplanowanego zakresu. To liczba pakietów pracy, nie procent gotowości ani gwarancja wydania.

## Punkt wyjścia

Szkielet z placeholderami bez kodu i bez potwierdzonego konsumenta; zakres eye trackingu jest propozycją, nie wdrożeniem.

Wersja źródłowa zapisana w metadanych: `0.1.0`.

Źródła: [main 790c4732e8](https://github.com/MatPomGit/lib-eye/commit/790c4732e864d107be4de6816ec69ba42cf4b2c8) · [README](https://github.com/MatPomGit/lib-eye/blob/790c4732e864d107be4de6816ec69ba42cf4b2c8/README.md) · [PROJECT_STATE.yaml](https://github.com/MatPomGit/lib-eye/blob/790c4732e864d107be4de6816ec69ba42cf4b2c8/PROJECT_STATE.yaml).

## Kolejność realizacji

1. **Pierwsze zadanie.** Potwierdzić jeden istniejący eksport, np. z `app-mobile-eyetracking` jako kandydatem. Zdefiniować punkty spojrzenia, jednostki, układ współrzędnych, czas i jakość próbki.
2. **Weryfikacja.** Zbudować jeden importer danych offline. Przetestować poprawne próbki, mrugnięcie/brak danych i przeliczanie współrzędnych na znanym przykładzie syntetycznym.
3. **Odbiór i dalszy zakres.** Odebrać jeden niedrażliwy fixture u odbiorcy. Bez budowy estymatora z wideo, obsługi SDK producentów i agregacji danych uczestników na tym etapie.

## Kryterium zamknięcia

Pakiet albo minimalny przepływ offline zweryfikowany poza checkoutem, udokumentowane testy na docelowym SHA i jeden opisany przypadek użycia. Walidacja urządzenia wyłącznie tam, gdzie jest wymagana przez zakres. Stabilne wydanie wymaga dodatkowo niezależnej recenzji, licencji, zgodności kontraktu, autoryzacji oraz testu instalacji wydanego artefaktu.
