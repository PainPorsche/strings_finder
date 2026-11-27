"""Testy regresji bezpieczenstwa.

Kazdy test odpowiada znalezisku z docs/bezpieczenstwo/przeglad-2026-11.md (identyfikatory SF-1 ... SF-7)
i odtwarza jego scenariusz ataku w zmniejszonej skali, aby poprawka nie zostala przypadkiem cofnieta.
"""

import io
import os
import sys
import tracemalloc

import pytest

import strings_finder as sf

POSIX = pytest.mark.skipif(sys.platform == "win32", reason="wymaga systemu POSIX")


def test_sf1_limit_rozmiaru_pliku(tmp_path):
    """SF-1, CWE-400/770: plik wiekszy niz limit nie jest wczytywany do pamieci."""
    plik = tmp_path / "duzy.bin"
    plik.write_bytes(b"A" * 101)
    with pytest.raises(sf.PlikZbytDuzy):
        sf.wczytaj_plik(str(plik), limit=100)
    assert sf.wczytaj_plik(str(plik), limit=101) == b"A" * 101
    assert sf.wczytaj_plik(str(plik), limit=None) == b"A" * 101


def test_sf1_limit_rozmiaru_w_cli(tmp_path, capsys):
    """SF-1: CLI zglasza przekroczenie limitu i pozwala go zmienic opcja -m."""
    plik = tmp_path / "duzy.bin"
    plik.write_bytes(b"A" * (sf.MEBIBAJT + 1))
    assert sf.main([str(plik), "-m", "1"]) == 1
    assert "-m" in capsys.readouterr().err
    assert sf.main([str(plik), "-m", "0", "-n", "100"]) == 0


@POSIX
def test_sf1_urzadzenie_jest_odrzucane():
    """SF-1: /dev/zero (nieskonczony strumien) jest odrzucany zamiast czytany bez konca."""
    with pytest.raises(sf.NieZwyklyPlik):
        sf.wczytaj_plik("/dev/zero")


@POSIX
def test_sf1_dowiazanie_do_urzadzenia_jest_odrzucane(tmp_path):
    """SF-1, CWE-59: dowiazanie symboliczne nie omija sprawdzenia typu pliku."""
    dowiazanie = tmp_path / "zwykly_plik.bin"
    dowiazanie.symlink_to("/dev/zero")
    with pytest.raises(sf.NieZwyklyPlik):
        sf.wczytaj_plik(str(dowiazanie))


@POSIX
def test_sf1_potok_jest_odrzucany_bez_zawieszenia(tmp_path):
    """SF-1: potok nazwany (FIFO) jest odrzucany bez otwierania, wiec program nie czeka na pisarza."""
    potok = tmp_path / "potok"
    os.mkfifo(potok)
    with pytest.raises(sf.NieZwyklyPlik):
        sf.wczytaj_plik(str(potok))


def test_sf1_katalog_jest_odrzucany(tmp_path):
    """SF-1, CWE-20: katalog nie jest traktowany jak plik."""
    with pytest.raises(sf.NieZwyklyPlik):
        sf.wczytaj_plik(str(tmp_path))


def test_sf2_oczyszczanie_tekstu():
    """SF-2, CWE-150: znaki sterujace i znaki kierunku tekstu sa zamieniane na widoczne sekwencje."""
    zlosliwa = "a\x1b]0;pwned\x07b\nc\u202ed.txt"
    wynik = sf.bezpieczny_tekst(zlosliwa)
    assert wynik == "a\\x1b]0;pwned\\x07b\\x0ac\\u202ed.txt"
    assert all(znak.isprintable() for znak in wynik)
    assert sf.bezpieczny_tekst("zażółć gęślą.bin") == "zażółć gęślą.bin"


@pytest.mark.skipif(sys.platform == "win32", reason="nazwy plikow z ESC niedozwolone w Windows")
def test_sf2_nazwa_pliku_nie_steruje_terminalem(tmp_path, capsys):
    """SF-2, CWE-150: nazwa pliku z sekwencja OSC (zmiana tytulu okna) nie trafia do terminala."""
    plik = tmp_path / "x\x1b]0;tytul\x07.bin"
    plik.write_bytes(b"sekret")
    assert sf.main([str(plik), "-f"]) == 0
    assert sf.main([str(tmp_path / "brak\x1b[2J")]) == 1
    wynik = capsys.readouterr()
    for strumien in (wynik.out, wynik.err):
        assert "\x1b" not in strumien and "\x07" not in strumien
    assert "\\x1b]0;tytul\\x07.bin: sekret" in wynik.out


