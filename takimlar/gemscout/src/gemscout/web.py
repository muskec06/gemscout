"""Web izleme sayfası: kart görüntüyü ve kutuları yollar, çizimi tarayıcı yapar (K-045).

Kamera kareleri zaten JPEG'dir; yeniden kodlanmadan iletilir. Böylece kartta çizim ve kodlama
yükü olmaz. Çıkarım ve takip tamamen kartta kalır; tarayıcı yalnız gösterir.

`/` sayfayı, `/akis` ikili akışı verir. Akışta her kare: JSON uzunluğu ve JPEG uzunluğu (uint32,
büyük uçlu), JSON, JPEG. Yavaş izleyici kare atlar, tespit hattını bekletmez.
"""

from __future__ import annotations

import json
import socket
import struct
import threading
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

SAYFA = Path(__file__).with_name("izle.html")


@lru_cache(maxsize=1)
def _huffman_tablolari() -> bytes:
    """Standart JPEG Huffman tabloları (DHT bölümleri), OpenCV'nin kodladığı bir kareden."""
    import cv2

    b = cv2.imencode(".jpg", np.zeros((8, 8, 3), np.uint8))[1].tobytes()
    tablolar, i = b"", 2
    while b[i + 1] != 0xDA:
        n = 2 + int.from_bytes(b[i + 2:i + 4], "big")
        if b[i + 1] == 0xC4:
            tablolar += b[i:i + n]
        i += n
    return tablolar


def tam_jpeg(b: bytes) -> bytes:
    """USB kameralar Huffman tablolarını yollamayabilir (C270); tarayıcı için eklenir."""
    i = 2
    while i + 4 <= len(b) and b[i] == 0xFF:
        if b[i + 1] == 0xC4:
            return b
        if b[i + 1] == 0xDA:
            return b[:i] + _huffman_tablolari() + b[i:]
        i += 2 + int.from_bytes(b[i + 2:i + 4], "big")
    return b


class WebSunucu:
    """http://<kart>:<port>/ izleme sayfası. guncelle() son kareyi değiştirir, beklemez."""

    def __init__(self, port: int = 8080, adres: str = "0.0.0.0", kalite: int = 80):
        self.kalite = kalite
        self._paket: bytes | None = None
        self._kosul = threading.Condition()
        self._calisiyor = True
        sunucu = self

        class Isleyici(BaseHTTPRequestHandler):
            def log_message(self, *_):  # konsolu doldurmasın
                pass

            def do_GET(self):
                if self.path == "/akis":
                    self._akis()
                elif self.path == "/":
                    govde = SAYFA.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(govde)))
                    self.end_headers()
                    self.wfile.write(govde)
                else:
                    self.send_error(404)

            def _akis(self):
                # Küçük gönderim tamponu: yavaş ağda eski kare birikmez, gecikme büyümez.
                self.connection.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 256 * 1024)
                self.connection.settimeout(10)
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                son = None
                try:
                    while sunucu._calisiyor:
                        with sunucu._kosul:
                            sunucu._kosul.wait_for(
                                lambda s=son: sunucu._paket is not s or not sunucu._calisiyor, 1.0)
                            paket = sunucu._paket
                        if paket is None or paket is son:
                            continue
                        son = paket
                        self.wfile.write(paket)
                except OSError:  # izleyici ayrıldı ya da ağ koptu
                    pass

        self._http = ThreadingHTTPServer((adres, port), Isleyici)
        self._http.daemon_threads = True
        self.port = self._http.server_address[1]
        self._is = threading.Thread(target=self._http.serve_forever, daemon=True)
        self._is.start()

    def guncelle(self, goruntu: np.ndarray, izler: np.ndarray, bilgi: dict,
                 jpeg: np.ndarray | None = None) -> None:
        """izler (m, 7): x1, y1, x2, y2, skor, sınıf, iz_no. jpeg: karenin hazır JPEG baytları;
        yoksa (video, klasör) burada kodlanır."""
        import cv2

        if jpeg is None:
            tamam, jpeg = cv2.imencode(".jpg", goruntu, [cv2.IMWRITE_JPEG_QUALITY, self.kalite])
            if not tamam:
                return
        resim = tam_jpeg(jpeg.tobytes())
        ust = json.dumps({**bilgi, "izler": [
            [*(round(float(v), 1) for v in r[:4]), int(r[5]), int(r[6])] for r in izler]}).encode()
        with self._kosul:
            self._paket = struct.pack(">II", len(ust), len(resim)) + ust + resim
            self._kosul.notify_all()

    def kapat(self) -> None:
        self._calisiyor = False
        with self._kosul:
            self._kosul.notify_all()
        self._http.shutdown()
        self._http.server_close()
