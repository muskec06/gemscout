"""Kare kaynakları: USB/MIPI kamera, video dosyası, görüntü klasörü (faz-3/01).

Hepsi aynı arayüzü verir: `kareler(tanim)` → Kare üreteci. Tanım biçimleri:
  0, 1, /dev/video0      USB UVC kamera (OpenCV V4L2; 1280×720 MJPG istenir)
  gst:<boru hattı>       GStreamer boru hattı (MIPI CSI; sonu appsink olmalı)
  <klasör>               içindeki .jpg/.png dosyaları ada göre sıralı
  <dosya>                video dosyası (mp4, avi, mkv ...)
"""

from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np

GORUNTU_UZANTILARI = {".jpg", ".jpeg", ".png", ".bmp"}


@dataclass
class Kare:
    no: int
    zaman: float  # time.perf_counter() — kare elde edildiği an
    goruntu: np.ndarray  # BGR uint8
    yakalama_ms: float  # kaynağın bu kareyi vermesi için geçen süre


def tur_belirle(tanim: str) -> str:
    if tanim.startswith("gst:"):
        return "gstreamer"
    if tanim.isdigit() or tanim.startswith("/dev/video"):
        return "kamera"
    if Path(tanim).is_dir():
        return "klasor"
    return "video"


def _klasor(dizin: Path) -> Iterator[np.ndarray]:
    import cv2

    for yol in sorted(p for p in dizin.iterdir() if p.suffix.lower() in GORUNTU_UZANTILARI):
        g = cv2.imread(str(yol), cv2.IMREAD_COLOR)
        if g is not None:
            yield g


def _yakala(tanim: str, tur: str, genislik: int, yukseklik: int):
    import cv2

    if tur == "gstreamer":
        cap = cv2.VideoCapture(tanim[4:], cv2.CAP_GSTREAMER)
    elif tur == "kamera":
        cap = cv2.VideoCapture(int(tanim) if tanim.isdigit() else tanim, cv2.CAP_V4L2)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, genislik)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, yukseklik)
        # Eski kare birikmesin diye en az tampon; 1 olursa sürücü her ikinci kareyi atar
        # (kartta C270 ölçümü: 1 tampon 14.9, 2 tampon 29.8 FPS; K-043).
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
    else:
        cap = cv2.VideoCapture(tanim)
    if not cap.isOpened():
        raise RuntimeError(f"kaynak açılamadı: {tanim}")
    return cap


def _akis(tanim: str, tur: str, genislik: int, yukseklik: int) -> Iterator[np.ndarray]:
    cap = _yakala(tanim, tur, genislik, yukseklik)
    try:
        while True:
            tamam, g = cap.read()
            if not tamam:
                return
            yield g
    finally:
        cap.release()


def kareler(
    tanim: str, genislik: int = 1280, yukseklik: int = 720, en_cok: int | None = None
) -> Iterator[Kare]:
    """Kaynaktaki kareleri sırayla verir; kaynak biterse ya da en_cok kareye ulaşılırsa durur."""
    tur = tur_belirle(tanim)
    kaynak = _klasor(Path(tanim)) if tur == "klasor" else _akis(tanim, tur, genislik, yukseklik)
    no = 0
    while en_cok is None or no < en_cok:
        t0 = time.perf_counter()
        try:
            g = next(kaynak)
        except StopIteration:
            return
        t1 = time.perf_counter()
        yield Kare(no=no, zaman=t1, goruntu=g, yakalama_ms=(t1 - t0) * 1000.0)
        no += 1
