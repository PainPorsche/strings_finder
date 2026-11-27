"""Strings Finder - wersja okienkowa (tkinter)."""

import errno
import itertools
import math
import os
import re
import shlex
import stat
import sys

try:
    import tkinter as tk
    from tkinter import filedialog, font, messagebox, ttk
except ImportError:
    sys.stderr.write(
        "strings_finder_gui: brak modulu tkinter / tkinter module is missing.\n"
        "  macOS (Homebrew):  brew install python-tk\n"
        "  Debian/Ubuntu:     sudo apt install python3-tk\n"
        "  Fedora:            sudo dnf install python3-tkinter\n"
        "  Windows/macOS:     zainstaluj Pythona z https://www.python.org (tkinter jest w zestawie)\n"
        "Wersja terminalowa dziala bez tkinter: python strings_finder.py PLIK\n"
    )
    sys.exit(1)


WERSJA_RDZENIA = "1.0.3"
MINIMALNA_DLUGOSC = 4
MEBIBAJT = 1024 * 1024
_WZORZEC_ZNAKOW = rb"[\x09\x20-\x7e]"


class NieZwyklyPlik(OSError):
    """Sciezka nie wskazuje na zwykly plik (np. katalog, urzadzenie, potok)."""

    def __init__(self, sciezka):
        super().__init__(errno.EINVAL, "to nie jest zwykly plik", sciezka)


class PlikZbytDuzy(OSError):
    """Plik przekracza dozwolony rozmiar."""

    def __init__(self, sciezka, limit):
        self.limit = limit
        super().__init__(errno.EFBIG, f"plik jest wiekszy niz limit {limit // MEBIBAJT} MiB", sciezka)


def wczytaj_plik(sciezka_pliku, limit):
    """Wczytuje zwykly plik binarnie, nie wiecej niz ``limit`` bajtow (plik od uzytkownika jest niezaufany)."""
    if not stat.S_ISREG(os.stat(sciezka_pliku).st_mode):
        raise NieZwyklyPlik(sciezka_pliku)
    flagi = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(sciezka_pliku, flagi), "rb") as plik:
        informacje = os.fstat(plik.fileno())
        if not stat.S_ISREG(informacje.st_mode):
            raise NieZwyklyPlik(sciezka_pliku)
        if informacje.st_size > limit:
            raise PlikZbytDuzy(sciezka_pliku, limit)
        dane = plik.read(limit + 1)
        if len(dane) > limit:
            raise PlikZbytDuzy(sciezka_pliku, limit)
        return dane


def znajdz_lancuchy(dane, minimalna_dlugosc=MINIMALNA_DLUGOSC, limit=None):
    """Zwraca liste par (przesuniecie, lancuch) dla lancuchow o dlugosci >= ``minimalna_dlugosc``.

    ``limit`` ogranicza liczbe zwracanych lancuchow (``None`` - bez limitu).
    """
    if minimalna_dlugosc < 1:
        raise ValueError("minimalna dlugosc musi byc wieksza od zera")
    wzorzec = re.compile(_WZORZEC_ZNAKOW + b"{%d,}" % minimalna_dlugosc)
    trafienia = itertools.islice(wzorzec.finditer(dane), limit)
    return [(trafienie.start(), trafienie.group().decode("ascii")) for trafienie in trafienia]


NAZWA_PROGRAMU = "Strings Finder"
WERSJA = f"v{WERSJA_RDZENIA}"
AUTOR = "PainPorsche"
NA_MACU = sys.platform == "darwin"
SCIEZKA_IKONY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "ikona.png")

SZEROKOSC_PANELU = 300
WYSOKOSC_NAGLOWKA_PANELU = 202
MARGINES_CIENIA = 10
MAKSYMALNA_DLUGOSC = 256
MAKSYMALNY_ROZMIAR_PLIKU = 256 * MEBIBAJT
MAKSYMALNIE_WYSWIETLANYCH = 50_000
MAKSYMALNA_LICZBA_LANCUCHOW = 1_000_000
MAKSYMALNA_DLUGOSC_WIERSZA = 10_000
MINIMALNA_WERSJA_TK = 8.6
SZYBKIE_FILTRY = ("flag{", "ctf{", "picoCTF{", "http", "pass")

TEKSTY = {
    "pl": {
        "brak_pliku": "Brak pliku",
        "wybierz_aby_zaczac": "Wybierz plik, aby zacząć",
        "rozmiar": "Rozmiar",
        "typ_pliku": "Typ pliku",
        "znalezione_lancuchy": "Znalezione łańcuchy",
        "wyswietlane": "Wyświetlane",
        "otworz_plik": "Otwórz plik",
        "otworz_plik_opis": "Wybierz plik do przeszukania",
        "zapisz_wyniki": "Zapisz wyniki",
        "zapisz_wyniki_opis": "Zapisz łańcuchy do pliku",
        "kopiuj_wyniki": "Kopiuj wyniki",
        "kopiuj_wyniki_opis": "Skopiuj łańcuchy do schowka",
        "o_programie": "O programie",
        "tytul": "Wyszukiwanie",
        "tytul_akcent": "Łańcuchów",
        "podtytul": "Wybierz plik, a program wypisze zawarte w nim łańcuchy znaków drukowalnych – tak jak strings.",
        "parametry": "Parametry wyszukiwania",
        "parametry_opis": "Minimalna długość łańcucha, filtr wyników i format wyświetlania",
        "minimalna_dlugosc": "Minimalna długość",
        "filtr": "Filtr",
        "przesuniecie": "Przesunięcie",
        "pokaz_hex": "Pokaż (hex)",
        "podpowiedz_filtra": "np. flag{",
        "szybkie_filtry": "Szybkie filtry",
        "argument_pliku": "PLIK",
        "wyniki": "WYNIKI",
        "wyczysc_filtr": "Wyczyść filtr",
        "licznik_wynikow": "{wyswietlane} z {wszystkie}",
        "nie_wybrano_pliku": "Nie wybrano pliku",
        "nie_wybrano_pliku_opis": "Użyj menu Plik > Otwórz plik… lub przycisku w panelu bocznym",
        "brak_wynikow": "Brak wyników",
        "brak_wynikow_opis": "Żaden łańcuch nie spełnia podanych kryteriów",
        "skopiowano": "Skopiowano do schowka",
        "zapisano": "Zapisano: {nazwa}",
        "okno_otwierania": "Wybierz plik do przeszukania",
        "okno_zapisu": "Zapisz wyniki",
        "plik_tekstowy": "Plik tekstowy",
        "przyrostek_pliku": "_lancuchy.txt",
        "blad_odczytu": "Błąd odczytu",
        "blad_odczytu_opis": "Nie udało się otworzyć pliku:",
        "blad_zapisu": "Błąd zapisu",
        "blad_zapisu_opis": "Nie udało się zapisać pliku:",
        "nie_zwykly_plik": "To nie jest zwykły plik (np. katalog, urządzenie lub potok).",
        "plik_zbyt_duzy": "Plik jest większy niż {limit} MiB. Większe pliki przeszukasz wersją terminalową "
                          "(opcja -m).",
        "limit_lancuchow": "Plik zawiera ponad {limit} łańcuchów – wczytano tylko pierwsze {limit}. "
                           "Pełne wyniki da wersja terminalowa: python strings_finder.py PLIK",
        "obcieto_wyniki": "… pokazano pierwsze {pokazane} z {wszystkie} wierszy. Zawęź filtr albo zapisz wyniki, "
                          "aby zobaczyć wszystkie.",
        "nic_do_skopiowania": "Nie ma wyników do skopiowania. Najpierw otwórz plik.",
        "nic_do_zapisania": "Nie ma wyników do zapisania. Najpierw otwórz plik.",
        "o_programie_opis": "Wyszukuje łańcuchy znaków drukowalnych w plikach, na wzór narzędzia strings.",
        "menu_plik": "Plik",
        "menu_otworz": "Otwórz plik…",
        "menu_zapisz": "Zapisz wyniki…",
        "menu_kopiuj": "Kopiuj wyniki",
        "menu_zakoncz": "Zakończ",
        "menu_widok": "Widok",
        "menu_tryb_ciemny": "Tryb ciemny",
        "menu_jezyk": "Język",
        "menu_pomoc": "Pomoc",
    },
    "en": {
        "brak_pliku": "No file",
        "wybierz_aby_zaczac": "Choose a file to begin",
        "rozmiar": "Size",
        "typ_pliku": "File type",
        "znalezione_lancuchy": "Strings found",
        "wyswietlane": "Displayed",
        "otworz_plik": "Open file",
        "otworz_plik_opis": "Choose a file to scan",
        "zapisz_wyniki": "Save results",
        "zapisz_wyniki_opis": "Save displayed strings to a file",
        "kopiuj_wyniki": "Copy results",
        "kopiuj_wyniki_opis": "Copy displayed strings to the clipboard",
        "o_programie": "About",
        "tytul": "Search",
        "tytul_akcent": "Strings",
        "podtytul": "Choose a file and the program will list the printable character strings it contains – "
                    "just like strings.",
        "parametry": "Search parameters",
        "parametry_opis": "Minimum string length, result filter and display format",
        "minimalna_dlugosc": "Minimum length",
        "filtr": "Filter",
        "przesuniecie": "Offset",
        "pokaz_hex": "Show (hex)",
        "podpowiedz_filtra": "e.g. flag{",
        "szybkie_filtry": "Quick filters",
        "argument_pliku": "FILE",
        "wyniki": "RESULTS",
        "wyczysc_filtr": "Clear filter",
        "licznik_wynikow": "{wyswietlane} of {wszystkie}",
        "nie_wybrano_pliku": "No file selected",
        "nie_wybrano_pliku_opis": "Use File > Open file… or the button in the sidebar",
        "brak_wynikow": "No results",
        "brak_wynikow_opis": "No string matches the given criteria",
        "skopiowano": "Copied to clipboard",
        "zapisano": "Saved: {nazwa}",
        "okno_otwierania": "Choose a file to scan",
        "okno_zapisu": "Save results",
        "plik_tekstowy": "Text file",
        "przyrostek_pliku": "_strings.txt",
        "blad_odczytu": "Read error",
        "blad_odczytu_opis": "Could not open the file:",
        "blad_zapisu": "Write error",
        "blad_zapisu_opis": "Could not save the file:",
        "nie_zwykly_plik": "This is not a regular file (e.g. a directory, device or pipe).",
        "plik_zbyt_duzy": "The file is larger than {limit} MiB. Use the command-line version (option -m) "
                          "for larger files.",
        "limit_lancuchow": "The file contains more than {limit} strings – only the first {limit} were loaded. "
                           "Use the command-line version for full results: python strings_finder.py FILE",
        "obcieto_wyniki": "… showing the first {pokazane} of {wszystkie} lines. Narrow the filter or save the "
                          "results to see them all.",
        "nic_do_skopiowania": "There are no results to copy. Open a file first.",
        "nic_do_zapisania": "There are no results to save. Open a file first.",
        "o_programie_opis": "Finds printable character strings in files, just like the strings tool.",
        "menu_plik": "File",
        "menu_otworz": "Open file…",
        "menu_zapisz": "Save results…",
        "menu_kopiuj": "Copy results",
        "menu_zakoncz": "Quit",
        "menu_widok": "View",
        "menu_tryb_ciemny": "Dark mode",
        "menu_jezyk": "Language",
        "menu_pomoc": "Help",
    },
}

