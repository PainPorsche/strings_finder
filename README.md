# Strings Finder

[Wersja PL](#wersja-pl) | [Wersja ENG](#wersja-eng)

## Wersja PL

Narzędzie do wyszukiwania łańcuchów znaków drukowalnych w plikach, działające na wzór `strings`.
Przydatne w zadaniach CTF z kategorii forensics, gdzie flaga bywa ukryta jako tekst w pliku binarnym.

Działa na Pythonie 3.9+ (testowane w CI na 3.9 i 3.14, na Linuksie, macOS i Windows). Korzysta tylko z biblioteki standardowej (GUI używa `tkinter` z Tk 8.6 lub nowszym).

### Instalacja

```
git clone https://github.com/PainPorsche/strings_finder.git
cd strings_finder
python3 strings_finder_gui.py        # wersja okienkowa
python3 strings_finder.py PLIK       # wersja terminalowa
```

Oba pliki są niezależne – możesz skopiować i uruchomić sam `strings_finder.py` albo sam `strings_finder_gui.py` (bez katalogu `assets/` okno po prostu nie ma ikony).

Opcjonalnie: `pip install .` instaluje polecenia `strings-finder` i `strings-finder-gui`.

**Gdy GUI się nie uruchamia:**

- `brak modulu tkinter`: macOS z Homebrew `brew install python-tk`, Debian/Ubuntu `sudo apt install python3-tk`, Fedora `sudo dnf install python3-tkinter`.
- `wymagane Tk 8.6`: na macOS nie używaj systemowego `/usr/bin/python3` (ma przestarzałe Tk 8.5). Zainstaluj Pythona z [python.org](https://www.python.org/downloads/) albo przez Homebrew.
- Na Windows przy instalacji z python.org zostaw zaznaczoną opcję „tcl/tk and IDLE”.

![Strings Finder – tryb jasny, wyszukiwanie „flag{” w pliku flag.png](assets/screenshot_pl.png)

### Wersja terminalowa

```
python strings_finder.py PLIK [PLIK ...] [-n DŁUGOŚĆ] [-t {d,o,x}] [-f] [-m MiB]
```

- `-n` – minimalna długość łańcucha (domyślnie 4)
- `-t` – wypisz przesunięcie łańcucha w pliku: `d` dziesiętnie, `o` ósemkowo, `x` szesnastkowo
- `-f` – poprzedź każdy łańcuch nazwą pliku
- `-m` – maksymalny rozmiar pliku w MiB (domyślnie 1024, `0` – bez limitu)
- `-V` – wypisz wersję

### Wersja okienkowa

```
python strings_finder_gui.py
```

Plik wybiera się z menu **Plik > Otwórz plik…**. Wyniki można zawęzić filtrem (np. `flag{`), skopiować do schowka lub zapisać do pliku tekstowego. Dostępny jest tryb jasny i ciemny oraz język polski i angielski. GUI otwiera pliki do 256 MiB i pokazuje do 50 000 wierszy (kopiowanie i zapis obejmują wszystkie wyniki).

### Bezpieczeństwo i standardy

Od wersji 1.0.1 projekt został dostosowany do poniższych praktyk. Wersja 1.0.0 ich nie spełniała.

**Zabezpieczenia programu.** Plik wskazany przez użytkownika jest traktowany jako niezaufany:

| Zagrożenie | Zabezpieczenie |
|---|---|
| Nieograniczone zużycie pamięci – CWE-400, CWE-770 (w 1.0.0 `strings_finder.py /dev/zero` zajmował ~6 GB w kilka sekund) | czytane są tylko zwykłe pliki (urządzenia, potoki i katalogi są odrzucane); limit rozmiaru pliku: terminal 1024 MiB (opcja `-m`), GUI 256 MiB; terminal wypisuje łańcuchy prosto z bufora pliku, bez dodatkowych kopii w pamięci |
| Sekwencje sterujące w wyjściu terminala – CWE-150 (nazwa pliku mogła np. zmienić tytuł okna terminala) | nazwy plików w `-f`, komunikaty błędów i błędne wartości opcji są oczyszczane – znaki niedrukowalne wypisywane są jako `\xNN` |
| Zawieszenie lub wyczerpanie pamięci w GUI przy ogromnej liczbie wyników (CWE-770) | GUI wczytuje do 1 000 000 łańcuchów (pełne wyniki daje wersja terminalowa), pokazuje do 50 000 wierszy i do 10 000 znaków w wierszu (kopiowanie i zapis obejmują całe łańcuchy) |
| Awaria przy starcie na innym komputerze | brak lub uszkodzenie ikony, brak `tkinter`, Tk starsze niż 8.6 i brak ekranu kończą się komunikatem zamiast awarią |

Program nie łączy się z siecią, nie używa `eval`/`exec` i nie uruchamia innych procesów. Z zawartości pliku wypisuje wyłącznie drukowalne znaki ASCII.

**Spełniane standardy i praktyki:**

- **PEP 8** (styl kodu): sprawdzany w CI narzędziem `ruff`.
- **PEP 257** (docstringi): moduł terminalowy i rdzeń wyszukiwania w GUI.
- **PEP 484** (type hints): moduł terminalowy, sprawdzany w CI narzędziem `mypy`.
- **OWASP Secure Coding Practices**: walidacja wejścia (typ pliku, rozmiar, argumenty) i ograniczenie zasobów.
- **CWE Top 25**: przegląd pod CWE-400/770 i CWE-150 (patrz tabela wyżej). W CI działają `bandit` i CodeQL (kod Pythona i workflowy GitHub Actions).
- **OpenSSF Scorecard**: automatyczna ocena repozytorium (GitHub Action), akcje przypięte do konkretnych commitów, narzędzia CI przypięte wersjami i sumami SHA-256 (`.github/requirements/`), minimalne uprawnienia workflowów, ochrona gałęzi `main`, Dependabot. Odznaki OpenSSF Best Practices nie zgłaszano.
- **Testy**: `pytest` w CI na Linuksie, macOS i Windows (Python 3.9 i 3.14), w tym testy regresji bezpieczeństwa w [`tests/test_bezpieczenstwo.py`](tests/test_bezpieczenstwo.py).
- **NIST SSDF (SP 800-218) / SLSA**: pliki wydania (paczki, `SHA256SUMS`) budowane są automatycznie przez GitHub Actions z otagowanego kodu i przypiętych zależności, z atestacją pochodzenia (GitHub artifact attestations); od 1.0.3 podpis atestacji jest też dołączany jako plik `.sigstore.json`.

**Przegląd bezpieczeństwa:** model zagrożeń, znaleziska z pomiarami i sposób ich odtworzenia opisuje [docs/bezpieczenstwo/przeglad-2026-11.md](docs/bezpieczenstwo/przeglad-2026-11.md).

Nie zrobiono jeszcze: podpisanych commitów i tagów oraz formuły Homebrew.

**Weryfikacja wydania** (dopiero od v1.0.1; wydanie 1.0.0 nie ma sum ani atestacji):

```
shasum -a 256 -c SHA256SUMS
gh attestation verify strings_finder-1.0.3.zip --repo PainPorsche/strings_finder
```

**Zgłaszanie podatności:** nie w publicznych issues, tylko przez zakładkę **Security → Report a vulnerability** w tym repozytorium – szczegóły w [SECURITY.md](SECURITY.md).

Pełną listę zmian zawiera [CHANGELOG.md](CHANGELOG.md).

## Wersja ENG

A tool for finding printable character strings in files, modelled on `strings`.
Useful in CTF forensics challenges, where a flag is often hidden as text inside a binary file.

Runs on Python 3.9+ (tested in CI on 3.9 and 3.14, on Linux, macOS and Windows). Uses only the standard library (the GUI uses `tkinter` with Tk 8.6 or newer).

### Installation

```
git clone https://github.com/PainPorsche/strings_finder.git
cd strings_finder
python3 strings_finder_gui.py        # GUI version
python3 strings_finder.py FILE       # command-line version
```

Both files are independent – you can copy and run `strings_finder.py` or `strings_finder_gui.py` on its own (without the `assets/` folder the window simply has no icon).

Optionally, `pip install .` installs the `strings-finder` and `strings-finder-gui` commands.

**If the GUI does not start:**

- `tkinter module is missing`: on macOS with Homebrew run `brew install python-tk`, on Debian/Ubuntu `sudo apt install python3-tk`, on Fedora `sudo dnf install python3-tkinter`.
- `Tk 8.6 required`: on macOS do not use the system `/usr/bin/python3` (it ships the outdated Tk 8.5). Install Python from [python.org](https://www.python.org/downloads/) or via Homebrew.
- On Windows, keep the "tcl/tk and IDLE" option checked when installing from python.org.

![Strings Finder – dark mode, searching for "flag{" in flag.png](assets/screenshot_en.png)

### Command-line version

```
python strings_finder.py FILE [FILE ...] [-n LENGTH] [-t {d,o,x}] [-f] [-m MiB]
```

- `-n` – minimum string length (default 4)
- `-t` – print the offset of each string in the file: `d` decimal, `o` octal, `x` hexadecimal
- `-f` – prefix each string with the file name
- `-m` – maximum file size in MiB (default 1024, `0` – no limit)
- `-V` – print the version

### GUI version

```
python strings_finder_gui.py
```

Open a file from the **File > Open file…** menu. Results can be narrowed with a filter (e.g. `flag{`), copied to the clipboard or saved to a text file. Light and dark modes are available, as well as Polish and English. The GUI opens files up to 256 MiB and shows up to 50,000 lines (copying and saving include all results).

### Security and standards

Starting with version 1.0.1 the project follows the practices below. Version 1.0.0 did not.

**Program protections.** A file chosen by the user is treated as untrusted:

| Threat | Protection |
|---|---|
| Unbounded memory use – CWE-400, CWE-770 (in 1.0.0 `strings_finder.py /dev/zero` took ~6 GB within seconds) | only regular files are read (devices, pipes and directories are rejected); file size limit: command line 1024 MiB (option `-m`), GUI 256 MiB; the command line prints strings straight from the file buffer, without extra copies in memory |
| Control sequences in terminal output – CWE-150 (a file name could e.g. change the terminal window title) | file names in `-f` output, error messages and invalid option values are sanitised – non-printable characters are shown as `\xNN` |
| GUI freezing or running out of memory on a huge number of results (CWE-770) | the GUI loads up to 1,000,000 strings (the command-line version gives full results), shows up to 50,000 lines and up to 10,000 characters per line (copying and saving include whole strings) |
| Crash at start-up on another computer | a missing or broken icon, missing `tkinter`, Tk older than 8.6 and no display now produce a message instead of a crash |

The program does not connect to the network, does not use `eval`/`exec` and does not start other processes. From file contents it prints printable ASCII characters only.

**Standards and practices followed:**

- **PEP 8** (code style): checked in CI with `ruff`.
- **PEP 257** (docstrings): command-line module and the GUI search core.
- **PEP 484** (type hints): command-line module, checked in CI with `mypy`.
- **OWASP Secure Coding Practices**: input validation (file type, size, arguments) and resource limits.
- **CWE Top 25**: reviewed for CWE-400/770 and CWE-150 (see the table above). `bandit` and CodeQL (Python code and GitHub Actions workflows) run in CI.
- **OpenSSF Scorecard**: automated repository assessment (GitHub Action), actions pinned to commit SHAs, CI tools pinned by version and SHA-256 hash (`.github/requirements/`), least-privilege workflow permissions, `main` branch protection, Dependabot. The OpenSSF Best Practices badge has not been applied for.
- **Tests**: `pytest` in CI on Linux, macOS and Windows (Python 3.9 and 3.14), including security regression tests in [`tests/test_bezpieczenstwo.py`](tests/test_bezpieczenstwo.py).
- **NIST SSDF (SP 800-218) / SLSA**: release files (packages, `SHA256SUMS`) are built automatically by GitHub Actions from the tagged code and pinned dependencies, with a provenance attestation (GitHub artifact attestations); from 1.0.3 the attestation signature is also attached as a `.sigstore.json` file.

**Security review:** the threat model, findings with measurements and how to reproduce them are described in [docs/bezpieczenstwo/przeglad-2026-11.md](docs/bezpieczenstwo/przeglad-2026-11.md).

Not done yet: signed commits and tags, and a Homebrew formula.

**Verifying a release** (only from v1.0.1 on; release 1.0.0 has no checksums or attestation):

```
shasum -a 256 -c SHA256SUMS
gh attestation verify strings_finder-1.0.3.zip --repo PainPorsche/strings_finder
```

**Reporting a vulnerability:** not in public issues – use **Security → Report a vulnerability** in this repository; details in [SECURITY.md](SECURITY.md).

The full list of changes is in [CHANGELOG.md](CHANGELOG.md).
