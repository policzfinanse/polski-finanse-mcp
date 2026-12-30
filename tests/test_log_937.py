"""Zlecenie 937: serwer HTTP nie wypisuje adresu IP, parametrów ani treści od klienta."""
import socket
import threading
from http.client import HTTPConnection

import pytest

from finanse_pl_mcp.http_serwer import Obsluga, Serwer

SLADY = ("127.0.0.1", "kowalski", "44051401458", "12345", "eyJ")


@pytest.fixture()
def port():
    srv = Serwer(("127.0.0.1", 0), Obsluga)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


@pytest.mark.parametrize("metoda,sciezka,cialo", [
    ("GET", "/zdrowie?email=jan.kowalski", None), ("GET", "/jan.kowalski/44051401458", None), ("GET", "/openapi.json", None), ("POST", "/mcp?t=eyJhbGci", '{"jan.kowalski'),
    ("POST", "/narzedzia/kowalski", '{"kwota": 12345}'), ("POST", "/narzedzia/ile_na_reke", '{"pesel": "44051401458"}'), ("PUT", "/kowalski", None), ("KOWALSKI", "/mcp", None),
])
def test_log_bez_danych(port, capfd, metoda, sciezka, cialo):
    p = HTTPConnection("127.0.0.1", port, timeout=20)
    p.request(metoda, sciezka, cialo)
    p.getresponse().read()
    p.close()
    log = "".join(capfd.readouterr())
    assert not [s for s in SLADY if s in log or s.upper() in log], log


def test_zepsute_zadanie(port, capfd):
    with socket.create_connection(("127.0.0.1", port), 20) as g:
        g.sendall(b"jan.kowalski 44051401458 to nie jest HTTP\r\n\r\n")
        g.recv(4000)
    assert not [s for s in SLADY if s in "".join(capfd.readouterr())]


def test_blad_w_srodku_zadania(port, capfd):
    """klient rozłącza się w połowie: ślad błędu Pythona zawiera adres klienta, więc go nie ma"""
    with socket.create_connection(("127.0.0.1", port), 20) as g:
        g.sendall(b"POST /mcp HTTP/1.1\r\nContent-Length: 9\r\n\r\n\xff\xfekowals")
        g.shutdown(socket.SHUT_WR)
        g.recv(4000)
    assert not [s for s in SLADY if s in "".join(capfd.readouterr())]
