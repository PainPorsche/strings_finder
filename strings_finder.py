"""Strings Finder - wypisuje lancuchy znakow drukowalnych znalezione w plikach (na wzor ``strings``).

Plik podany przez uzytkownika jest traktowany jako niezaufany:

* czytane sa tylko zwykle pliki (nie urzadzenia, potoki ani katalogi),
* rozmiar pliku jest ograniczony (``--max-rozmiar``), wiec program nie zuzyje calej pamieci,
* nazwy plikow wypisywane do terminala sa oczyszczane z sekwencji sterujacych.
"""

from __future__ import annotations

import argparse
import errno
import os
import re
import stat
import sys
from typing import Iterator, List, Optional, Sequence, Tuple

WERSJA = "1.0.3"
MINIMALNA_DLUGOSC = 4
MEBIBAJT = 1024 * 1024
MAKSYMALNY_ROZMIAR_PLIKU = 1024 * MEBIBAJT

ZNAKI_DRUKOWALNE = frozenset(range(0x20, 0x7F)) | {0x09}
_KLASA_ZNAKOW = rb"[\x09\x20-\x7e]"

FORMATY_PRZESUNIECIA = {
    "d": "{:>7d}",
    "o": "{:>7o}",
    "x": "{:>7x}",
}


class NieZwyklyPlik(OSError):
    """Sciezka nie wskazuje na zwykly plik (np. katalog, urzadzenie, potok)."""

    def __init__(self, sciezka: str) -> None:
        super().__init__(errno.EINVAL, "to nie jest zwykly plik", sciezka)


class PlikZbytDuzy(OSError):
    """Plik przekracza dozwolony rozmiar."""

    def __init__(self, sciezka: str, limit: int) -> None:
        self.limit = limit
        super().__init__(errno.EFBIG, f"plik jest wiekszy niz limit {limit // MEBIBAJT} MiB", sciezka)


def wczytaj_plik(sciezka_pliku: str, limit: Optional[int] = MAKSYMALNY_ROZMIAR_PLIKU) -> bytes:
    """Wczytuje zwykly plik w trybie binarnym, nie wiecej niz ``limit`` bajtow.

    ``limit=None`` wylacza ograniczenie rozmiaru. Podnosi ``NieZwyklyPlik``, ``PlikZbytDuzy``
    lub inny ``OSError``.
    """
    if not stat.S_ISREG(os.stat(sciezka_pliku).st_mode):
        raise NieZwyklyPlik(sciezka_pliku)

    flagi = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
    deskryptor = os.open(sciezka_pliku, flagi)
    with os.fdopen(deskryptor, "rb") as plik:
        if not stat.S_ISREG(os.fstat(plik.fileno()).st_mode):
            raise NieZwyklyPlik(sciezka_pliku)
        if limit is None:
            return plik.read()
        if os.fstat(plik.fileno()).st_size > limit:
            raise PlikZbytDuzy(sciezka_pliku, limit)
        dane = plik.read(limit + 1)
        if len(dane) > limit:
            raise PlikZbytDuzy(sciezka_pliku, limit)
        return dane


def iteruj_zakresy(dane: bytes, minimalna_dlugosc: int = MINIMALNA_DLUGOSC) -> Iterator[Tuple[int, int]]:
    """Zwraca kolejne pary (poczatek, koniec) lancuchow o dlugosci >= ``minimalna_dlugosc``, bez kopiowania danych."""
    if minimalna_dlugosc < 1:
        raise ValueError("minimalna dlugosc musi byc wieksza od zera")
    wzorzec = re.compile(_KLASA_ZNAKOW + b"{%d,}" % minimalna_dlugosc)
    for trafienie in wzorzec.finditer(dane):
        yield trafienie.span()


def iteruj_lancuchy(dane: bytes, minimalna_dlugosc: int = MINIMALNA_DLUGOSC) -> Iterator[Tuple[int, str]]:
    """Zwraca kolejne pary (przesuniecie, lancuch) dla lancuchow o dlugosci >= ``minimalna_dlugosc``."""
    for poczatek, koniec in iteruj_zakresy(dane, minimalna_dlugosc):
        yield poczatek, dane[poczatek:koniec].decode("ascii")


def znajdz_lancuchy(dane: bytes, minimalna_dlugosc: int = MINIMALNA_DLUGOSC) -> List[Tuple[int, str]]:
    """Zwraca liste par (przesuniecie, lancuch) znalezionych w ``dane``."""
    return list(iteruj_lancuchy(dane, minimalna_dlugosc))


def formatuj_lancuch(przesuniecie: int, lancuch: str, format_przesuniecia: Optional[str] = None) -> str:
    """Poprzedza lancuch przesunieciem w wybranym formacie (``d``, ``o``, ``x``) lub zwraca go bez zmian."""
    if format_przesuniecia is None:
        return lancuch
    return FORMATY_PRZESUNIECIA[format_przesuniecia].format(przesuniecie) + " " + lancuch


def _sekwencja_ucieczki(znak: str) -> str:
    kod = ord(znak)
    if kod < 0x100:
        return f"\\x{kod:02x}"
    if kod < 0x10000:
        return f"\\u{kod:04x}"
    return f"\\U{kod:08x}"


