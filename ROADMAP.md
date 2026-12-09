# lib-eye: roadmapa

**Wersja planu:** 1.4.0 · **Data:** 2026-12-09

| Pakiet | Zakres | Stan |
| --- | --- | --- |
| T01 | Neutralny importer v1, walidacja, podstawowe metryki, syntetyczny przykład | IMPLEMENTED; integrated baseline CI PASS |
| T02 | Rekord kalibracji v2 i jawna konwencja osi | IMPLEMENTED; integrated baseline CI PASS |
| T03 | Dyspersja fiksacji, I-VT/I-DT, przerwy i metryki sesji | PLANNED |
| T04 | Mapowanie rzeczywistego eksportu APP, adaptery i jednostki fizyczne | PLANNED |
| T05 | Build i clean install w CI; audyt zależności, niezależna recenzja | Build/clean install PASS on integrated baseline; audit/review pending |

T01 odnosi się do [kontraktu APP](https://github.com/MatPomGit/app-mobile-eyetracking/blob/5abf2e81e81c7018f5be1d8c2971fa4de1c00da9/docs/measurement_contract.md), bez twierdzenia o zgodności z rzeczywistym eksportem. Walidacja urządzenia, zgoda na badanie, publikacja oraz wydanie pozostają odrębnymi bramkami.

## Dowody i kolejność prac

E8.0: main `bdee5c1ed53c8a6109134fd83148480429f6e329`, [push CI 48395860779](https://github.com/MatPomGit/lib-eye/actions/runs/48395860779): 74/74 testów, build sdist/wheel, czysta instalacja i smoke test API PASS. PR #6 scalono bez zarejestrowanej niezależnej recenzji (odstępstwo R2). PR #7 usuwa rozbieżność pinów build w CI; nowe zależności wymagają weryfikacji na finalnym SHA i recenzji. Następnie T03. Wydanie, rzeczywisty eksport APP i walidacja urządzenia pozostają osobnymi bramkami.