PALETY = {
    "jasny": {
        "akcent": "#ed458c",
        "akcent_mocny": "#f55c9e",
        "akcent_miekki": "#fac7db",
        "akcent_tlo": "#fce3ed",
        "panel_gora": "#fce8f0",
        "panel_dol": "#faccde",
        "tlo": "#faf7fa",
        "karta": "#ffffff",
        "tekst": "#1a1a1f",
        "tekst_drugi": "#737380",
        "linia": "#e8e8ed",
        "krycie_fali_1": 0.35,
        "krycie_fali_2": 0.25,
        "krycie_obrysu": 0.60,
        "krycie_cienia": 0.05,
        "krycie_dolu_panelu": (0.55, 0.40),
        "krycie_najechania": 0.50,
    },
    "ciemny": {
        "akcent": "#f766ab",
        "akcent_mocny": "#ff73b8",
        "akcent_miekki": "#b8477a",
        "akcent_tlo": "#572e3d",
        "panel_gora": "#2e2b30",
        "panel_dol": "#363338",
        "tlo": "#262629",
        "karta": "#363338",
        "tekst": "#f2edf5",
        "tekst_drugi": "#9994a3",
        "linia": "#524f57",
        "krycie_fali_1": 0.07,
        "krycie_fali_2": 0.04,
        "krycie_obrysu": 0.09,
        "krycie_cienia": 0.30,
        "krycie_dolu_panelu": (1.0, 1.0),
        "krycie_najechania": 0.08,
    },
}

KSZTALT_LOGO = (
    ((0.13, 0.05), (0.30, 0.05), (0.20, 0.95), (0.03, 0.95)),
    ((0.35, 0.05), (0.95, 0.05), (0.82, 0.29), (0.90, 0.53), (0.30, 0.53)),
)


def na_rgb(kolor):
    return tuple(int(kolor[i:i + 2], 16) for i in (1, 3, 5))


def zmieszaj(kolor_1, kolor_2, udzial):
    udzial = min(max(udzial, 0), 1)
    return "#%02x%02x%02x" % tuple(round(a + (b - a) * udzial) for a, b in zip(na_rgb(kolor_1), na_rgb(kolor_2)))


def punkty_prostokata(x0, y0, x1, y1, promien, kroki=10):
    promien = max(0, min(promien, (x1 - x0) / 2, (y1 - y0) / 2))
    punkty = []
    for srodek_x, srodek_y, kat_poczatkowy in ((x1 - promien, y0 + promien, -90), (x1 - promien, y1 - promien, 0),
                                               (x0 + promien, y1 - promien, 90), (x0 + promien, y0 + promien, 180)):
        for krok in range(kroki + 1):
            kat = math.radians(kat_poczatkowy + 90 * krok / kroki)
            punkty += [srodek_x + promien * math.cos(kat), srodek_y + promien * math.sin(kat)]
    return punkty


def rysuj_prostokat(plotno, x0, y0, x1, y1, promien, kolor, obrys="", grubosc=1, tagi=()):
    return plotno.create_polygon(punkty_prostokata(x0, y0, x1, y1, promien), fill=kolor,
                                 outline=obrys, width=grubosc, tags=tagi)


def rysuj_gradient_poziomy(plotno, x0, y0, x1, y1, promien, kolor_od, kolor_do, tagi=()):
    szerokosc = int(x1 - x0)
    for i in range(szerokosc):
        x = x0 + i + 0.5
        odleglosc = max(x0 + promien - x, x - (x1 - promien), 0)
        wciecie = promien - math.sqrt(max(promien ** 2 - odleglosc ** 2, 0)) if odleglosc else 0
        plotno.create_line(x, y0 + wciecie, x, y1 - wciecie,
                           fill=zmieszaj(kolor_od, kolor_do, i / max(szerokosc - 1, 1)), tags=tagi)


def rysuj_cien(plotno, x0, y0, x1, y1, promien, kolor_tla, kolor_cienia, krycie, rozmycie, przesuniecie, tagi=()):
    warstwy = 5
    for numer in range(1, warstwy + 1):
        rozszerzenie = rozmycie * 0.7 * (warstwy - numer) / warstwy
        kolor = zmieszaj(kolor_tla, kolor_cienia, krycie * numer / warstwy)
        rysuj_prostokat(plotno, x0 - rozszerzenie, y0 - rozszerzenie + przesuniecie, x1 + rozszerzenie,
                        y1 + rozszerzenie + przesuniecie, promien + rozszerzenie, kolor, tagi=tagi)


def punkty_beziera(p0, p1, p2, p3, kroki):
    punkty = []
    for krok in range(kroki + 1):
        t = krok / kroki
        u = 1 - t
        punkty.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                       u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return punkty


def profil_krzywej(p0, p1, p2, p3, szerokosc):
    punkty = punkty_beziera(p0, p1, p2, p3, 600)
    profil = []
    indeks = 0
    for x in range(szerokosc):
        srodek = x + 0.5
        while indeks < len(punkty) - 2 and punkty[indeks + 1][0] < srodek:
            indeks += 1
        (xa, ya), (xb, yb) = punkty[indeks], punkty[indeks + 1]
        t = (srodek - xa) / (xb - xa) if xb != xa else 0
        profil.append(ya + (yb - ya) * t)
    return profil


def przytnij_wielokat(wielokat, a, b, c):
    wynik = []
    for indeks, biezacy in enumerate(wielokat):
        poprzedni = wielokat[indeks - 1]
        odleglosc_poprzedniego = a * poprzedni[0] + b * poprzedni[1] - c
        odleglosc_biezacego = a * biezacy[0] + b * biezacy[1] - c
        if (odleglosc_poprzedniego <= 0) != (odleglosc_biezacego <= 0):
            t = odleglosc_poprzedniego / (odleglosc_poprzedniego - odleglosc_biezacego)
            wynik.append((poprzedni[0] + (biezacy[0] - poprzedni[0]) * t,
                          poprzedni[1] + (biezacy[1] - poprzedni[1]) * t))
        if odleglosc_biezacego <= 0:
            wynik.append(biezacy)
    return wynik


def rysuj_logo(plotno, x, y, szerokosc, wysokosc, kolor_od, kolor_do):
    ksztalty = [[(x + px * szerokosc, y + py * wysokosc) for px, py in ksztalt] for ksztalt in KSZTALT_LOGO]
    for ksztalt in ksztalty:
        plotno.create_polygon([wartosc for punkt in ksztalt for wartosc in punkt],
                              fill=zmieszaj(kolor_od, kolor_do, 0.5), outline="")

    pasy = 40
    zakres = szerokosc + wysokosc
    for numer in range(pasy):
        poczatek = x + y + zakres * numer / pasy
        koniec = x + y + zakres * (numer + 1) / pasy
        kolor = zmieszaj(kolor_od, kolor_do, (numer + 0.5) / pasy)
        for ksztalt in ksztalty:
            pas = przytnij_wielokat(przytnij_wielokat(ksztalt, -1, -1, -poczatek), 1, 1, koniec)
            if len(pas) >= 3:
                plotno.create_polygon([wartosc for punkt in pas for wartosc in punkt], fill=kolor,
                                      outline=kolor, width=1)