def bezpieczny_tekst(tekst: str) -> str:
    """Zamienia znaki niedrukowalne (sterujace, ESC, znaki kierunku tekstu itp.) na sekwencje ``\\xNN``.

    Chroni terminal przed sekwencjami escape ukrytymi np. w nazwie pliku (CWE-150).
    """
    return "".join(znak if znak.isprintable() else _sekwencja_ucieczki(znak) for znak in tekst)


def dodatnia_liczba(wartosc: str) -> int:
    """Typ dla argparse: liczba calkowita wieksza od zera."""
    try:
        liczba = int(wartosc)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{wartosc!r} nie jest liczba calkowita") from None
    if liczba < 1:
        raise argparse.ArgumentTypeError("wartosc musi byc wieksza od zera")
    return liczba


def nieujemna_liczba(wartosc: str) -> int:
    """Typ dla argparse: liczba calkowita >= 0."""
    try:
        liczba = int(wartosc)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{wartosc!r} nie jest liczba calkowita") from None
    if liczba < 0:
        raise argparse.ArgumentTypeError("wartosc nie moze byc ujemna")
    return liczba


def utworz_parser() -> argparse.ArgumentParser:
    """Tworzy parser argumentow wiersza polecen."""
    parser = argparse.ArgumentParser(
        prog="strings_finder",
        description="Wypisuje lancuchy znakow drukowalnych znalezione w plikach (na wzor strings).",
    )
    parser.add_argument("pliki", nargs="+", metavar="PLIK", help="plik lub pliki do przeszukania")
    parser.add_argument(
        "-n", "--dlugosc",
        type=dodatnia_liczba,
        default=MINIMALNA_DLUGOSC,
        help=f"minimalna dlugosc lancucha (domyslnie {MINIMALNA_DLUGOSC})",
    )
    parser.add_argument(
        "-t", "--przesuniecie",
        choices=FORMATY_PRZESUNIECIA.keys(),
        help="wypisz przesuniecie lancucha w pliku: d - dziesietnie, o - osemkowo, x - szesnastkowo",
    )
    parser.add_argument(
        "-f", "--nazwa-pliku",
        action="store_true",
        help="poprzedz kazdy lancuch nazwa pliku (przydatne przy wielu plikach)",
    )
    parser.add_argument(
        "-m", "--max-rozmiar",
        type=nieujemna_liczba,
        default=MAKSYMALNY_ROZMIAR_PLIKU // MEBIBAJT,
        metavar="MiB",
        help=f"maksymalny rozmiar pliku w MiB (domyslnie {MAKSYMALNY_ROZMIAR_PLIKU // MEBIBAJT}, 0 - bez limitu)",
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {WERSJA}")
    return parser


def _wypisz_lancuchy(dane: bytes, argumenty: argparse.Namespace, nazwa: str) -> None:
    """Wypisuje lancuchy z ``dane`` bajtami prosto z bufora pliku, bez kopii w pamieci (CWE-400)."""
    wyjscie = sys.stdout
    bajty = getattr(wyjscie, "buffer", None)
    if bajty is None:
        for przesuniecie, lancuch in iteruj_lancuchy(dane, argumenty.dlugosc):
            linia = formatuj_lancuch(przesuniecie, lancuch, argumenty.przesuniecie)
            wyjscie.write(f"{nazwa}: {linia}\n" if argumenty.nazwa_pliku else linia + "\n")
        return

    wyjscie.flush()
    kodowanie = getattr(wyjscie, "encoding", None) or "utf-8"
    prefiks = f"{nazwa}: ".encode(kodowanie, "backslashreplace") if argumenty.nazwa_pliku else b""
    format_przesuniecia = FORMATY_PRZESUNIECIA.get(argumenty.przesuniecie or "")
    widok = memoryview(dane)
    for poczatek, koniec in iteruj_zakresy(dane, argumenty.dlugosc):
        naglowek = prefiks
        if format_przesuniecia:
            naglowek += format_przesuniecia.format(poczatek).encode("ascii") + b" "
        if koniec - poczatek > MEBIBAJT:
            bajty.write(naglowek)
            bajty.write(widok[poczatek:koniec])
            bajty.write(b"\n")
        else:
            bajty.write(b"".join((naglowek, widok[poczatek:koniec], b"\n")))
    bajty.flush()


def _przeszukaj(argumenty: argparse.Namespace) -> int:
    limit = argumenty.max_rozmiar * MEBIBAJT or None
    kod_wyjscia = 0

    for sciezka_pliku in argumenty.pliki:
        nazwa = bezpieczny_tekst(sciezka_pliku)
        try:
            dane = wczytaj_plik(sciezka_pliku, limit)
        except OSError as blad:
            opis = blad.strerror or str(blad)
            if isinstance(blad, PlikZbytDuzy):
                opis += " (zmien limit opcja -m)"
            print(f"strings_finder: {nazwa}: {opis}", file=sys.stderr)
            kod_wyjscia = 1
            continue

        _wypisz_lancuchy(dane, argumenty, nazwa)

    sys.stdout.flush()
    return kod_wyjscia


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Punkt wejscia wersji terminalowej. Zwraca kod wyjscia."""
    argumenty = utworz_parser().parse_args(argv)
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(errors="backslashreplace")

    try:
        return _przeszukaj(argumenty)
    except BrokenPipeError:
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        return 141
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
