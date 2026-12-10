"""Bindirme, MP4 ve MJPEG çıktıları (faz-3/03)."""

import urllib.request

import cv2
import numpy as np

from gemscout.cizim import MjpegSunucu, VideoYazici, ciz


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


def test_mjpeg_yayini():
    s = MjpegSunucu(port=0, adres="127.0.0.1")
    try:
        s.guncelle(np.full((48, 64, 3), 128, np.uint8))
        with urllib.request.urlopen(f"http://127.0.0.1:{s.port}/", timeout=5) as y:
            assert y.headers["Content-Type"].startswith("multipart/x-mixed-replace")
            parca = y.read(300)
        assert b"--kare" in parca and b"\xff\xd8" in parca  # JPEG başlangıcı
    finally:
        s.kapat()
