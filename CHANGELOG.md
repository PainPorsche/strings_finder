# Changelog

## [1.0.3] - 2026-11-27

Wydanie po przeglądzie bezpieczeństwa – szczegóły, pomiary i sposób odtworzenia w
[docs/bezpieczenstwo/przeglad-2026-11.md](docs/bezpieczenstwo/przeglad-2026-11.md).

### Bezpieczeństwo
- SF-3: GUI wczytuje najwyżej 1 000 000 łańcuchów – plik 256 MiB z samymi krótkimi łańcuchami zajmował wcześniej
  ok. 11,6 GiB pamięci (CWE-770), teraz ok. 600 MiB. Przy przekroczeniu limitu pojawia się ostrzeżenie.
- SF-4: GUI pokazuje najwyżej 10 000 znaków w wierszu – jeden łańcuch 256 MiB blokował okno na dziesiątki sekund
  (CWE-400). Kopiowanie i zapis obejmują całe łańcuchy.
- SF-5: narzędzia CI i budowania wydań są przypięte wersjami i sumami SHA-256 (`.github/requirements/`), a paczki
  budowane są bez pobierania niesprawdzonych zależności (CWE-494).
- SF-6: niepoprawna wartość opcji `-n`/`-m` jest wypisywana z oczyszczonymi znakami sterującymi (CWE-150).
- SF-7: wersja terminalowa wypisuje łańcuchy prosto z bufora pliku – szczyt pamięci przy jednym łańcuchu 128 MiB
  spadł z 527 MiB do 143 MiB (CWE-400). Wynik jest identyczny jak wcześniej; na Windows wiersze kończą się teraz
  znakiem LF, tak jak na pozostałych systemach.
- Workflow OpenSSF Scorecard nie ma już uprawnień `read-all`.

### Dodane
- Testy regresji bezpieczeństwa w `tests/test_bezpieczenstwo.py` – po jednym dla każdego znaleziska.
- `SECURITY.md` z zasadami zgłaszania podatności.
- CodeQL (Python i workflowy GitHub Actions) w CI, Dependabot dla zależności CI.
- Wydania zawierają plik `.sigstore.json` z podpisem atestacji.

## [1.0.2] - 2026-11-27

### Poprawione
- Ikona okna działa na Windows z Pythonem 3.14: Tk dostaje warianty 64 i 32 px zamiast obrazu 512 px,
  którego nie potrafiło zamienić na ikonę okna (w 1.0.1 okno nie miało tam ikony, w 1.0.0 program się wysypywał).
- CI: testy na Pythonie 3.9 pod Linuksem działają na Ubuntu 24.04 (obraz `ubuntu-latest` nie ma już Pythona 3.9).

## [1.0.1] - 2026-11-27

Wydanie poprawkowe: program działa na innych komputerach, ma zabezpieczenia przed złośliwymi plikami,
a repozytorium wprowadza praktyki opisane w README („Bezpieczeństwo i standardy”).
To pierwsze wydanie z sumami `SHA256SUMS` i atestacją pochodzenia (SLSA) – wydanie 1.0.0 ich nie ma.

### Poprawione
- Wersja okienkowa działa samodzielnie – nie wymaga już pliku `strings_finder.py` obok
  (wcześniej kończyła się błędem `ModuleNotFoundError`). Test pilnuje zgodności obu wersji.
- GUI nie wysypuje się, gdy ikony nie da się wczytać (brak pliku, uszkodzony PNG, Tk bez obsługi PNG) –
  ikona jest wtedy pomijana.
- Czytelny komunikat zamiast awarii, gdy brakuje modułu `tkinter`, Tk jest starsze niż 8.6
  (np. systemowy `/usr/bin/python3` na macOS) albo nie ma ekranu (`DISPLAY`).
- `strings_finder.py plik | head` nie kończy się już tracebackiem (`BrokenPipeError`), Ctrl+C kończy program cicho.
- Kółko myszy na Linuksie (X11) zmienia minimalną długość.
- Skracanie katalogu domowego do `~` w panelu bocznym działa tylko dla początku ścieżki.

### Bezpieczeństwo
- Limit rozmiaru wczytywanego pliku (CLI 1024 MiB, opcja `-m`/`--max-rozmiar`; GUI 256 MiB) – CWE-400/770.
  Wcześniej `strings_finder.py /dev/zero` zajmował ~6 GB pamięci w kilka sekund.
- Odrzucanie plików, które nie są zwykłymi plikami (urządzenia, potoki, katalogi).
- Nazwy plików są oczyszczane z sekwencji sterujących przed wypisaniem do terminala (`-f`, komunikaty błędów) – CWE-150.
- GUI wyświetla maksymalnie 50 000 wierszy, żeby nie zawiesić się na dużych plikach.

### Dodane
- `pyproject.toml` (instalacja `pip install .`, polecenia `strings-finder` i `strings-finder-gui`), `--version`.
- Testy (`pytest`) na Linuksie, macOS i Windows; CI z `ruff`, `bandit` i `mypy`; OpenSSF Scorecard, Dependabot.
- Docstringi (PEP 257) i type hints (PEP 484) w module terminalowym.
- Pliki wydania (paczki, `SHA256SUMS`) budowane automatycznie przez GitHub Actions, z atestacją pochodzenia (SLSA).
- Sekcja „Bezpieczeństwo i standardy” w README: zabezpieczenia, spełniane standardy, weryfikacja wydania
  i zgłaszanie podatności.
- Szybsze wyszukiwanie łańcuchów (wyrażenie regularne zamiast pętli po bajtach).

## [1.0.0] - 2026-11-26

- Pierwsze wydanie.
