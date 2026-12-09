# Runbook uruchomienia i wydania biblioteki

**Stan:** biblioteka rozwojowa v0.2.0 zintegrowana; pakiet niewydany. Python >=3.11, bez zależności wykonawczych.

## Weryfikacja i budowanie

Z przypiętej rewizji, w izolowanym środowisku:

```bash
python scripts/validate_repository.py --phase scaffold
python scripts/validate_documentation.py
python scripts/validate_pages.py
python -m unittest discover -s tests -v
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
python -m venv "$tmp/build-env"
export PIP_NO_CACHE_DIR=1
"$tmp/build-env/bin/python" -m pip install "build==1.2.2.post1"
"$tmp/build-env/bin/python" -m build --outdir "$tmp/dist"
sha256sum "$tmp/dist/"*
python -m venv "$tmp/install-env"
"$tmp/install-env/bin/python" -m pip install --no-index --no-deps "$tmp/dist/"*.whl
"$tmp/install-env/bin/python" -m pip check
(cd "$tmp" && "$tmp/install-env/bin/python" -I -c "import lib_eye")
```

W PR #7 izolowany frontend PEP 517 pobiera wymagania backendu z pyproject.toml. Setuptools sam buduje wheel; nie wymaga osobnego pakietu wheel. Piny backendu pozostają wyłącznie w manifeście. CI dodatkowo sprawdza metadane zainstalowanego pakietu i metryki syntetycznej sesji poza checkout. Polecenia powyżej opisują zmieniony workflow; wynik tej rewizji wymaga osobnego exact-SHA CI. Build może pobierać zależności, instalacja koła działa bez indeksu; bez uploadu, cache i publikacji.

## Dowód E8.0

2026-12-09, GitHub-hosted Ubuntu/Python 3.11, main `bdee5c1ed53c8a6109134fd83148480429f6e329`, [run 48395860779, job 148631943721](https://github.com/MatPomGit/lib-eye/actions/runs/48395860779): 74/74 testów (0.460 s), walidatory, sdist/wheel, clean install, pip check i smoke test API PASS. Hash wheel: `9da939c1a18a91d72072ff4ff444d021314d813b5cab71ec261e8b028738d9a3`; sdist: `e89a57d93e0e1d9dc1ca2e194b88a5862cb3c30f088c9251b10cf0ef1c1b7596`. Artefakty tymczasowe usunięto; hashe dotyczą konkretnego przebiegu, nie stanowią dowodu bitowej reprodukowalności ani wydania. Dowód dotyczy poprzednich pinów backendu i nie zastępuje testu PR #7.

## Dowód poprzedniej rewizji PR #7

2026-12-09, Ubuntu/Python 3.11, `45020b3a670ef6feef436938e61543b783981bf0`, [run 48399637369, job 148645525841](https://github.com/MatPomGit/lib-eye/actions/runs/48399637369/job/148645525841): 75/75 testów (0.387 s), izolowany build, czysta instalacja, pip check, smoke API oraz Pages PASS. Wheel SHA-256 `b0f4cc73edd61ac6a2276354a744c960be7b45d9a5db05278b32959e0d2bc549`; sdist `35ed5ee162e3437cdb0c2a419dbde1da4d0f99335ccf1d42e8ffc9a5897f58a1`. Zero przesłanych artefaktów. Dowód historyczny, odrębny od finalnej rewizji E4 z PEP 639 i samym setuptools.

## Diagnostyka i rollback

Błąd Missing dependencies w [run 48396288595](https://github.com/MatPomGit/lib-eye/actions/runs/48396288595) wynika z różnicy między pinami backendu w manifeście i CI. Sprawdź logi oraz SHA, przywracaj wcześniejsze piny i workflow razem przez uprawniony revert, bez modyfikowania snapshotów badań. Przed integracją można zamknąć PR. Nie publikuj pakietu ani danych uczestników. Audyt przechodnich zależności budowania, licencji, rzeczywistego konsumenta i sprzętu pozostaje otwarty.

Zobacz [instalację](installation.md), [release](releases.md), [kompatybilność](compatibility.md) i [supply-chain](security/supply-chain.md).

## Administracyjna bramka `main`


Stan stwierdzony 2026-12-09: aktywny ruleset `29137081` zawierał jedynie `deletion` i `non_fast_forward` oraz `bypass_mode: always`. Nie wymuszał zatwierdzonego PR ani obowiązkowego CI. Dokumentacja i zielone testy nie zmieniają konfiguracji GitHub.

Przed wydaniem wymagaj `Require a pull request before merging`, niezależnego `APPROVED` i `Require status checks to pass` dla sprawdzonego joba `validate` (workflow `Scaffold CI`). Ustal poprawną tożsamość źródła checka, ogranicz bypass i bezpośrednie zapisy do `main` oraz przetestuj odmowę merge bez recenzji. W repo prywatnym `validate` może być pominięty; zapewnij uprawnioną kontrolę exact SHA zamiast traktować `SKIPPED` jako dowód. Do czasu faktycznego wdrożenia bramki obowiązuje `GATE_UNENFORCED / HOLD`.

E8.0 potwierdził brak zarejestrowanej niezależnej recenzji PR #6 w momencie audytu po scaleniu. Jest to odstępstwo R2; aktualny ruleset potwierdza GATE_UNENFORCED; pełny odczyt klasycznej ochrony gałęzi zwrócił HTTP 403. Zmiana administracyjna wymaga osobnej zgody. Nie traktuj zielonego CI jako zgody na wydanie.
