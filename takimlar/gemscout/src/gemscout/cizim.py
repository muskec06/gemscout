"""Görüntü bindirmesi ve çıktılar: kutu + iz no + FPS; MP4 dosyası; MJPEG yayını (faz-3/03).

MJPEG yayını yalnız sonuç görüntüsünü yerel ağa verir (izleme/demo); çıkarım kartta kalır.
Ekran (HDMI) penceresi için OpenCV'nin GUI desteği gerekir; pip'teki headless sürümde yoktur,
bu yüzden ekran çıktısı olarak MJPEG'i bir tarayıcıda açmak önerilir.
"""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

SINIF_ADLARI = {0: "insan", 1: "arac"}
RENKLER = {0: (0, 140, 255), 1: (255, 200, 0)}  # BGR: insan turuncu, araç camgöbeği


def ciz(goruntu: np.ndarray, izler: np.ndarray, fps: float, saglayici: str) -> np.ndarray:
    """izler (m, 7): x1, y1, x2, y2, skor, sınıf, iz_no. Girdi değişmez; kopya döner."""
    import cv2

    g = goruntu.copy()
    kalinlik = max(1, round(g.shape[0] / 480))
    yazi = 0.4 * kalinlik
    for x1, y1, x2, y2, _skor, c, no in izler:
        renk = RENKLER.get(int(c), (255, 255, 255))
        p1, p2 = (int(x1), int(y1)), (int(x2), int(y2))
        cv2.rectangle(g, p1, p2, renk, kalinlik)
        cv2.putText(g, f"{int(no)}", (p1[0], max(p1[1] - 3, 10)), cv2.FONT_HERSHEY_SIMPLEX,
                    yazi, renk, kalinlik, cv2.LINE_AA)
    sayilar = {c: int(np.sum(izler[:, 5] == c)) for c in SINIF_ADLARI} if len(izler) else {}
    hiz = "TIDL" if saglayici.startswith("TIDL") else "CPU"
    metin = (f"gemscout | {hiz} | {fps:.1f} FPS | insan {sayilar.get(0, 0)} "
             f"| arac {sayilar.get(1, 0)}")
    (w, h), _ = cv2.getTextSize(metin, cv2.FONT_HERSHEY_SIMPLEX, yazi * 1.5, kalinlik)
    cv2.rectangle(g, (0, 0), (w + 12, h + 14), (0, 0, 0), -1)
    cv2.putText(g, metin, (6, h + 6), cv2.FONT_HERSHEY_SIMPLEX, yazi * 1.5, (255, 255, 255),
                kalinlik, cv2.LINE_AA)
    return g


class VideoYazici:
    """İlk karede boyutu öğrenip MP4 (mp4v) yazar."""

    def __init__(self, yol: Path, fps: float = 15.0):
        self.yol, self.fps, self._yaz = Path(yol), fps, None

    def yaz(self, g: np.ndarray) -> None:
        import cv2

        if self._yaz is None:
            self.yol.parent.mkdir(parents=True, exist_ok=True)
            self._yaz = cv2.VideoWriter(str(self.yol), cv2.VideoWriter_fourcc(*"mp4v"), self.fps,
                                        (g.shape[1], g.shape[0]))
        self._yaz.write(g)

    def kapat(self) -> None:
        if self._yaz is not None:
            self._yaz.release()


class MjpegSunucu:
    """http://<kart>:<port>/ adresinde son kareyi multipart MJPEG olarak yayınlar."""

    def __init__(self, port: int = 8080, adres: str = "0.0.0.0", kalite: int = 80):
        self.kalite = kalite
        self._jpeg: bytes | None = None
        self._kosul = threading.Condition()
        self._calisiyor = True
        sunucu = self

        class Isleyici(BaseHTTPRequestHandler):
            def log_message(self, *_):  # konsolu doldurmasın
                pass

            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=kare")
                self.end_headers()
                son = None
                try:
                    while sunucu._calisiyor:
                        with sunucu._kosul:
                            sunucu._kosul.wait_for(
                                lambda s=son: sunucu._jpeg is not s or not sunucu._calisiyor, 1.0)
                            jpeg = sunucu._jpeg
                        if jpeg is None or jpeg is son:
                            continue
                        son = jpeg
                        self.wfile.write(b"--kare\r\nContent-Type: image/jpeg\r\n"
                                         + f"Content-Length: {len(jpeg)}\r\n\r\n".encode()
                                         + jpeg + b"\r\n")
                except (BrokenPipeError, ConnectionResetError):
                    pass

        self._http = ThreadingHTTPServer((adres, port), Isleyici)
        self._http.daemon_threads = True
        self.port = self._http.server_address[1]
        self._is = threading.Thread(target=self._http.serve_forever, daemon=True)
        self._is.start()

    def guncelle(self, g: np.ndarray) -> None:
        import cv2

        tamam, buf = cv2.imencode(".jpg", g, [cv2.IMWRITE_JPEG_QUALITY, self.kalite])
        if tamam:
            with self._kosul:
                self._jpeg = buf.tobytes()
                self._kosul.notify_all()

    def kapat(self) -> None:
        self._calisiyor = False
        with self._kosul:
            self._kosul.notify_all()
        self._http.shutdown()
        self._http.server_close()
