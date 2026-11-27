import pytest


@pytest.fixture
def okno():
    tk = pytest.importorskip("tkinter")
    if tk.TkVersion < 8.6:
        pytest.skip("program wymaga Tk 8.6 lub nowszego")
    try:
        okno = tk.Tk()
    except tk.TclError:
        pytest.skip("brak ekranu dla Tk")
    okno.withdraw()
    yield okno
    okno.destroy()
