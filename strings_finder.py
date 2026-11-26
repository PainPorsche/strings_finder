import argparse
import sys

MINIMALNA_DLUGOSC = 4

ZNAKI_DRUKOWALNE = frozenset(range(0x20, 0x7F)) | {0x09}

FORMATY_PRZESUNIECIA = {
    "d": "{:>7d}",
    "o": "{:>7o}",
    "x": "{:>7x}",
}


def wczytaj_plik(sciezka_pliku):
    with open(sciezka_pliku, "rb") as plik:
        return plik.read()


def znajdz_lancuchy(dane, minimalna_dlugosc=MINIMALNA_DLUGOSC):
    znalezione_lancuchy = []
    biezacy_lancuch = bytearray()
    poczatek_lancucha = 0

    for pozycja, bajt in enumerate(dane):
        if bajt in ZNAKI_DRUKOWALNE:
            if not biezacy_lancuch:
                poczatek_lancucha = pozycja
            biezacy_lancuch.append(bajt)
        else:
            if len(biezacy_lancuch) >= minimalna_dlugosc:
                znalezione_lancuchy.append((poczatek_lancucha, biezacy_lancuch.decode("ascii")))
            biezacy_lancuch.clear()

    if len(biezacy_lancuch) >= minimalna_dlugosc:
        znalezione_lancuchy.append((poczatek_lancucha, biezacy_lancuch.decode("ascii")))

    return znalezione_lancuchy


def formatuj_lancuch(przesuniecie, lancuch, format_przesuniecia=None):
    if format_przesuniecia is None:
        return lancuch
    return FORMATY_PRZESUNIECIA[format_przesuniecia].format(przesuniecie) + " " + lancuch


def dodatnia_liczba(wartosc):
    try:
        liczba = int(wartosc)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{wartosc}' nie jest liczba calkowita")
    if liczba < 1:
        raise argparse.ArgumentTypeError("minimalna dlugosc musi byc wieksza od zera")
    return liczba


def utworz_parser():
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
    return parser


def main():
    argumenty = utworz_parser().parse_args()
    kod_wyjscia = 0

    for sciezka_pliku in argumenty.pliki:
        try:
            dane = wczytaj_plik(sciezka_pliku)
        except OSError as blad:
            print(f"strings_finder: {sciezka_pliku}: {blad.strerror}", file=sys.stderr)
            kod_wyjscia = 1
            continue

        for przesuniecie, lancuch in znajdz_lancuchy(dane, argumenty.dlugosc):
            linia = formatuj_lancuch(przesuniecie, lancuch, argumenty.przesuniecie)
            if argumenty.nazwa_pliku:
                linia = f"{sciezka_pliku}: {linia}"
            print(linia)

    return kod_wyjscia


if __name__ == "__main__":
    sys.exit(main())
