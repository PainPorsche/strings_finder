# Strings Finder

[Wersja PL](#wersja-pl) | [Wersja ENG](#wersja-eng)

## Wersja PL

Narzędzie do wyszukiwania łańcuchów znaków drukowalnych w plikach, działające na wzór `strings`.
Przydatne w zadaniach CTF z kategorii forensics, gdzie flaga bywa ukryta jako tekst w pliku binarnym.

Działa na Pythonie 3.8+, testowane na Pythonie 3.14. Korzysta tylko z biblioteki standardowej (GUI używa `tkinter`).

![Strings Finder – tryb jasny, wyszukiwanie „flag{” w pliku flag.png](assets/screenshot_pl.png)

### Wersja terminalowa

```
python strings_finder.py PLIK [PLIK ...] [-n DŁUGOŚĆ] [-t {d,o,x}] [-f]
```

- `-n` – minimalna długość łańcucha (domyślnie 4)
- `-t` – wypisz przesunięcie łańcucha w pliku: `d` dziesiętnie, `o` ósemkowo, `x` szesnastkowo
- `-f` – poprzedź każdy łańcuch nazwą pliku

### Wersja okienkowa

```
python strings_finder_gui.py
```

Plik wybiera się z menu **Plik > Otwórz plik…**. Wyniki można zawęzić filtrem (np. `flag{`), skopiować do schowka lub zapisać do pliku tekstowego. Dostępny jest tryb jasny i ciemny oraz język polski i angielski.

## Wersja ENG

A tool for finding printable character strings in files, modelled on `strings`.
Useful in CTF forensics challenges, where a flag is often hidden as text inside a binary file.

Runs on Python 3.8+, tested on Python 3.14. Uses only the standard library (the GUI uses `tkinter`).

![Strings Finder – dark mode, searching for "flag{" in flag.png](assets/screenshot_en.png)

### Command-line version

```
python strings_finder.py FILE [FILE ...] [-n LENGTH] [-t {d,o,x}] [-f]
```

- `-n` – minimum string length (default 4)
- `-t` – print the offset of each string in the file: `d` decimal, `o` octal, `x` hexadecimal
- `-f` – prefix each string with the file name

### GUI version

```
python strings_finder_gui.py
```

Open a file from the **File > Open file…** menu. Results can be narrowed with a filter (e.g. `flag{`), copied to the clipboard or saved to a text file. Light and dark modes are available, as well as Polish and English.
