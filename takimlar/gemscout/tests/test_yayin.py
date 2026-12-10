"""UDP-JSON sonuç akışı (faz-3/04)."""

import json
import socket

import numpy as np

from gemscout.yayin import EN_COK_IZ, UdpYayin, mesaj


def test_mesaj_bicimi_ve_sinir():
    izler = np.array([[1, 2, 3, 4, 0.91234, 1, 5]] * (EN_COK_IZ + 5))
    d = json.loads(mesaj(7, 1.5, izler, (720, 1280, 3), "CPUExecutionProvider"))
    assert d["kare"] == 7 and d["genislik"] == 1280 and d["yukseklik"] == 720
    assert len(d["izler"]) == EN_COK_IZ
    assert d["izler"][0] == {"no": 5, "sinif": "arac", "kutu": [1.0, 2.0, 3.0, 4.0], "skor": 0.912}


def test_udp_gonderim():
    alici = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    alici.bind(("127.0.0.1", 0))
    alici.settimeout(5)
    y = UdpYayin(f"127.0.0.1:{alici.getsockname()[1]}")
    try:
        y.gonder(mesaj(0, 0.0, np.zeros((0, 7)), (10, 20, 3), "x"))
        assert json.loads(alici.recv(65535))["izler"] == []
    finally:
        y.kapat()
        alici.close()
