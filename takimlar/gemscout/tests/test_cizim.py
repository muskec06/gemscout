"""Bindirme, MP4 ve web sayfası çıktıları (faz-3/03)."""

import json
import struct
import urllib.request

import cv2
import numpy as np

from gemscout.cizim import VideoYazici, ciz
from gemscout.web import WebSunucu, tam_jpeg


def test_ciz_kopya_uzerine_cizer():
    g = np.zeros((360, 640, 3), np.uint8)
    izler = np.array([[100, 100, 140, 130, 0.9, 1, 7], [200, 50, 210, 70, 0.8, 0, 3]])
    c = ciz(g, izler, 24.0, "TIDLExecutionProvider")
    assert g.sum() == 0 and c.sum() > 0
    assert tuple(c[100, 120]) == (255, 200, 0)  # araç kutusunun üst kenarı
    assert ciz(g, np.zeros((0, 7)), 0.0, "CPUExecutionProvider").shape == g.shape


def test_video_yazici(tmp_path):
    v = VideoYazici(tmp_path / "a.mp4", fps=10)
    for i in range(5):
        v.yaz(np.full((120, 160, 3), 40 * i, np.uint8))
    v.kapat()
    cap = cv2.VideoCapture(str(tmp_path / "a.mp4"))
    assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) == 5


def _bolumler(b: bytes) -> list[int]:
    """SOS'a kadarki JPEG bölüm türleri."""
    i, tur = 2, []
    while True:
        tur.append(b[i + 1])
        if b[i + 1] == 0xDA:
            return tur
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")


def _tablosuz(b: bytes) -> bytes:
    """Huffman tablolarını siler (C270 gibi USB kameraların yolladığı biçim)."""
    i, c = 2, b[:2]
    while b[i + 1] != 0xDA:
        n = 2 + int.from_bytes(b[i + 2:i + 4], "big")
        c += b"" if b[i + 1] == 0xC4 else b[i:i + n]
        i += n
    return c + b[i:]


def test_tam_jpeg_eksik_huffman_tablosunu_ekler():
    g = np.random.default_rng(0).integers(0, 255, (64, 96, 3), np.uint8)
    tam = cv2.imencode(".jpg", g)[1].tobytes()
    eksik = _tablosuz(tam)
    assert 0xC4 not in _bolumler(eksik) and 0xC4 in _bolumler(tam_jpeg(eksik))
    assert tam_jpeg(tam) == tam
    coz = [cv2.imdecode(np.frombuffer(b, np.uint8), 1) for b in (tam, tam_jpeg(eksik))]
    assert (coz[0] == coz[1]).all()


def test_web_sayfasi_ve_akisi():
    s = WebSunucu(port=0, adres="127.0.0.1")
    kok = f"http://127.0.0.1:{s.port}"
    try:
        with urllib.request.urlopen(kok + "/", timeout=5) as y:
            assert b"/akis" in y.read()
        hazir = cv2.imencode(".jpg", np.full((48, 64, 3), 200, np.uint8))[1]
        for jpeg, deger in ((None, 128), (hazir, 200)):  # hazır JPEG yeniden kodlanmaz
            s.guncelle(np.full((48, 64, 3), 128, np.uint8),
                       np.array([[1.04, 2, 30, 40, 0.9, 0, 7]]), {"fps": 20.0}, jpeg)
            with urllib.request.urlopen(kok + "/akis", timeout=5) as y:
                nj, nr = struct.unpack(">II", y.read(8))
                ust, resim = json.loads(y.read(nj)), y.read(nr)
            assert ust == {"fps": 20.0, "izler": [[1.0, 2.0, 30.0, 40.0, 0, 7]]}
            g = cv2.imdecode(np.frombuffer(resim, np.uint8), 1)
            assert g.shape == (48, 64, 3) and abs(int(g[20, 20, 0]) - deger) <= 1
    finally:
        s.kapat()


def test_cizici_hud_kuyruk_ve_parca():
    import numpy as np

    from gemscout.cizim import Cizici

    c = Cizici("TIDLExecutionProvider", parcalar=(2, 1), ortusme=0.2)
    g = np.zeros((720, 1280, 3), np.uint8)
    iz = np.array([[100, 100, 140, 180, 0.9, 0, 7], [600, 300, 700, 360, 0.8, 1, 8]])
    sure = {"yakalama": 2.0, "model": 30.0, "takip": 3.0, "cizim": 4.0}
    o1 = c.ciz(g, iz, 20.0, 0, 0.0, sure)
    iz[:, [0, 2]] += 10
    o2 = c.ciz(g, iz, 20.0, 1, 0.1, sure)
    assert o2.shape == g.shape and g.sum() == 0 and o1.sum() > 0
    assert len(c.gecmis[7]) == 2 and c.hizlandirici.startswith("TIDL")
    c.ciz(g, iz[1:], 20.0, 2, 0.2, sure)
    assert 7 not in c.gecmis
    ayrintili = Cizici("TIDLExecutionProvider", parcalar=(2, 1), ortusme=0.2, ayrinti=True)
    assert (ayrintili.ciz(g, iz, 20.0, 0, 0.0, sure) != o1).any()
