import os
import subprocess
import sys

import pytest

import strings_finder as sf

SKRYPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "strings_finder.py")


def test_znajduje_lancuchy_z_przesunieciem():
    dane = b"\x00\x01flag{abc}\xff\xfeok\x00HELLO"
    assert sf.znajdz_lancuchy(dane) == [(2, "flag{abc}"), (16, "HELLO")]


def test_minimalna_dlugosc_i_tabulator():
    dane = b"ab\x00a\tbc\x00"
    assert sf.znajdz_lancuchy(dane, 2) == [(0, "ab"), (3, "a\tbc")]
    assert sf.znajdz_lancuchy(dane, 5) == []


def test_lancuch_na_koncu_i_pusty_plik():
    assert sf.znajdz_lancuchy(b"\x00abcd") == [(1, "abcd")]
    assert sf.znajdz_lancuchy(b"") == []


def test_bajty_spoza_ascii_przerywaja_lancuch():
    assert sf.znajdz_lancuchy("zażółć".encode()) == []
    assert sf.znajdz_lancuchy(b"abcd\x7fefgh") == [(0, "abcd"), (5, "efgh")]


def test_niepoprawna_minimalna_dlugosc():
    with pytest.raises(ValueError):
        sf.znajdz_lancuchy(b"abcd", 0)


@pytest.mark.parametrize(("fmt", "oczekiwane"), [(None, "abc"), ("d", "     16 abc"), ("o", "     20 abc"),
                                                 ("x", "     10 abc")])
def test_formatuj_lancuch(fmt, oczekiwane):
    assert sf.formatuj_lancuch(16, "abc", fmt) == oczekiwane


def test_bezpieczny_tekst_usuwa_sekwencje_escape():
    zlosliwa = "a\x1b]0;pwned\x07b\nc\u202ed.txt"
    wynik = sf.bezpieczny_tekst(zlosliwa)
    assert wynik == "a\\x1b]0;pwned\\x07b\\x0ac\\u202ed.txt"
    assert all(znak.isprintable() for znak in wynik)
    assert sf.bezpieczny_tekst("zażółć gęślą.bin") == "zażółć gęślą.bin"


def test_wczytaj_plik_odrzuca_katalog(tmp_path):
    with pytest.raises(sf.NieZwyklyPlik):
        sf.wczytaj_plik(str(tmp_path))


@pytest.mark.skipif(sys.platform == "win32", reason="brak /dev/zero")
def test_wczytaj_plik_odrzuca_urzadzenie():
    with pytest.raises(sf.NieZwyklyPlik):
        sf.wczytaj_plik("/dev/zero")


def test_wczytaj_plik_limit_rozmiaru(tmp_path):
    plik = tmp_path / "duzy.bin"
    plik.write_bytes(b"A" * 101)
    with pytest.raises(sf.PlikZbytDuzy):
        sf.wczytaj_plik(str(plik), limit=100)
    assert sf.wczytaj_plik(str(plik), limit=101) == b"A" * 101
    assert sf.wczytaj_plik(str(plik), limit=None) == b"A" * 101


def test_wczytaj_plik_nie_zmienia_konca_linii(tmp_path):
    plik = tmp_path / "crlf.bin"
    plik.write_bytes(b"abcd\r\nefgh\r\n")
    assert sf.wczytaj_plik(str(plik)) == b"abcd\r\nefgh\r\n"


def test_main_wypisuje_wyniki(tmp_path, capsys):
    plik = tmp_path / "f.bin"
    plik.write_bytes(b"\x00\x00picoCTF{test}\x00")
    assert sf.main([str(plik), "-t", "x"]) == 0
    assert capsys.readouterr().out == "      2 picoCTF{test}\n"


def test_main_bledy_nie_przerywaja_kolejnych_plikow(tmp_path, capsys):
    plik = tmp_path / "ok.bin"
    plik.write_bytes(b"dobry")
    assert sf.main([str(tmp_path / "brak"), str(tmp_path), str(plik), "-f"]) == 1
    wynik = capsys.readouterr()
    assert wynik.out == f"{plik}: dobry\n"
    assert wynik.err.count("strings_finder:") == 2


def test_main_limit_rozmiaru(tmp_path, capsys):
    plik = tmp_path / "duzy.bin"
    plik.write_bytes(b"A" * (sf.MEBIBAJT + 1))
    assert sf.main([str(plik), "-m", "1"]) == 1
    assert "-m" in capsys.readouterr().err
    assert sf.main([str(plik), "-m", "0", "-n", "100"]) == 0


@pytest.mark.skipif(sys.platform == "win32", reason="nazwy plikow z ESC niedozwolone w Windows")
def test_main_oczyszcza_nazwe_pliku(tmp_path, capsys):
    plik = tmp_path / "x\x1b]0;tytul\x07.bin"
    plik.write_bytes(b"sekret")
    assert sf.main([str(plik), "-f"]) == 0
    wyjscie = capsys.readouterr().out
    assert "\x1b" not in wyjscie and "\x07" not in wyjscie
    assert "\\x1b]0;tytul\\x07.bin: sekret" in wyjscie


def test_wersja(capsys):
    with pytest.raises(SystemExit):
        sf.main(["--version"])
    assert sf.WERSJA in capsys.readouterr().out


@pytest.mark.skipif(sys.platform == "win32", reason="test potoku dla systemow POSIX")
def test_zamkniety_potok_bez_tracebacku(tmp_path):
    plik = tmp_path / "duzo.bin"
    plik.write_bytes(b"lancuch\x00" * 200_000)
    proces = subprocess.Popen([sys.executable, SKRYPT, str(plik)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    proces.stdout.read(10)
    proces.stdout.close()
    _, bledy = proces.communicate(timeout=30)
    assert b"Traceback" not in bledy


@pytest.mark.parametrize("nazwa", ["strings_finder.py", "strings_finder_gui.py"])
def test_kazdy_plik_dziala_samodzielnie(tmp_path, nazwa):
    """Skopiowany sam jeden plik (bez drugiego i bez assets/) musi sie zaimportowac i uruchomic."""
    import shutil

    shutil.copy(os.path.join(os.path.dirname(SKRYPT), nazwa), tmp_path)
    modul = nazwa[:-3]
    kod = f"import sys; sys.path.insert(0, {str(tmp_path)!r}); import {modul}; print({modul}.__file__)"
    wynik = subprocess.run([sys.executable, "-I", "-c", kod], cwd=tmp_path, capture_output=True, text=True)
    if wynik.returncode and "No module named 'tkinter'" in wynik.stderr:
        pytest.skip("brak tkinter")
    assert wynik.returncode == 0, wynik.stderr
    assert str(tmp_path) in wynik.stdout