def rysuj_ikone(plotno, nazwa, cx, cy, rozmiar, kolor, kolor_tla, tagi=()):
    s = rozmiar / 2
    grubosc = max(1.4, rozmiar / 10)
    linia = {"fill": kolor, "width": grubosc, "capstyle": "round", "joinstyle": "round", "tags": tagi}
    obrys = {"outline": kolor, "width": grubosc, "tags": tagi}

    if nazwa == "folder":
        plotno.create_polygon(cx - s, cy - s * 0.65, cx - s * 0.2, cy - s * 0.65, cx, cy - s * 0.4,
                              cx + s, cy - s * 0.4, cx + s, cy + s * 0.7, cx - s, cy + s * 0.7,
                              fill=kolor, outline=kolor, width=grubosc, joinstyle="round", tags=tagi)
        plotno.create_line(cx - s * 0.95, cy - s * 0.15, cx + s * 0.95, cy - s * 0.15, fill=kolor_tla,
                           width=max(1, grubosc * 0.7), tags=tagi)
    elif nazwa == "zapis":
        plotno.create_line(cx, cy - s, cx, cy + s * 0.3, **linia)
        plotno.create_line(cx - s * 0.45, cy - s * 0.15, cx, cy + s * 0.3, cx + s * 0.45, cy - s * 0.15, **linia)
        plotno.create_line(cx - s * 0.95, cy + s * 0.1, cx - s * 0.95, cy + s * 0.9, cx + s * 0.95, cy + s * 0.9,
                           cx + s * 0.95, cy + s * 0.1, **linia)
    elif nazwa == "kopiuj":
        rysuj_prostokat(plotno, cx - s * 0.9, cy - s * 0.9, cx + s * 0.35, cy + s * 0.5, s * 0.25, kolor_tla, kolor,
                        grubosc, tagi)
        rysuj_prostokat(plotno, cx - s * 0.35, cy - s * 0.4, cx + s * 0.9, cy + s * 0.95, s * 0.25, kolor_tla, kolor,
                        grubosc, tagi)
    elif nazwa == "info":
        plotno.create_oval(cx - s * 0.9, cy - s * 0.9, cx + s * 0.9, cy + s * 0.9, **obrys)
        plotno.create_line(cx, cy - s * 0.1, cx, cy + s * 0.45, **linia)
        plotno.create_oval(cx - grubosc * 0.6, cy - s * 0.45 - grubosc * 0.6, cx + grubosc * 0.6,
                           cy - s * 0.45 + grubosc * 0.6, fill=kolor, outline="", tags=tagi)
    elif nazwa == "lupa":
        plotno.create_oval(cx - s * 0.85, cy - s * 0.85, cx + s * 0.35, cy + s * 0.35, **obrys)
        plotno.create_line(cx + s * 0.25, cy + s * 0.25, cx + s * 0.85, cy + s * 0.85,
                           **dict(linia, width=grubosc * 1.3))
    elif nazwa == "dokument":
        plotno.create_polygon(cx - s * 0.7, cy - s, cx + s * 0.25, cy - s, cx + s * 0.7, cy - s * 0.55,
                              cx + s * 0.7, cy + s, cx - s * 0.7, cy + s, fill="", joinstyle="round", **obrys)
        plotno.create_line(cx + s * 0.2, cy - s, cx + s * 0.2, cy - s * 0.5, cx + s * 0.7, cy - s * 0.5, **linia)
        for wysokosc in (-0.05, 0.3, 0.65):
            plotno.create_line(cx - s * 0.4, cy + s * wysokosc, cx + s * 0.4, cy + s * wysokosc, **linia)
    elif nazwa == "dysk":
        rysuj_prostokat(plotno, cx - s, cy - s * 0.6, cx + s, cy + s * 0.6, s * 0.3, kolor_tla, kolor, grubosc, tagi)
        plotno.create_line(cx - s * 0.55, cy + s * 0.15, cx + s * 0.1, cy + s * 0.15, **linia)
    elif nazwa == "lista":
        for wysokosc, dlugosc in ((-0.65, 1.0), (-0.2, 0.7), (0.25, 1.0), (0.7, 0.5)):
            plotno.create_line(cx - s * 0.9, cy + s * wysokosc, cx - s * 0.9 + s * 1.8 * dlugosc, cy + s * wysokosc,
                               **linia)
    elif nazwa == "lejek":
        plotno.create_polygon(cx - s * 0.95, cy - s * 0.8, cx + s * 0.95, cy - s * 0.8, cx + s * 0.2, cy + s * 0.1,
                              cx + s * 0.2, cy + s * 0.85, cx - s * 0.2, cy + s * 0.6, cx - s * 0.2, cy + s * 0.1,
                              fill="", joinstyle="round", **obrys)
    elif nazwa == "szuflada":
        plotno.create_polygon(cx - s, cy, cx - s * 0.6, cy - s * 0.75, cx + s * 0.6, cy - s * 0.75, cx + s, cy,
                              cx + s, cy + s * 0.75, cx - s, cy + s * 0.75, fill="", joinstyle="round", **obrys)
        plotno.create_line(cx - s, cy, cx - s * 0.35, cy, cx - s * 0.25, cy + s * 0.25, cx + s * 0.25, cy + s * 0.25,
                           cx + s * 0.35, cy, cx + s, cy, **linia)
    elif nazwa == "zaznaczenie":
        plotno.create_line(cx - s * 0.55, cy, cx - s * 0.12, cy + s * 0.42, cx + s * 0.6, cy - s * 0.45, **linia)
    elif nazwa == "strzalka":
        plotno.create_line(cx - s * 0.25, cy - s * 0.5, cx + s * 0.25, cy, cx - s * 0.25, cy + s * 0.5, **linia)
    elif nazwa == "ksiezyc":
        plotno.create_oval(cx - s * 0.8, cy - s * 0.8, cx + s * 0.8, cy + s * 0.8, fill=kolor, outline="", tags=tagi)
        plotno.create_oval(cx - s * 0.35, cy - s * 1.05, cx + s * 1.15, cy + s * 0.45, fill=kolor_tla, outline="",
                           tags=tagi)
    elif nazwa == "slonce":
        plotno.create_oval(cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42, fill=kolor, outline="",
                           tags=tagi)
        for numer in range(8):
            kat = math.pi / 4 * numer
            plotno.create_line(cx + math.cos(kat) * s * 0.65, cy + math.sin(kat) * s * 0.65,
                               cx + math.cos(kat) * s * 0.95, cy + math.sin(kat) * s * 0.95, **linia)


