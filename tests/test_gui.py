import pytest

tk = pytest.importorskip("tkinter")
gui = pytest.importorskip("strings_finder_gui")


@pytest.fixture
def okno():
    try:
        okno = tk.Tk()
    except tk.TclError:
        pytest.skip("brak ekranu dla Tk")
    okno.withdraw()
    yield okno
    okno.destroy()


def test_formatuj_rozmiar():
    assert gui.formatuj_rozmiar(10) == "10 B"
    assert gui.formatuj_rozmiar(2048) == "2.0 KB"
    assert gui.formatuj_rozmiar(5 * 1024 ** 3) == "5.0 GB"


def test_podziel_na_trafienia():
    assert gui.AplikacjaStringsFinder.podziel_na_trafienia("xFLAG{y}", "flag{") == [
        "x", "", "FLAG{", "trafienie", "y}", ""]


@pytest.mark.parametrize("zawartosc", [None, b"", b"to nie jest PNG", b"\x89PNG\r\n\x1a\n" + b"\x00" * 20])
def test_uszkodzona_lub_brakujaca_ikona_nie_wysypuje_programu(okno, tmp_path, monkeypatch, zawartosc):
    sciezka = tmp_path / "ikona.png"
    if zawartosc is not None:
        sciezka.write_bytes(zawartosc)
    monkeypatch.setattr(gui, "SCIEZKA_IKONY", str(sciezka))
    aplikacja = gui.AplikacjaStringsFinder(okno)
    assert aplikacja.ikona is None


def test_prawdziwa_ikona_wczytuje_sie(okno):
    aplikacja = gui.AplikacjaStringsFinder(okno)
    assert aplikacja.ikona is not None


def test_obciecie_dlugiej_listy_wynikow(okno, monkeypatch):
    monkeypatch.setattr(gui, "MAKSYMALNIE_WYSWIETLANYCH", 3)
    aplikacja = gui.AplikacjaStringsFinder(okno)
    aplikacja.sciezka_pliku = "test.bin"
    aplikacja.dane = b"\x00".join(b"abcd%d" % i for i in range(10))
    aplikacja.przelicz_lancuchy()
    assert len(aplikacja.wyswietlane_linie) == 10
    tekst = aplikacja.pole_wynikow.get("1.0", "end")
    assert tekst.count("abcd") == 3


def test_rdzen_zgodny_z_wersja_terminalowa(tmp_path):
    import strings_finder as cli

    assert gui.WERSJA_RDZENIA == cli.WERSJA
    assert gui.MINIMALNA_DLUGOSC == cli.MINIMALNA_DLUGOSC
    dane = bytes(range(256)) * 50 + b"\x00flag{abc}\tdef\x00ab\r\nxyz1\x7f"
    for dlugosc in (1, 2, 4, 8, 100):
        assert gui.znajdz_lancuchy(dane, dlugosc) == cli.znajdz_lancuchy(dane, dlugosc)

    plik = tmp_path / "p.bin"
    plik.write_bytes(dane)
    assert gui.wczytaj_plik(str(plik), 10**6) == cli.wczytaj_plik(str(plik), 10**6)
    with pytest.raises(gui.PlikZbytDuzy):
        gui.wczytaj_plik(str(plik), 10)
    with pytest.raises(gui.NieZwyklyPlik):
        gui.wczytaj_plik(str(tmp_path), 10**6)
