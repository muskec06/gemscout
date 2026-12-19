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
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

GORUNTU_UZANTILARI = {".jpg", ".jpeg", ".png", ".bmp"}


@dataclass
class Kare:
    no: int
    zaman: float  # time.perf_counter() — kare elde edildiği an
    goruntu: np.ndarray  # BGR uint8
    yakalama_ms: float  # kaynağın bu kareyi vermesi için geçen süre
    sikisik: bool = False  # goruntu henüz çözülmemiş JPEG baytlarıdır (bkz. coz)
    jpeg: np.ndarray | None = None  # kameranın verdiği JPEG baytları (web sayfası için)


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


def coz(akis: Iterator[Kare]) -> Iterator[Kare]:
    """Sıkıştırılmış (JPEG) kareleri çözer, süreyi yakalama süresine ekler; bozuk kare atlanır."""
    import cv2

    for kare in akis:
        if kare.sikisik:
            t0 = time.perf_counter()
            g = cv2.imdecode(kare.goruntu.reshape(-1), cv2.IMREAD_COLOR)
            if g is None:
                continue
            ms = (time.perf_counter() - t0) * 1000.0
            kare = replace(kare, goruntu=g, jpeg=kare.goruntu, sikisik=False,
                           yakalama_ms=kare.yakalama_ms + ms)
        yield kare


def _akis(
    tanim: str, tur: str, genislik: int, yukseklik: int, ham: bool = False
) -> Iterator[np.ndarray]:
    import cv2

    cap = _yakala(tanim, tur, genislik, yukseklik)
    try:
        if ham and int(cap.get(cv2.CAP_PROP_FOURCC)) == cv2.VideoWriter_fourcc(*"MJPG"):
            cap.set(cv2.CAP_PROP_CONVERT_RGB, 0)
        while True:
            tamam, g = cap.read()
            if not tamam:
                return
            yield g
    finally:
        cap.release()


def kareler(
    tanim: str, genislik: int = 1280, yukseklik: int = 720, en_cok: int | None = None,
    ham: bool = False,
) -> Iterator[Kare]:
    """Kaynaktaki kareleri sırayla verir; kaynak biterse ya da en_cok kareye ulaşılırsa durur.

    ham: MJPG kameranın kareleri çözülmeden verilir (Kare.sikisik); sonra coz() ile çözülür.
    """
    tur = tur_belirle(tanim)
    ham = ham and tur == "kamera"
    kaynak = (_klasor(Path(tanim)) if tur == "klasor"
              else _akis(tanim, tur, genislik, yukseklik, ham))
    no = 0
    while en_cok is None or no < en_cok:
        t0 = time.perf_counter()
        try:
            g = next(kaynak)
        except StopIteration:
            return
        t1 = time.perf_counter()
        yield Kare(no=no, zaman=t1, goruntu=g, yakalama_ms=(t1 - t0) * 1000.0,
                   sikisik=ham and (g.ndim != 3 or g.shape[2] != 3))
        no += 1