def skroc_tekst(tekst, czcionka, maksymalna_szerokosc):
    if czcionka.measure(tekst) <= maksymalna_szerokosc:
        return tekst
    lewa, prawa = tekst[:len(tekst) // 2], tekst[len(tekst) // 2:]
    while lewa and prawa and czcionka.measure(lewa + "…" + prawa) > maksymalna_szerokosc:
        lewa, prawa = lewa[:-1], prawa[1:]
    return lewa + "…" + prawa


def formatuj_rozmiar(liczba_bajtow):
    if liczba_bajtow < 1024:
        return f"{liczba_bajtow} B"
    for jednostka in ("KB", "MB", "GB", "TB"):
        liczba_bajtow /= 1024
        if liczba_bajtow < 1024 or jednostka == "TB":
            return f"{liczba_bajtow:.1f} {jednostka}"
    return f"{liczba_bajtow} B"


class Karta(tk.Canvas):
    def __init__(self, rodzic, aplikacja, promien=16, odstep=16, rozciagliwa=False):
        self.paleta = aplikacja.paleta
        super().__init__(rodzic, bg=self.paleta["tlo"], highlightthickness=0, bd=0, height=1)
        self.promien = promien
        self.odstep = odstep
        self.rozciagliwa = rozciagliwa

        self.wnetrze = tk.Frame(self, bg=self.paleta["karta"])
        poczatek = MARGINES_CIENIA + odstep
        self.okno_wnetrza = self.create_window(poczatek, poczatek, window=self.wnetrze, anchor="nw")
        self.bind("<Configure>", self.przerysuj)
        if not rozciagliwa:
            self.wnetrze.bind("<Configure>", self.dopasuj_wysokosc)
            self.after_idle(self.dopasuj_wysokosc)

    def dopasuj_wysokosc(self, zdarzenie=None):
        if not self.winfo_exists():
            return
        wysokosc = self.wnetrze.winfo_reqheight() + 2 * (MARGINES_CIENIA + self.odstep)
        if int(self.cget("height")) != wysokosc:
            self.configure(height=wysokosc)

    def przerysuj(self, zdarzenie):
        szerokosc, wysokosc = zdarzenie.width, zdarzenie.height
        m = MARGINES_CIENIA
        self.delete("tlo")
        rysuj_cien(self, m, m, szerokosc - m, wysokosc - m, self.promien, self.paleta["tlo"], "#000000",
                   self.paleta["krycie_cienia"], 8, 3, tagi="tlo")
        rysuj_prostokat(self, m, m, szerokosc - m, wysokosc - m, self.promien, self.paleta["karta"], tagi="tlo")

        wewnatrz = m + self.odstep
        self.itemconfigure(self.okno_wnetrza, width=max(szerokosc - 2 * wewnatrz, 1))
        if self.rozciagliwa:
            self.itemconfigure(self.okno_wnetrza, height=max(wysokosc - 2 * wewnatrz, 1))


class Licznik(tk.Canvas):
    def __init__(self, rodzic, aplikacja, zmienna, minimum, maksimum):
        paleta, czcionki = aplikacja.paleta, aplikacja.czcionki
        szerokosc, wysokosc = 118, 34
        super().__init__(rodzic, width=szerokosc, height=wysokosc, bg=paleta["karta"], highlightthickness=0, bd=0)
        self.zmienna, self.minimum, self.maksimum = zmienna, minimum, maksimum
        self.szerokosc_przycisku = 36

        rysuj_prostokat(self, 0, 0, szerokosc, wysokosc, 9, paleta["akcent_tlo"])
        self.create_text(18, wysokosc / 2, text="−", font=czcionki["licznik"], fill=paleta["akcent"])
        self.create_text(szerokosc - 18, wysokosc / 2, text="+", font=czcionki["licznik"], fill=paleta["akcent"])
        self.wartosc = self.create_text(szerokosc / 2, wysokosc / 2, text=str(zmienna.get()),
                                        font=czcionki["tekst_pogrubiony"], fill=paleta["tekst"])

        self.bind("<Button-1>", self.klikniecie)
        self.bind("<Motion>", lambda zdarzenie: self.configure(
            cursor="" if self.szerokosc_przycisku < zdarzenie.x < szerokosc - self.szerokosc_przycisku else "hand2"))
        self.bind("<MouseWheel>", lambda zdarzenie: self.zmien(1 if zdarzenie.delta > 0 else -1))
        self.bind("<Button-4>", lambda zdarzenie: self.zmien(1))
        self.bind("<Button-5>", lambda zdarzenie: self.zmien(-1))

    def klikniecie(self, zdarzenie):
        if zdarzenie.x <= self.szerokosc_przycisku:
            self.zmien(-1)
        elif zdarzenie.x >= self.winfo_width() - self.szerokosc_przycisku:
            self.zmien(1)

    def zmien(self, zmiana):
        nowa_wartosc = min(max(self.zmienna.get() + zmiana, self.minimum), self.maksimum)
        if nowa_wartosc != self.zmienna.get():
            self.zmienna.set(nowa_wartosc)
            self.itemconfigure(self.wartosc, text=str(nowa_wartosc))


class PoleTekstowe(tk.Canvas):
    def __init__(self, rodzic, aplikacja, zmienna, podpowiedz):
        self.paleta, czcionki = aplikacja.paleta, aplikacja.czcionki
        super().__init__(rodzic, height=40, bg=self.paleta["karta"], highlightthickness=0, bd=0)
        self.zmienna = zmienna
        self.aktywne = False

        self.pole = tk.Entry(self, textvariable=zmienna, font=czcionki["kod"], bg=self.paleta["tlo"],
                             fg=self.paleta["tekst"], insertbackground=self.paleta["akcent"], relief="flat", bd=0,
                             highlightthickness=0, selectbackground=self.paleta["akcent_miekki"],
                             selectforeground=self.paleta["tekst"])
        self.okno_pola = self.create_window(14, 17, window=self.pole, anchor="w")
        self.podpowiedz = tk.Label(self.pole, text=podpowiedz, font=czcionki["kod"], bg=self.paleta["tlo"],
                                   fg=self.paleta["tekst_drugi"], bd=0, padx=0, pady=0)
        self.podpowiedz.bind("<Button-1>", lambda zdarzenie: self.pole.focus_set())

        self.pole.bind("<FocusIn>", lambda zdarzenie: self.ustaw_aktywne(True))
        self.pole.bind("<FocusOut>", lambda zdarzenie: self.ustaw_aktywne(False))
        self.pole.bind("<Escape>", lambda zdarzenie: self.zmienna.set(""))
        self.bind("<Configure>", lambda zdarzenie: self.przerysuj())
        self.bind("<Button-1>", lambda zdarzenie: self.pole.focus_set())
        self.odswiez_podpowiedz()

    def ustaw_aktywne(self, aktywne):
        self.aktywne = aktywne
        self.przerysuj()

    def przerysuj(self):
        szerokosc = self.winfo_width()
        self.delete("tlo")
        rysuj_cien(self, 1, 1, szerokosc - 1, 33, 11, self.paleta["karta"], "#000000", self.paleta["krycie_cienia"],
                   4, 2, tagi="tlo")
        rysuj_prostokat(self, 1, 1, szerokosc - 1, 33, 11, self.paleta["tlo"],
                        obrys=self.paleta["akcent"] if self.aktywne else "", tagi="tlo")
        self.itemconfigure(self.okno_pola, width=max(szerokosc - 28, 1))

    def odswiez_podpowiedz(self):
        if self.zmienna.get():
            self.podpowiedz.place_forget()
        else:
            self.podpowiedz.place(x=1, rely=0.5, anchor="w")


class PoleWyboru(tk.Frame):
    def __init__(self, rodzic, aplikacja, zmienna, opis):
        self.paleta = aplikacja.paleta
        super().__init__(rodzic, bg=self.paleta["karta"], cursor="hand2")
        self.zmienna = zmienna
        self.plotno = tk.Canvas(self, width=22, height=22, bg=self.paleta["karta"], highlightthickness=0, bd=0)
        self.plotno.pack(side="left")
        etykieta = tk.Label(self, text=opis, font=aplikacja.czcionki["tekst"], bg=self.paleta["karta"],
                            fg=self.paleta["tekst"], padx=8)
        etykieta.pack(side="left")
        for element in (self, self.plotno, etykieta):
            element.bind("<Button-1>", lambda zdarzenie: self.przelacz())
        self.przerysuj()

    def przelacz(self):
        self.zmienna.set(not self.zmienna.get())
        self.przerysuj()

    def przerysuj(self):
        self.plotno.delete("all")
        if self.zmienna.get():
            rysuj_prostokat(self.plotno, 1, 1, 21, 21, 6, self.paleta["akcent"])
            rysuj_ikone(self.plotno, "zaznaczenie", 11, 11, 14, "#ffffff", self.paleta["akcent"])
        else:
            rysuj_prostokat(self.plotno, 1, 1, 21, 21, 6, self.paleta["karta"], obrys=self.paleta["linia"], grubosc=1.5)


class Etykietka(tk.Canvas):
    def __init__(self, rodzic, aplikacja, tekst, polecenie):
        self.paleta = aplikacja.paleta
        czcionka = font.Font(font=aplikacja.czcionki["kod_maly"])
        self.szerokosc, self.wysokosc = czcionka.measure(tekst) + 24, 26
        super().__init__(rodzic, width=self.szerokosc, height=self.wysokosc, bg=self.paleta["karta"],
                         highlightthickness=0, bd=0, cursor="hand2")
        self.tlo = rysuj_prostokat(self, 0, 0, self.szerokosc, self.wysokosc, 8, self.paleta["akcent_tlo"])
        self.napis = self.create_text(self.szerokosc / 2, self.wysokosc / 2, text=tekst,
                                      font=aplikacja.czcionki["kod_maly"], fill=self.paleta["akcent"])
        self.bind("<Button-1>", lambda zdarzenie: polecenie())

    def ustaw_aktywna(self, aktywna):
        self.itemconfigure(self.tlo, fill=self.paleta["akcent"] if aktywna else self.paleta["akcent_tlo"])
        self.itemconfigure(self.napis, fill="#ffffff" if aktywna else self.paleta["akcent"])


class PrzyciskMotywu(tk.Canvas):
    def __init__(self, rodzic, aplikacja):
        paleta = aplikacja.paleta
        m = MARGINES_CIENIA
        super().__init__(rodzic, width=38 + 2 * m, height=32 + 2 * m, bg=paleta["tlo"], highlightthickness=0, bd=0,
                         cursor="hand2")
        rysuj_cien(self, m, m, m + 38, m + 32, 9, paleta["tlo"], "#000000", paleta["krycie_cienia"] * 1.2, 4, 2)
        rysuj_prostokat(self, m, m, m + 38, m + 32, 9, paleta["karta"])
        kolor_ikony = zmieszaj(paleta["karta"], paleta["tekst"], 0.7)
        rysuj_ikone(self, "slonce" if aplikacja.ciemny.get() else "ksiezyc", m + 19, m + 16, 18, kolor_ikony,
                    paleta["karta"])
        self.bind("<Button-1>", lambda zdarzenie: aplikacja.przelacz_motyw())


class PrzelacznikJezyka(tk.Canvas):
    JEZYKI = ("pl", "en")
    SZEROKOSC_POLA = 40

    def __init__(self, rodzic, aplikacja):
        paleta, czcionki = aplikacja.paleta, aplikacja.czcionki
        m = MARGINES_CIENIA
        szerokosc = self.SZEROKOSC_POLA * len(self.JEZYKI) + 6
        super().__init__(rodzic, width=szerokosc + 2 * m, height=32 + 2 * m, bg=paleta["tlo"], highlightthickness=0,
                         bd=0, cursor="hand2")
        self.aplikacja = aplikacja
        rysuj_cien(self, m, m, m + szerokosc, m + 32, 9, paleta["tlo"], "#000000", paleta["krycie_cienia"] * 1.2, 4, 2)
        rysuj_prostokat(self, m, m, m + szerokosc, m + 32, 9, paleta["karta"])
        for numer, jezyk in enumerate(self.JEZYKI):
            x0 = m + 3 + numer * self.SZEROKOSC_POLA
            aktywny = aplikacja.jezyk.get() == jezyk
            if aktywny:
                rysuj_prostokat(self, x0, m + 3, x0 + self.SZEROKOSC_POLA, m + 29, 7, paleta["akcent"])
            self.create_text(x0 + self.SZEROKOSC_POLA / 2, m + 16, text=jezyk.upper(),
                             font=czcionki["tekst_pogrubiony"], fill="#ffffff" if aktywny else paleta["tekst_drugi"])
        self.bind("<Button-1>", self.klikniecie)

    def klikniecie(self, zdarzenie):
        numer = int((zdarzenie.x - MARGINES_CIENIA - 3) // self.SZEROKOSC_POLA)
        if 0 <= numer < len(self.JEZYKI):
            self.aplikacja.ustaw_jezyk(self.JEZYKI[numer])


class PanelBoczny(tk.Canvas):
    def __init__(self, rodzic, aplikacja):
        self.aplikacja = aplikacja
        self.paleta = aplikacja.paleta
        self.czcionki = aplikacja.czcionki
        super().__init__(rodzic, width=SZEROKOSC_PANELU, bg=self.paleta["panel_gora"], highlightthickness=0, bd=0)
        self.obraz_naglowka = self.utworz_obraz_naglowka()
        self.wysokosc = 0
        self.informacje = {}
        self.bind("<Configure>", self.przy_zmianie_rozmiaru)

    def kolor_naglowka(self, y):
        return zmieszaj(self.paleta["panel_gora"], self.paleta["panel_dol"], y / (WYSOKOSC_NAGLOWKA_PANELU - 1))

    def utworz_obraz_naglowka(self):
        p = self.paleta
        klucz = "ciemny" if self.aplikacja.ciemny.get() else "jasny"
        if klucz in self.aplikacja.obrazy_naglowka:
            return self.aplikacja.obrazy_naglowka[klucz]

        szerokosc, wysokosc = SZEROKOSC_PANELU, WYSOKOSC_NAGLOWKA_PANELU
        fala_1 = profil_krzywej((0, 60), (szerokosc * 0.35, 10), (szerokosc * 0.65, 150), (szerokosc, 110), szerokosc)
        fala_2 = profil_krzywej((0, 150), (szerokosc * 0.4, 110), (szerokosc * 0.6, 250), (szerokosc, 200), szerokosc)
        wiersze = []
        for y in range(wysokosc):
            baza = na_rgb(self.kolor_naglowka(y))
            piksele = []
            for x in range(szerokosc):
                pokrycie_1 = min(max(fala_1[x] - y, 0), 1)
                pokrycie_2 = min(max(fala_2[x] - y, 0), 1)
                biel = 1 - (1 - p["krycie_fali_1"] * pokrycie_1) * (1 - p["krycie_fali_2"] * pokrycie_2)
                piksele.append("#%02x%02x%02x" % tuple(round(c + (255 - c) * biel) for c in baza))
            wiersze.append("{" + " ".join(piksele) + "}")
        obraz = tk.PhotoImage(width=szerokosc, height=wysokosc)
        obraz.put(" ".join(wiersze))
        self.aplikacja.obrazy_naglowka[klucz] = obraz
        return obraz

    def kolory_dolu(self):
        p = self.paleta
        krycie_gora, krycie_dol = p["krycie_dolu_panelu"]
        return (zmieszaj(p["panel_gora"], p["panel_dol"], krycie_gora),
                zmieszaj(p["panel_gora"], p["panel_gora"], krycie_dol))

    def kolor_tla(self, y):
        if y < WYSOKOSC_NAGLOWKA_PANELU:
            return self.kolor_naglowka(y)
        gora, dol = self.kolory_dolu()
        return zmieszaj(gora, dol, (y - WYSOKOSC_NAGLOWKA_PANELU) / max(self.wysokosc - WYSOKOSC_NAGLOWKA_PANELU, 1))

    def przy_zmianie_rozmiaru(self, zdarzenie):
        if zdarzenie.height != self.wysokosc:
            self.wysokosc = zdarzenie.height
            self.rysuj()

    def ustaw_informacje(self, informacje):
        self.informacje = informacje
        self.rysuj()

    def rysuj(self):
        p, c, t = self.paleta, self.czcionki, self.aplikacja.tekst
        srodek = SZEROKOSC_PANELU / 2
        self.delete("all")
        if self.wysokosc <= WYSOKOSC_NAGLOWKA_PANELU:
            return

        self.create_image(0, 0, image=self.obraz_naglowka, anchor="nw")
        for y in range(WYSOKOSC_NAGLOWKA_PANELU, self.wysokosc):
            self.create_line(0, y + 0.5, SZEROKOSC_PANELU, y + 0.5, fill=self.kolor_tla(y))

        rysuj_logo(self, srodek - 48, 28, 96, 84, p["akcent_miekki"], p["akcent_mocny"])
        self.create_text(srodek, 140, text=NAZWA_PROGRAMU, font=c["logo"], fill=p["tekst"])
        self.create_text(srodek, 174, text=WERSJA, font=c["wersja"], fill=p["akcent_mocny"])

        y = WYSOKOSC_NAGLOWKA_PANELU + 18
        y = self.rysuj_karte_informacji(y) + 18
        for numer, (ikona, klucz, polecenie) in enumerate((
                ("folder", "otworz_plik", self.aplikacja.otworz_plik),
                ("zapis", "zapisz_wyniki", self.aplikacja.zapisz_wyniki),
                ("kopiuj", "kopiuj_wyniki", self.aplikacja.kopiuj_wyniki))):
            self.rysuj_pozycje_menu(f"pozycja{numer}", y, ikona, t(klucz), t(klucz + "_opis"), polecenie,
                                    aktywna=numer == 0)
            y += 56 + 6

        y += 12
        self.create_line(16, y + 0.5, SZEROKOSC_PANELU - 16, y + 0.5,
                         fill=zmieszaj(self.kolor_tla(y), p["tekst_drugi"], 0.18))
        self.rysuj_przycisk_informacji(y + 18)

    def rysuj_karte_informacji(self, y):
        p, c, t = self.paleta, self.czcionki, self.aplikacja.tekst
        x0, x1 = 16, SZEROKOSC_PANELU - 16
        wiersze = (("dysk", "rozmiar"), ("dokument", "typ_pliku"), ("lista", "znalezione_lancuchy"),
                   ("lejek", "wyswietlane"))
        wysokosc = 16 + 36 + len(wiersze) * 32 + 12
        kolor_karty = zmieszaj(self.kolor_tla(y + wysokosc / 2), p["karta"], 0.92)

        rysuj_cien(self, x0, y, x1, y + wysokosc, 16, self.kolor_tla(y + wysokosc), "#000000", p["krycie_cienia"], 8, 4)
        rysuj_prostokat(self, x0, y, x1, y + wysokosc, 16, kolor_karty,
                        obrys=zmieszaj(kolor_karty, "#ffffff", p["krycie_obrysu"]))

        rysuj_ikone(self, "dokument", x0 + 30, y + 34, 26, p["akcent_mocny"], kolor_karty)
        szerokosc_tekstu = x1 - 16 - (x0 + 58)
        tytul = skroc_tekst(self.informacje.get("nazwa", t("brak_pliku")), font.Font(font=c["naglowek_karty"]),
                            szerokosc_tekstu)
        podtytul = skroc_tekst(self.informacje.get("katalog", t("wybierz_aby_zaczac")), font.Font(font=c["opis"]),
                               szerokosc_tekstu)
        self.create_text(x0 + 58, y + 25, text=tytul, font=c["naglowek_karty"], fill=p["tekst"], anchor="w")
        self.create_text(x0 + 58, y + 44, text=podtytul, font=c["opis"], fill=p["tekst_drugi"], anchor="w")

        for numer, (ikona, klucz) in enumerate(wiersze):
            srodek_y = y + 16 + 36 + 14 + numer * 32 + 8
            rysuj_ikone(self, ikona, x0 + 25, srodek_y, 14, p["tekst_drugi"], kolor_karty)
            self.create_text(x0 + 44, srodek_y, text=t(klucz), font=c["tekst"], fill=p["tekst_drugi"], anchor="w")
            self.create_text(x1 - 16, srodek_y, text=self.informacje.get(klucz, "-"), font=c["tekst"],
                             fill=p["tekst"], anchor="e")
        return y + wysokosc

    def rysuj_pozycje_menu(self, tag, y, ikona, tytul, podtytul, polecenie, aktywna):
        p, c = self.paleta, self.czcionki
        x0, x1, y1 = 16, SZEROKOSC_PANELU - 16, y + 56
        kolor_spoczynku = self.kolor_tla(y + 28)
        kolor_najechania = zmieszaj(kolor_spoczynku, "#ffffff", p["krycie_najechania"])

        if aktywna:
            rysuj_cien(self, x0, y, x1, y1, 14, kolor_spoczynku, p["akcent_mocny"], 0.30, 8, 4, tagi=tag)
            rysuj_gradient_poziomy(self, x0, y, x1, y1, 14, p["akcent_mocny"], p["akcent"], tagi=tag)
            kolor_babelka, kolor_ikony = zmieszaj(p["akcent_mocny"], "#ffffff", 0.25), "#ffffff"
            kolor_tytulu, kolor_podtytulu = "#ffffff", zmieszaj(p["akcent"], "#ffffff", 0.85)
            kolor_strzalki = zmieszaj(p["akcent"], "#ffffff", 0.9)
        else:
            tlo = rysuj_prostokat(self, x0, y, x1, y1, 14, kolor_spoczynku, tagi=tag)
            self.tag_bind(tag, "<Enter>", lambda zdarzenie: self.itemconfigure(tlo, fill=kolor_najechania), add="+")
            self.tag_bind(tag, "<Leave>", lambda zdarzenie: self.itemconfigure(tlo, fill=kolor_spoczynku), add="+")
            kolor_babelka, kolor_ikony = p["akcent_tlo"], p["akcent_mocny"]
            kolor_tytulu, kolor_podtytulu = p["tekst"], p["tekst_drugi"]
            kolor_strzalki = zmieszaj(kolor_spoczynku, p["tekst_drugi"], 0.6)

        rysuj_prostokat(self, x0 + 12, y + 10, x0 + 48, y + 46, 10, kolor_babelka, tagi=tag)
        rysuj_ikone(self, ikona, x0 + 30, y + 28, 16, kolor_ikony, kolor_babelka, tagi=tag)
        self.create_text(x0 + 60, y + 20, text=tytul, font=c["pozycja"], fill=kolor_tytulu, anchor="w", tags=tag)
        self.create_text(x0 + 60, y + 38, text=podtytul, font=c["maly"], fill=kolor_podtytulu, anchor="w", tags=tag)
        rysuj_ikone(self, "strzalka", x1 - 18, y + 28, 11, kolor_strzalki, kolor_spoczynku, tagi=tag)

        self.tag_bind(tag, "<Button-1>", lambda zdarzenie: polecenie())
        self.tag_bind(tag, "<Enter>", lambda zdarzenie: self.configure(cursor="hand2"), add="+")
        self.tag_bind(tag, "<Leave>", lambda zdarzenie: self.configure(cursor=""), add="+")

    def rysuj_przycisk_informacji(self, y):
        p, c = self.paleta, self.czcionki
        kolor_spoczynku = self.kolor_tla(y + 18)
        kolor_najechania = zmieszaj(kolor_spoczynku, "#ffffff", p["krycie_najechania"])
        tlo = rysuj_prostokat(self, 16, y, SZEROKOSC_PANELU - 16, y + 36, 12, kolor_spoczynku, tagi="informacje")
        rysuj_ikone(self, "info", 16 + 30, y + 18, 17, p["tekst_drugi"], kolor_spoczynku, tagi="informacje")
        self.create_text(16 + 60, y + 18, text=self.aplikacja.tekst("o_programie"), font=c["pozycja_zwykla"],
                         fill=p["tekst"], anchor="w", tags="informacje")

        def najechanie(aktywne):
            self.itemconfigure(tlo, fill=kolor_najechania if aktywne else kolor_spoczynku)
            self.configure(cursor="hand2" if aktywne else "")

        self.tag_bind("informacje", "<Enter>", lambda zdarzenie: najechanie(True))
        self.tag_bind("informacje", "<Leave>", lambda zdarzenie: najechanie(False))
        self.tag_bind("informacje", "<Button-1>", lambda zdarzenie: self.aplikacja.pokaz_informacje())


class AplikacjaStringsFinder:
    def __init__(self, okno):
        self.okno = okno
        self.okno.title(NAZWA_PROGRAMU)
        self.okno.geometry("1120x780")
        self.okno.minsize(980, 720)

        if NA_MACU:
            self.okno.title("")
            try:
                self.okno.wm_attributes("-stylemask", ("titled", "closable", "miniaturizable", "resizable",
                                                       "fullsizecontentview"))
            except tk.TclError:
                pass
        self.ikona = self.wczytaj_ikone()

        self.sciezka_pliku = None
        self.dane = b""
        self.lancuchy = []
        self.obcieto_lancuchy = False
        self.wyswietlane_linie = []
        self.komunikat = None
        self.obrazy_naglowka = {}

        self.minimalna_dlugosc = tk.IntVar(value=MINIMALNA_DLUGOSC)
        self.filtr = tk.StringVar()
        self.pokaz_przesuniecie = tk.BooleanVar(value=True)
        self.ciemny = tk.BooleanVar(value=False)
        self.jezyk = tk.StringVar(value="pl")

        rodzina = ".AppleSystemUIFont" if NA_MACU else self.wybierz_czcionke(["Segoe UI", "Helvetica"])
        stala_szerokosc = self.wybierz_czcionke(["SF Mono", "Menlo", "Consolas", "DejaVu Sans Mono", "Courier"])
        self.czcionki = {
            "logo": (rodzina, -30, "bold"),
            "wersja": (rodzina, -13),
            "tytul": (rodzina, -30, "bold"),
            "podtytul": (rodzina, -15),
            "naglowek_karty": (rodzina, -15, "bold"),
            "pozycja": (rodzina, -14, "bold"),
            "pozycja_zwykla": (rodzina, -14),
            "tekst": (rodzina, -13),
            "tekst_pogrubiony": (rodzina, -13, "bold"),
            "opis": (rodzina, -12),
            "maly": (rodzina, -11),
            "licznik": (rodzina, -17, "bold"),
            "kod": (stala_szerokosc, -12),
            "kod_maly": (stala_szerokosc, -11),
        }

        skrot = "Command" if NA_MACU else "Control"
        self.okno.bind_all(f"<{skrot}-o>", lambda zdarzenie: self.otworz_plik())
        self.okno.bind_all(f"<{skrot}-s>", lambda zdarzenie: self.zapisz_wyniki())
        self.okno.bind_all(f"<{skrot}-C>", lambda zdarzenie: self.kopiuj_wyniki())
        self.okno.bind_all(f"<{skrot}-d>", lambda zdarzenie: self.przelacz_motyw())

        self.utworz_menu()
        self.zbuduj_interfejs()

        self.minimalna_dlugosc.trace_add("write", lambda *argumenty: self.przelicz_lancuchy())
        self.filtr.trace_add("write", lambda *argumenty: self.wyswietl_lancuchy())
        self.pokaz_przesuniecie.trace_add("write", lambda *argumenty: self.wyswietl_lancuchy())

    def wczytaj_ikone(self):
        """Ustawia ikone okna. Brak lub uszkodzenie pliku ikony nie moze zatrzymac programu."""
        if not os.path.isfile(SCIEZKA_IKONY):
            return None
        try:
            obraz = tk.PhotoImage(file=SCIEZKA_IKONY)
        except (tk.TclError, OSError) as blad:
            sys.stderr.write(f"strings_finder_gui: nie udalo sie wczytac ikony ({blad!r}) - pomijam\n")
            return None

        warianty = [obraz.subsample(max(1, obraz.width() // rozmiar)) for rozmiar in (64, 32)]
        ostatni_blad = None
        for zestaw in (warianty, warianty[-1:], [obraz]):
            try:
                self.okno.iconphoto(True, *zestaw)
            except tk.TclError as blad:
                ostatni_blad = blad
                continue
            return zestaw
        sys.stderr.write(f"strings_finder_gui: nie udalo sie ustawic ikony ({ostatni_blad!r}) - pomijam\n")
        return None

    @staticmethod
    def wybierz_czcionke(kandydaci):
        dostepne = set(font.families())
        return next((nazwa for nazwa in kandydaci if nazwa in dostepne), kandydaci[-1])

    @property
    def paleta(self):
        return PALETY["ciemny" if self.ciemny.get() else "jasny"]

    def tekst(self, klucz, **wartosci):
        tekst = TEKSTY[self.jezyk.get()][klucz]
        return tekst.format(**wartosci) if wartosci else tekst

    def etykieta(self, rodzic, tekst, czcionka, kolor, tlo=None, **opcje):
        return tk.Label(rodzic, text=tekst, font=self.czcionki[czcionka], fg=kolor, bg=tlo or self.paleta["karta"],
                        bd=0, padx=3, pady=0, **opcje)

    def utworz_menu(self):
        t = self.tekst
        opis_skrotu = "Cmd" if NA_MACU else "Ctrl"
        pasek_menu = tk.Menu(self.okno)

        menu_plik = tk.Menu(pasek_menu, tearoff=False)
        menu_plik.add_command(label=t("menu_otworz"), accelerator=f"{opis_skrotu}+O", command=self.otworz_plik)
        menu_plik.add_command(label=t("menu_zapisz"), accelerator=f"{opis_skrotu}+S", command=self.zapisz_wyniki)
        menu_plik.add_command(label=t("menu_kopiuj"), accelerator=f"{opis_skrotu}+Shift+C", command=self.kopiuj_wyniki)
        menu_plik.add_separator()
        menu_plik.add_command(label=t("menu_zakoncz"), command=self.okno.destroy)
        pasek_menu.add_cascade(label=t("menu_plik"), menu=menu_plik)

        menu_widok = tk.Menu(pasek_menu, tearoff=False)
        menu_widok.add_checkbutton(label=t("menu_tryb_ciemny"), variable=self.ciemny, accelerator=f"{opis_skrotu}+D",
                                   command=self.zbuduj_interfejs)
        menu_jezyk = tk.Menu(menu_widok, tearoff=False)
        for kod, nazwa in (("pl", "Polski"), ("en", "English")):
            menu_jezyk.add_radiobutton(label=nazwa, value=kod, variable=self.jezyk,
                                       command=lambda kod=kod: self.ustaw_jezyk(kod))
        menu_widok.add_cascade(label=t("menu_jezyk"), menu=menu_jezyk)
        pasek_menu.add_cascade(label=t("menu_widok"), menu=menu_widok)

        menu_pomoc = tk.Menu(pasek_menu, tearoff=False)
        menu_pomoc.add_command(label=t("o_programie"), command=self.pokaz_informacje)
        pasek_menu.add_cascade(label=t("menu_pomoc"), menu=menu_pomoc)

        self.okno.configure(menu=pasek_menu)

    def przelacz_motyw(self):
        self.ciemny.set(not self.ciemny.get())
        self.zbuduj_interfejs()

    def ustaw_jezyk(self, jezyk):
        self.jezyk.set(jezyk)
        self.utworz_menu()
        self.zbuduj_interfejs()

    def zbuduj_interfejs(self):
        for element in self.okno.winfo_children():
            if not isinstance(element, tk.Menu):
                element.destroy()
        try:
            self.okno.wm_attributes("-appearance", "darkaqua" if self.ciemny.get() else "aqua")
        except tk.TclError:
            pass
        self.okno.configure(bg=self.paleta["tlo"])
        self.ustaw_style_paskow()

        self.panel_boczny = PanelBoczny(self.okno, self)
        self.panel_boczny.pack(side="left", fill="y")
        self.utworz_panel_glowny()
        self.odswiez_informacje()
        self.wyswietl_lancuchy()

    def ustaw_style_paskow(self):
        p = self.paleta
        styl = ttk.Style(self.okno)
        styl.theme_use("clam")
        for orientacja in ("Vertical", "Horizontal"):
            nazwa = f"Karta.{orientacja}.TScrollbar"
            styl.layout(nazwa, [(f"{orientacja}.Scrollbar.trough", {"sticky": "nswe", "children": [
                (f"{orientacja}.Scrollbar.thumb", {"expand": "1", "sticky": "nswe"})]})])
            styl.configure(nazwa, troughcolor=p["karta"], background=p["linia"], bordercolor=p["karta"],
                           lightcolor=p["linia"], darkcolor=p["linia"], arrowsize=9, relief="flat", borderwidth=0)
            styl.map(nazwa, background=[("active", p["akcent_miekki"])], lightcolor=[("active", p["akcent_miekki"])],
                     darkcolor=[("active", p["akcent_miekki"])])

    def utworz_panel_glowny(self):
        p, t = self.paleta, self.tekst
        m = MARGINES_CIENIA
        panel = tk.Frame(self.okno, bg=p["tlo"])
        panel.pack(side="left", fill="both", expand=True)
        wnetrze = tk.Frame(panel, bg=p["tlo"])
        wnetrze.pack(fill="both", expand=True, padx=36 - m, pady=(26 - m, 36 - m))

        gorny_pasek = tk.Frame(wnetrze, bg=p["tlo"])
        gorny_pasek.pack(anchor="e")
        PrzelacznikJezyka(gorny_pasek, self).pack(side="left")
        PrzyciskMotywu(gorny_pasek, self).pack(side="left")

        tytul = tk.Frame(wnetrze, bg=p["tlo"])
        tytul.pack(anchor="w", padx=m)
        self.etykieta(tytul, t("tytul"), "tytul", p["tekst"], p["tlo"]).pack(side="left")
        self.etykieta(tytul, t("tytul_akcent"), "tytul", p["akcent"], p["tlo"]).pack(side="left", padx=(2, 0))
        podtytul = self.etykieta(wnetrze, t("podtytul"), "podtytul", p["tekst_drugi"], p["tlo"], anchor="w",
                                 justify="left")
        podtytul.pack(fill="x", padx=m, pady=(6, 0))
        podtytul.bind("<Configure>", lambda zdarzenie: podtytul.configure(wraplength=max(zdarzenie.width - 6, 1)))

        karta_ustawien = Karta(wnetrze, self)
        karta_ustawien.pack(fill="x", pady=(22 - m, 0))
        self.utworz_ustawienia(karta_ustawien.wnetrze)

        sekcja = tk.Frame(wnetrze, bg=p["tlo"])
        sekcja.pack(fill="x", padx=m, pady=(22 - m, 0))
        self.naglowek_wynikow = self.etykieta(sekcja, t("wyniki"), "tekst_pogrubiony", p["akcent"], p["tlo"])
        self.naglowek_wynikow.pack(side="left")
        wyczysc = self.etykieta(sekcja, t("wyczysc_filtr"), "opis", p["tekst_drugi"], p["tlo"], cursor="hand2")
        wyczysc.pack(side="right")
        wyczysc.bind("<Button-1>", lambda zdarzenie: self.filtr.set(""))
        wyczysc.bind("<Enter>", lambda zdarzenie: wyczysc.configure(fg=p["akcent"]))
        wyczysc.bind("<Leave>", lambda zdarzenie: wyczysc.configure(fg=p["tekst_drugi"]))
        self.licznik_wynikow = self.etykieta(sekcja, "", "opis", p["akcent"], p["tlo"])
        self.licznik_wynikow.pack(side="right", padx=(0, 14))

        karta_wynikow = Karta(wnetrze, self, odstep=6, rozciagliwa=True)
        karta_wynikow.pack(fill="both", expand=True)
        self.utworz_pole_wynikow(karta_wynikow.wnetrze)

    def utworz_ustawienia(self, rodzic):
        p, t = self.paleta, self.tekst

        naglowek = tk.Frame(rodzic, bg=p["karta"])
        naglowek.pack(fill="x")
        babelek = tk.Canvas(naglowek, width=40, height=40, bg=p["karta"], highlightthickness=0, bd=0)
        babelek.create_oval(0, 0, 40, 40, fill=p["akcent_tlo"], outline="")
        rysuj_ikone(babelek, "lupa", 20, 20, 17, p["akcent_mocny"], p["akcent_tlo"])
        babelek.pack(side="left")
        opisy = tk.Frame(naglowek, bg=p["karta"])
        opisy.pack(side="left", padx=7)
        self.etykieta(opisy, t("parametry"), "pozycja", p["tekst"]).pack(anchor="w")
        self.etykieta(opisy, t("parametry_opis"), "opis", p["tekst_drugi"]).pack(anchor="w", pady=(2, 0))
        self.znacznik_pliku = tk.Canvas(naglowek, width=22, height=22, bg=p["karta"], highlightthickness=0, bd=0)
        self.znacznik_pliku.pack(side="right", anchor="n")

        kontrolki = tk.Frame(rodzic, bg=p["karta"])
        kontrolki.pack(fill="x", pady=(16, 0))
        for kolumna, klucz in enumerate(("minimalna_dlugosc", "filtr", "przesuniecie")):
            self.etykieta(kontrolki, t(klucz), "opis", p["tekst_drugi"]).grid(
                row=0, column=kolumna, sticky="w", padx=(0 if kolumna == 0 else 17, 0))
        Licznik(kontrolki, self, self.minimalna_dlugosc, 1, MAKSYMALNA_DLUGOSC).grid(row=1, column=0, sticky="w",
                                                                                    pady=(6, 0))
        self.pole_filtra = PoleTekstowe(kontrolki, self, self.filtr, t("podpowiedz_filtra"))
        self.pole_filtra.grid(row=1, column=1, sticky="we", padx=(20, 0), pady=(6, 0))
        PoleWyboru(kontrolki, self, self.pokaz_przesuniecie, t("pokaz_hex")).grid(row=1, column=2, sticky="w",
                                                                                  padx=(20, 0), pady=(6, 6))
        kontrolki.columnconfigure(1, weight=1)

        szybkie = tk.Frame(rodzic, bg=p["karta"])
        szybkie.pack(fill="x", pady=(10, 0))
        self.etykieta(szybkie, t("szybkie_filtry"), "opis", p["tekst_drugi"]).pack(side="left", padx=(0, 3))
        self.etykietki = {}
        for fraza in SZYBKIE_FILTRY:
            etykietka = Etykietka(szybkie, self, fraza, lambda fraza=fraza: self.ustaw_szybki_filtr(fraza))
            etykietka.pack(side="left", padx=(6, 0))
            self.etykietki[fraza] = etykietka

        self.polecenie_terminalowe = self.etykieta(rodzic, "", "kod_maly", p["tekst_drugi"], anchor="w")
        self.polecenie_terminalowe.pack(fill="x", pady=(14, 0))

    def utworz_pole_wynikow(self, rodzic):
        p, c = self.paleta, self.czcionki
        self.pole_wynikow = tk.Text(rodzic, font=c["kod"], bg=p["karta"], fg=p["tekst"], relief="flat", bd=0,
                                    padx=12, pady=8, wrap="none", highlightthickness=0, insertwidth=0,
                                    spacing1=2, spacing3=2, selectbackground=p["akcent_miekki"],
                                    selectforeground=p["tekst"], inactiveselectbackground=p["akcent_miekki"])
        pasek_pionowy = ttk.Scrollbar(rodzic, orient="vertical", style="Karta.Vertical.TScrollbar",
                                      command=self.pole_wynikow.yview)
        pasek_poziomy = ttk.Scrollbar(rodzic, orient="horizontal", style="Karta.Horizontal.TScrollbar",
                                      command=self.pole_wynikow.xview)
        self.pole_wynikow.configure(yscrollcommand=self.ukrywany_pasek(pasek_pionowy),
                                    xscrollcommand=self.ukrywany_pasek(pasek_poziomy))
        self.pole_wynikow.grid(row=0, column=0, sticky="nsew")
        pasek_pionowy.grid(row=0, column=1, sticky="ns")
        pasek_poziomy.grid(row=1, column=0, sticky="ew")
        rodzic.rowconfigure(0, weight=1)
        rodzic.columnconfigure(0, weight=1)

        self.pole_wynikow.tag_configure("przesuniecie", foreground=p["tekst_drugi"])
        self.pole_wynikow.tag_configure("trafienie", foreground=p["akcent"], background=p["akcent_tlo"])
        self.pole_wynikow.configure(state="disabled")

        self.pusty_stan = tk.Canvas(rodzic, bg=p["karta"], highlightthickness=0, bd=0)
        self.pusty_stan.bind("<Configure>", lambda zdarzenie: self.rysuj_pusty_stan())

    @staticmethod
    def ukrywany_pasek(pasek):
        def ustaw(poczatek, koniec):
            if float(poczatek) <= 0 and float(koniec) >= 1:
                pasek.grid_remove()
            else:
                pasek.grid()
            pasek.set(poczatek, koniec)
        return ustaw

    def rysuj_pusty_stan(self):
        p, c, t = self.paleta, self.czcionki, self.tekst
        plotno = self.pusty_stan
        plotno.delete("all")
        if self.sciezka_pliku is None:
            tytul, opis = t("nie_wybrano_pliku"), t("nie_wybrano_pliku_opis")
        else:
            tytul, opis = t("brak_wynikow"), t("brak_wynikow_opis")
        srodek_x, srodek_y = plotno.winfo_width() / 2, plotno.winfo_height() / 2
        rysuj_ikone(plotno, "szuflada", srodek_x, srodek_y - 30, 34, p["linia"], p["karta"])
        plotno.create_text(srodek_x, srodek_y + 10, text=tytul, font=c["pozycja_zwykla"], fill=p["tekst_drugi"])
        plotno.create_text(srodek_x, srodek_y + 32, text=opis, font=c["opis"], fill=p["tekst_drugi"])

    def otworz_plik(self):
        sciezka = filedialog.askopenfilename(title=self.tekst("okno_otwierania"))
        if not sciezka:
            return
        try:
            self.dane = wczytaj_plik(sciezka, MAKSYMALNY_ROZMIAR_PLIKU)
        except OSError as blad:
            if isinstance(blad, PlikZbytDuzy):
                opis = self.tekst("plik_zbyt_duzy", limit=blad.limit // MEBIBAJT)
            elif isinstance(blad, NieZwyklyPlik):
                opis = self.tekst("nie_zwykly_plik")
            else:
                opis = blad.strerror or str(blad)
            messagebox.showerror(self.tekst("blad_odczytu"), f"{self.tekst('blad_odczytu_opis')}\n{sciezka}\n\n{opis}")
            return

        self.sciezka_pliku = sciezka
        self.przelicz_lancuchy()
        if self.obcieto_lancuchy:
            limit = f"{MAKSYMALNA_LICZBA_LANCUCHOW:,}".replace(",", " " if self.jezyk.get() == "pl" else ",")
            messagebox.showwarning(NAZWA_PROGRAMU, self.tekst("limit_lancuchow", limit=limit))

    def przelicz_lancuchy(self):
        if self.sciezka_pliku is None:
            return
        self.lancuchy = znajdz_lancuchy(self.dane, self.minimalna_dlugosc.get(), MAKSYMALNA_LICZBA_LANCUCHOW + 1)
        self.obcieto_lancuchy = len(self.lancuchy) > MAKSYMALNA_LICZBA_LANCUCHOW
        if self.obcieto_lancuchy:
            del self.lancuchy[MAKSYMALNA_LICZBA_LANCUCHOW:]
        self.wyswietl_lancuchy()

    def wyswietl_lancuchy(self):
        fraza = self.filtr.get().lower()
        pokaz_przesuniecie = self.pokaz_przesuniecie.get()

        fragmenty = []
        self.wyswietlane_linie = []
        for przesuniecie, lancuch in self.lancuchy:
            if fraza and fraza not in lancuch.lower():
                continue
            if pokaz_przesuniecie:
                self.wyswietlane_linie.append(f"{przesuniecie:>8x}  {lancuch}")
            else:
                self.wyswietlane_linie.append(lancuch)
            if len(self.wyswietlane_linie) <= MAKSYMALNIE_WYSWIETLANYCH:
                if pokaz_przesuniecie:
                    fragmenty += [f"{przesuniecie:>8x}  ", "przesuniecie"]
                if len(lancuch) > MAKSYMALNA_DLUGOSC_WIERSZA:
                    fragmenty += self.podziel_na_trafienia(lancuch[:MAKSYMALNA_DLUGOSC_WIERSZA], fraza)
                    fragmenty += [f" … (+{len(lancuch) - MAKSYMALNA_DLUGOSC_WIERSZA})", "przesuniecie"]
                else:
                    fragmenty += self.podziel_na_trafienia(lancuch, fraza)
                fragmenty += ["\n", ""]
        if len(self.wyswietlane_linie) > MAKSYMALNIE_WYSWIETLANYCH:
            fragmenty += [self.tekst("obcieto_wyniki", pokazane=MAKSYMALNIE_WYSWIETLANYCH,
                                     wszystkie=len(self.wyswietlane_linie)) + "\n", "przesuniecie"]

        self.pole_wynikow.configure(state="normal")
        self.pole_wynikow.delete("1.0", "end")
        if fragmenty:
            self.pole_wynikow.insert("end", *fragmenty)
        self.pole_wynikow.configure(state="disabled")

        if self.wyswietlane_linie:
            self.pusty_stan.place_forget()
        else:
            self.pusty_stan.place(x=0, y=0, relwidth=1, relheight=1)
            self.rysuj_pusty_stan()

        self.pole_filtra.odswiez_podpowiedz()
        for tekst, etykietka in self.etykietki.items():
            etykietka.ustaw_aktywna(fraza == tekst.lower())
        self.odswiez_naglowek_wynikow()
        self.odswiez_polecenie()
        self.odswiez_informacje()

    @staticmethod
    def podziel_na_trafienia(lancuch, fraza):
        if not fraza:
            return [lancuch, ""]
        fragmenty = []
        male_litery = lancuch.lower()
        pozycja = 0
        while (trafienie := male_litery.find(fraza, pozycja)) != -1:
            fragmenty += [lancuch[pozycja:trafienie], "", lancuch[trafienie:trafienie + len(fraza)], "trafienie"]
            pozycja = trafienie + len(fraza)
        fragmenty += [lancuch[pozycja:], ""]
        return fragmenty

    def ustaw_szybki_filtr(self, fraza):
        self.filtr.set("" if self.filtr.get().lower() == fraza.lower() else fraza)

    def odswiez_naglowek_wynikow(self):
        if self.komunikat:
            self.licznik_wynikow.configure(text=self.komunikat)
        elif self.sciezka_pliku and self.filtr.get():
            self.licznik_wynikow.configure(text=self.tekst("licznik_wynikow", wyswietlane=len(self.wyswietlane_linie),
                                                           wszystkie=len(self.lancuchy)))
        else:
            self.licznik_wynikow.configure(text="")
        liczba = f" ({len(self.wyswietlane_linie)})" if self.sciezka_pliku else ""
        self.naglowek_wynikow.configure(text=self.tekst("wyniki") + liczba)

    def odswiez_polecenie(self):
        p = self.paleta
        self.znacznik_pliku.delete("all")
        if self.sciezka_pliku is None:
            self.polecenie_terminalowe.configure(text=f"$ python strings_finder.py {self.tekst('argument_pliku')}",
                                                 fg=p["tekst_drugi"])
            return
        self.znacznik_pliku.create_oval(1, 1, 21, 21, fill=p["akcent"], outline="")
        rysuj_ikone(self.znacznik_pliku, "zaznaczenie", 11, 11, 13, "#ffffff", p["akcent"])

        polecenie = (f"$ python strings_finder.py {shlex.quote(os.path.basename(self.sciezka_pliku))} "
                     f"-n {self.minimalna_dlugosc.get()}")
        if self.pokaz_przesuniecie.get():
            polecenie += " -t x"
        if self.filtr.get():
            polecenie += f" | grep -iF {shlex.quote(self.filtr.get())}"
        self.polecenie_terminalowe.configure(text=polecenie, fg=p["akcent"])

    def odswiez_informacje(self):
        if self.sciezka_pliku is None:
            self.panel_boczny.ustaw_informacje({})
            return
        nazwa = os.path.basename(self.sciezka_pliku)
        rozszerzenie = os.path.splitext(nazwa)[1].lstrip(".").upper()
        katalog = os.path.dirname(self.sciezka_pliku)
        domowy = os.path.expanduser("~")
        if katalog == domowy or katalog.startswith(domowy + os.sep):
            katalog = "~" + katalog[len(domowy):]
        self.panel_boczny.ustaw_informacje({
            "nazwa": nazwa,
            "katalog": katalog,
            "rozmiar": formatuj_rozmiar(len(self.dane)),
            "typ_pliku": rozszerzenie or "-",
            "znalezione_lancuchy": f"{len(self.lancuchy)}{'+' if self.obcieto_lancuchy else ''}",
            "wyswietlane": str(len(self.wyswietlane_linie)),
        })

    def pokaz_komunikat(self, tresc):
        self.komunikat = tresc
        self.odswiez_naglowek_wynikow()

        def ukryj():
            self.komunikat = None
            if self.licznik_wynikow.winfo_exists():
                self.odswiez_naglowek_wynikow()

        self.okno.after(2000, ukryj)

    def kopiuj_wyniki(self):
        if not self.wyswietlane_linie:
            messagebox.showinfo(self.tekst("brak_wynikow"), self.tekst("nic_do_skopiowania"))
            return
        self.okno.clipboard_clear()
        self.okno.clipboard_append("\n".join(self.wyswietlane_linie))
        self.pokaz_komunikat(self.tekst("skopiowano"))

    def zapisz_wyniki(self):
        if not self.wyswietlane_linie:
            messagebox.showinfo(self.tekst("brak_wynikow"), self.tekst("nic_do_zapisania"))
            return
        nazwa_domyslna = os.path.splitext(os.path.basename(self.sciezka_pliku))[0] + self.tekst("przyrostek_pliku")
        sciezka = filedialog.asksaveasfilename(title=self.tekst("okno_zapisu"), initialfile=nazwa_domyslna,
                                               defaultextension=".txt",
                                               filetypes=[(self.tekst("plik_tekstowy"), "*.txt")])
        if not sciezka:
            return
        try:
            with open(sciezka, "w", encoding="utf-8") as plik:
                plik.write("\n".join(self.wyswietlane_linie) + "\n")
        except OSError as blad:
            messagebox.showerror(self.tekst("blad_zapisu"),
                                 f"{self.tekst('blad_zapisu_opis')}\n{sciezka}\n\n{blad.strerror}")
            return
        self.pokaz_komunikat(self.tekst("zapisano", nazwa=os.path.basename(sciezka)))

    def pokaz_informacje(self):
        messagebox.showinfo(self.tekst("o_programie"),
                            f"{NAZWA_PROGRAMU} {WERSJA}\n\n{self.tekst('o_programie_opis')}" + "\n" * 7 +
                            f"{AUTOR}")


def main():
    """Punkt wejscia wersji okienkowej."""
    if tk.TkVersion < MINIMALNA_WERSJA_TK:
        sys.stderr.write(
            f"strings_finder_gui: wymagane Tk {MINIMALNA_WERSJA_TK} lub nowsze, a ten Python ma Tk {tk.TkVersion}.\n"
            f"  (Tk {MINIMALNA_WERSJA_TK} required, this Python has Tk {tk.TkVersion}.)\n"
            "Zainstaluj Pythona z https://www.python.org albo Homebrew (brew install python python-tk).\n"
        )
        return 1
    try:
        okno = tk.Tk()
    except tk.TclError as blad:
        sys.stderr.write(f"strings_finder_gui: nie mozna otworzyc okna ({blad}).\n"
                         "Czy jest dostepny ekran (zmienna DISPLAY)? Wersja terminalowa: python strings_finder.py\n")
        return 1
    AplikacjaStringsFinder(okno)
    okno.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
