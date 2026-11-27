# Przegląd bezpieczeństwa / Security review – 2026-11

[Wersja PL](#wersja-pl) | [Wersja ENG](#wersja-eng)

## Wersja PL

### Zakres

- Przeglądany kod: wersje 1.0.0–1.0.2 (ostatni commit `8fb1b05`), poprawki w wersjach 1.0.1 i 1.0.3.
- Metody: ręczny przegląd kodu i workflowów pod OWASP Secure Coding Practices i CWE Top 25, PoC z pomiarem pamięci i czasu, `ruff`, `bandit`, `mypy`, `zizmor` (workflowy GitHub Actions), `gitleaks` (cała historia gita), OpenSSF Scorecard.
- Nie dotyczy programu: sieć, kryptografia, pliki tymczasowe, deserializacja, uruchamianie procesów, uprawnienia administratora, trwałe zmiany w systemie.

### Model zagrożeń

- **Zasoby:** pamięć i procesor komputera użytkownika, jego terminal, autentyczność wydań.
- **Granice zaufania:** zawartość i nazwa pliku wejściowego, argumenty wiersza poleceń, łańcuch budowania wydań (PyPI, GitHub Actions).
- **Atakujący:** autor złośliwego pliku (np. zadania CTF), przejęta zależność narzędzi budowania. Inny proces na tym samym koncie ma i tak dostęp do plików użytkownika, więc nie jest realnym wektorem.

### Znaleziska

| ID | Waga | CWE | Problem | Dotyczy | Naprawione | Test regresji |
|---|---|---|---|---|---|---|
| SF-1 | średnia | 400, 770, 20 | Wczytywanie całego pliku bez limitu i bez sprawdzenia typu – `strings_finder.py /dev/zero` zajmował ok. 6 GB w mniej niż 5 s | 1.0.0 | 1.0.1 | `test_sf1_*` |
| SF-2 | niska | 150 | Nazwa pliku z sekwencjami escape trafiała do terminala (np. zmiana tytułu okna) | 1.0.0 | 1.0.1 | `test_sf2_*` |
| SF-3 | średnia | 770 | GUI trzymało w pamięci nieograniczoną liczbę łańcuchów – plik 32 MiB z wzorcem `AAAA\0` zajmował 1489 MiB, plik 256 MiB ok. 11,6 GiB (ekstrapolacja) | 1.0.0–1.0.2 | 1.0.3 | `test_sf3_*` |
| SF-4 | niska | 400 | Jeden ogromny łańcuch trafiał w całości do pola tekstowego Tk – łańcuch 32 MiB blokował okno na 5,6 s | 1.0.0–1.0.2 | 1.0.3 | `test_sf4_*` |
| SF-5 | niska | 494, 1357 | Workflow wydań instalował `build` i `pytest` z PyPI bez przypiętych wersji i sum w zadaniu z prawem zapisu i podpisu atestacji | 1.0.1–1.0.2 (wydania) | 1.0.3 | Scorecard Pinned-Dependencies |
| SF-6 | niska | 150 | Błędna wartość opcji `-n`/`-m` była wypisywana razem ze znakami sterującymi | 1.0.0–1.0.2 | 1.0.3 | `test_sf6_*` |
| SF-7 | niska | 400 | CLI kopiowało długi łańcuch kilka razy – plik 128 MiB z jednym łańcuchem zajmował 527 MiB | 1.0.0–1.0.2 | 1.0.3 | `test_sf7_*` |

### Wyniki po poprawkach

| ID | Przed | Po |
|---|---|---|
| SF-1 | ok. 6 GB, proces zabity przez system | plik odrzucony, 16 MiB pamięci |
| SF-3 | 1489 MiB dla 32 MiB (ok. 11,6 GiB dla 256 MiB) | 595 MiB i 1,5 s dla 255 MiB (limit 1 000 000 łańcuchów) |
| SF-4 | 5,6 s dla 32 MiB | 1,4 s dla 256 MiB |
| SF-7 | 527 MiB dla 128 MiB | 143 MiB dla 128 MiB |

Narzędzia: `ruff`, `bandit`, `mypy` – bez uwag; `gitleaks` – brak wycieków w historii i w plikach; `zizmor` – jedno ostrzeżenie (`permissions: read-all` w `scorecard.yml`), poprawione w 1.0.3.

### Odtworzenie

Testy z `tests/test_bezpieczenstwo.py` odtwarzają każde znalezisko w zmniejszonej skali i uruchamiają się w CI. Pełną skalę można sprawdzić ręcznie:

```
python3 -c "open('wiele.bin','wb').write(b'AAAA\x00' * (255 * 2**20 // 5))"
python3 -c "open('dlugi.bin','wb').write(b'A' * 128 * 2**20)"
/usr/bin/time -l python3 strings_finder.py dlugi.bin > /dev/null
```

Na Linuksie zamiast `-l` użyj `-v`. Plik `wiele.bin` otwórz w wersji okienkowej.

### Ryzyka pozostające

- Commity i tagi nie są podpisane (decyzja właściciela projektu).
- GUI wczytuje plik w głównym wątku – przy pliku 256 MiB okno nie reaguje przez ok. 1,5 s.
- Szczyt pamięci CLI jest zbliżony do rozmiaru pliku (domyślny limit 1024 MiB, opcja `-m`).

## Wersja ENG

### Scope

- Code reviewed: versions 1.0.0–1.0.2 (last commit `8fb1b05`), fixes in versions 1.0.1 and 1.0.3.
- Methods: manual review of the code and workflows against OWASP Secure Coding Practices and CWE Top 25, PoCs with memory and time measurements, `ruff`, `bandit`, `mypy`, `zizmor` (GitHub Actions workflows), `gitleaks` (full git history), OpenSSF Scorecard.
- Not applicable to the program: network, cryptography, temporary files, deserialisation, running processes, administrator privileges, persistent system changes.

### Threat model

- **Assets:** the user's memory and CPU, their terminal, the authenticity of releases.
- **Trust boundaries:** the contents and name of the input file, command-line arguments, the release build chain (PyPI, GitHub Actions).
- **Attackers:** the author of a malicious file (e.g. a CTF challenge), a compromised build-tool dependency. Another process on the same account already has access to the user's files, so it is not a realistic vector.

### Findings

| ID | Severity | CWE | Issue | Affects | Fixed | Regression test |
|---|---|---|---|---|---|---|
| SF-1 | medium | 400, 770, 20 | The whole file was read without a limit or a type check – `strings_finder.py /dev/zero` took about 6 GB in under 5 s | 1.0.0 | 1.0.1 | `test_sf1_*` |
| SF-2 | low | 150 | A file name with escape sequences reached the terminal (e.g. changing the window title) | 1.0.0 | 1.0.1 | `test_sf2_*` |
| SF-3 | medium | 770 | The GUI kept an unbounded number of strings in memory – a 32 MiB file with the `AAAA\0` pattern took 1489 MiB, a 256 MiB file about 11.6 GiB (extrapolated) | 1.0.0–1.0.2 | 1.0.3 | `test_sf3_*` |
| SF-4 | low | 400 | One huge string was put into the Tk text widget in full – a 32 MiB string froze the window for 5.6 s | 1.0.0–1.0.2 | 1.0.3 | `test_sf4_*` |
| SF-5 | low | 494, 1357 | The release workflow installed `build` and `pytest` from PyPI without pinned versions or hashes in a job allowed to write releases and sign attestations | 1.0.1–1.0.2 (releases) | 1.0.3 | Scorecard Pinned-Dependencies |
| SF-6 | low | 150 | An invalid `-n`/`-m` value was printed together with control characters | 1.0.0–1.0.2 | 1.0.3 | `test_sf6_*` |
| SF-7 | low | 400 | The command line copied a long string several times – a 128 MiB file with one string took 527 MiB | 1.0.0–1.0.2 | 1.0.3 | `test_sf7_*` |

### Results after the fixes

| ID | Before | After |
|---|---|---|
| SF-1 | about 6 GB, process killed by the system | file rejected, 16 MiB of memory |
| SF-3 | 1489 MiB for 32 MiB (about 11.6 GiB for 256 MiB) | 595 MiB and 1.5 s for 255 MiB (limit of 1,000,000 strings) |
| SF-4 | 5.6 s for 32 MiB | 1.4 s for 256 MiB |
| SF-7 | 527 MiB for 128 MiB | 143 MiB for 128 MiB |

Tools: `ruff`, `bandit`, `mypy` – no issues; `gitleaks` – no leaks in the history or the files; `zizmor` – one warning (`permissions: read-all` in `scorecard.yml`), fixed in 1.0.3.

### Reproduction

The tests in `tests/test_bezpieczenstwo.py` reproduce each finding at a smaller scale and run in CI. The full scale can be checked by hand:

```
python3 -c "open('wiele.bin','wb').write(b'AAAA\x00' * (255 * 2**20 // 5))"
python3 -c "open('dlugi.bin','wb').write(b'A' * 128 * 2**20)"
/usr/bin/time -l python3 strings_finder.py dlugi.bin > /dev/null
```

On Linux use `-v` instead of `-l`. Open `wiele.bin` in the GUI version.

### Remaining risks

- Commits and tags are not signed (the project owner's decision).
- The GUI reads the file on the main thread – with a 256 MiB file the window does not respond for about 1.5 s.
- Peak memory of the command line is close to the file size (default limit 1024 MiB, option `-m`).