def test_sf3_gui_ogranicza_liczbe_lancuchow(okno, monkeypatch):
    """SF-3, CWE-770: GUI nie trzyma w pamieci nieograniczonej liczby lancuchow."""
    gui = pytest.importorskip("strings_finder_gui")
    monkeypatch.setattr(gui, "MAKSYMALNA_LICZBA_LANCUCHOW", 5)
    aplikacja = gui.AplikacjaStringsFinder(okno)
    aplikacja.sciezka_pliku = "test.bin"
    aplikacja.dane = b"AAAA\x00" * 20
    aplikacja.przelicz_lancuchy()
    assert len(aplikacja.lancuchy) == 5
    assert aplikacja.obcieto_lancuchy
    aplikacja.dane = b"AAAA\x00" * 5
    aplikacja.przelicz_lancuchy()
    assert len(aplikacja.lancuchy) == 5
    assert not aplikacja.obcieto_lancuchy


def test_sf3_gui_ogranicza_liczbe_wyswietlanych_wierszy(okno, monkeypatch):
    """SF-3: pole tekstowe dostaje najwyzej MAKSYMALNIE_WYSWIETLANYCH wierszy, kopiowanie i zapis - wszystkie."""
    gui = pytest.importorskip("strings_finder_gui")
    monkeypatch.setattr(gui, "MAKSYMALNIE_WYSWIETLANYCH", 3)
    aplikacja = gui.AplikacjaStringsFinder(okno)
    aplikacja.sciezka_pliku = "test.bin"
    aplikacja.dane = b"\x00".join(b"abcd%d" % i for i in range(10))
    aplikacja.przelicz_lancuchy()
    assert len(aplikacja.wyswietlane_linie) == 10
    assert aplikacja.pole_wynikow.get("1.0", "end").count("abcd") == 3


def test_sf4_gui_skraca_dlugi_wiersz_tylko_na_ekranie(okno, monkeypatch):
    """SF-4, CWE-400: jeden ogromny lancuch nie blokuje okna; kopiowanie i zapis obejmuja calosc."""
    gui = pytest.importorskip("strings_finder_gui")
    monkeypatch.setattr(gui, "MAKSYMALNA_DLUGOSC_WIERSZA", 10)
    aplikacja = gui.AplikacjaStringsFinder(okno)
    aplikacja.sciezka_pliku = "test.bin"
    aplikacja.dane = b"B" * 100
    aplikacja.przelicz_lancuchy()
    tekst = aplikacja.pole_wynikow.get("1.0", "end")
    assert tekst.count("B") == 10
    assert "(+90)" in tekst
    assert aplikacja.wyswietlane_linie[0].endswith("B" * 100)


def test_sf6_blad_argumentu_nie_steruje_terminalem(capsys):
    """SF-6, CWE-150: niepoprawna wartosc -n/-m jest wypisywana bez znakow sterujacych."""
    for opcja in ("-n", "-m"):
        with pytest.raises(SystemExit):
            sf.main([opcja, "x\x1b]0;tytul\x07", "plik"])
        bledy = capsys.readouterr().err
        assert "\x1b" not in bledy and "\x07" not in bledy


def test_sf7_cli_nie_kopiuje_dlugiego_lancucha(tmp_path, monkeypatch):
    """SF-7, CWE-400: szczyt pamieci CLI przy jednym ogromnym lancuchu pozostaje blisko rozmiaru pliku.

    Przed poprawka lancuch byl kopiowany kilka razy (group, decode, sklejanie, kodowanie) - ok. 4x rozmiar pliku.
    """
    rozmiar = 8 * sf.MEBIBAJT
    plik = tmp_path / "dlugi.bin"
    plik.write_bytes(b"A" * rozmiar)
    with open(os.devnull, "wb") as pusty:
        monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(pusty, encoding="utf-8"))
        tracemalloc.start()
        try:
            assert sf.main([str(plik), "-m", "9", "-t", "x"]) == 0
            _, szczyt = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
    assert szczyt < 1.5 * (9 * sf.MEBIBAJT)
