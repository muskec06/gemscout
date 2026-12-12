"""Görüntü bindirmesi (HUD) ve çıktılar: MP4 dosyası; MJPEG yayını (faz-3/03).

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
    """Tek karelik basit bindirme (geriye uyum); canlı hat Cizici kullanır."""
    return Cizici(saglayici).ciz(goruntu, izler, fps)


def _panel(g: np.ndarray, x0: int, y0: int, x1: int, y1: int, saydamlik: float = 0.55) -> None:
    """Yarı saydam koyu dikdörtgen (yerinde)."""
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, g.shape[1]), min(y1, g.shape[0])
    if x1 > x0 and y1 > y0:
        bolge = g[y0:y1, x0:x1]
        bolge[:] = (bolge * (1 - saydamlik)).astype(np.uint8)


class Cizici:
    """Demo/izleme bindirmesi (HUD).

    - Sol üst: sistem (kart, hızlandırıcı), model ve tarama bilgisi, FPS ve gecikme.
    - Sağ üst: sınıf başına sayı, etkin iz sayısı, kare no ve geçen süre.
    - Parça sınırları (2×1 taramanın nereden bölündüğü) ince kesikli çizgiyle.
    - Kutular: araç ince, insan kalın + iz no (arama-kurtarmada öncelikli sınıf);
      her izin son konumları kuyruk çizgisi olarak.
    - Sol alt: kare başına süre dağılımı çubuğu (yakalama/model/takip/çizim).
    Yazılar ASCII'dir (OpenCV Hershey yazı tipi Türkçe harf çizemez).
    """

    SURE_RENKLERI = {"yakalama": (160, 160, 160), "model": (80, 200, 80),
                     "takip": (220, 160, 40), "cizim": (200, 80, 200)}

    def __init__(self, saglayici: str, model: str = "YOLOX-tiny-lite", girdi: int = 416,
                 parcalar: tuple[int, int] = (1, 1), ortusme: float = 0.05, kuyruk: int = 20):
        self.hizlandirici = ("TIDL  C7x/MMA" if saglayici.startswith("TIDL")
                             else "CPU (TIDL yok)")
        self.model, self.girdi = model, girdi
        self.parcalar, self.ortusme, self.kuyruk = parcalar, ortusme, kuyruk
        self.gecmis: dict[int, list[tuple[int, int]]] = {}
        self.baslangic: float | None = None

    def _yaz(self, g, metin, xy, olcek, renk=(255, 255, 255), kalin=1):
        import cv2

        cv2.putText(g, metin, xy, cv2.FONT_HERSHEY_SIMPLEX, olcek, renk, kalin, cv2.LINE_AA)

    def ciz(self, goruntu: np.ndarray, izler: np.ndarray, fps: float, kare_no: int = 0,
            zaman: float | None = None, sureler: dict[str, float] | None = None) -> np.ndarray:
        """izler (m, 7): x1, y1, x2, y2, skor, sınıf, iz_no. Girdi değişmez; kopya döner."""
        import cv2

        from .tespit import parca_kutulari

        g = goruntu.copy()
        H, W = g.shape[:2]
        o = H / 720.0  # ölçek: 720p'de 1
        ince, kalin = max(1, round(1.2 * o)), max(2, round(2.4 * o))

        # Parça sınırları (kesikli dikey/yatay çizgiler)
        if self.parcalar != (1, 1):
            for x0, y0, x1, y1 in parca_kutulari(g.shape, self.parcalar, self.ortusme):
                for x in (x0, x1 - 1):
                    if 0 < x < W - 1:
                        for y in range(y0, y1, round(16 * o)):
                            cv2.line(g, (x, y), (x, min(y + round(8 * o), y1)),
                                     (200, 200, 200), ince)

        # Kuyruklar ve kutular
        gorulen = set()
        for x1, y1, x2, y2, skor, c, no in izler:
            no, c = int(no), int(c)
            gorulen.add(no)
            renk = RENKLER.get(c, (255, 255, 255))
            merkez = (int((x1 + x2) / 2), int((y1 + y2) / 2))
            iz = self.gecmis.setdefault(no, [])
            iz.append(merkez)
            del iz[:-self.kuyruk]
            if len(iz) > 1:
                cv2.polylines(g, [np.array(iz, np.int32)], False, renk, ince, cv2.LINE_AA)
            p1, p2 = (int(x1), int(y1)), (int(x2), int(y2))
            if c == 0:  # insan: kalın kutu + etiket
                cv2.rectangle(g, p1, p2, renk, kalin)
                etiket = f"#{no} INSAN {skor:.2f}"
                (tw, th), _ = cv2.getTextSize(etiket, cv2.FONT_HERSHEY_SIMPLEX, 0.45 * o, ince)
                ty = max(p1[1] - 4, th + 4)
                cv2.rectangle(g, (p1[0], ty - th - 4), (p1[0] + tw + 4, ty + 2), renk, -1)
                self._yaz(g, etiket, (p1[0] + 2, ty - 1), 0.45 * o, (0, 0, 0), ince)
            else:
                cv2.rectangle(g, p1, p2, renk, ince)
                self._yaz(g, str(no), (p1[0], max(p1[1] - 3, 10)), 0.38 * o, renk, ince)
        for no in list(self.gecmis):  # bu karede görünmeyen izlerin kuyruğu silinir
            if no not in gorulen:
                del self.gecmis[no]

        # Sol üst panel
        satir = round(24 * o)
        bu = (sureler or {})
        model_ms = bu.get("model", 0.0)
        toplam_ms = sum(bu.values())
        satirlar = [
            ("GEMSCOUT  |  T3 Gemstone O1  |  " + self.hizlandirici, 0.6, (255, 255, 255)),
            (f"{self.model} {self.girdi}x{self.girdi}  |  tarama "
             f"{self.parcalar[0]}x{self.parcalar[1]}  |  cevrimdisi", 0.5, (200, 200, 200)),
            (f"{fps:5.1f} FPS   model {model_ms:5.1f} ms   kare {toplam_ms:5.1f} ms",
             0.6, (120, 255, 120)),
        ]
        _panel(g, 0, 0, round(560 * o), round(14 * o) + satir * len(satirlar))
        for k, (metin, olc, renk) in enumerate(satirlar):
            self._yaz(g, metin, (round(10 * o), round(26 * o) + k * satir), olc * o, renk, ince)

        # Sağ üst panel
        sayi = {c: int(np.sum(izler[:, 5] == c)) if len(izler) else 0 for c in SINIF_ADLARI}
        if zaman is not None and self.baslangic is None:
            self.baslangic = zaman
        gecen = 0.0 if zaman is None or self.baslangic is None else zaman - self.baslangic
        sag = [(f"INSAN {sayi[0]:3d}", RENKLER[0]), (f"ARAC  {sayi[1]:3d}", RENKLER[1]),
               (f"IZ {len(izler):3d}  kare {kare_no:05d}  {int(gecen // 60):02d}:"
                f"{gecen % 60:04.1f}", (220, 220, 220))]
        pw = round(330 * o)
        _panel(g, W - pw, 0, W, round(14 * o) + satir * len(sag))
        for k, (metin, renk) in enumerate(sag):
            self._yaz(g, metin, (W - pw + round(10 * o), round(26 * o) + k * satir),
                      0.6 * o, renk, ince)

        # Sol alt: süre dağılımı çubuğu
        if toplam_ms > 0:
            bw, bh = round(360 * o), round(10 * o)
            x, y = round(10 * o), H - round(30 * o)
            _panel(g, 0, y - round(22 * o), bw + round(20 * o), H)
            for ad in ("yakalama", "model", "takip", "cizim"):
                v = bu.get(ad, 0.0)
                gen = int(bw * v / toplam_ms)
                cv2.rectangle(g, (x, y), (x + gen, y + bh), self.SURE_RENKLERI[ad], -1)
                x += gen
            aciklama = "  ".join(f"{a[:3]} {bu.get(a, 0.0):.0f}" for a in
                                 ("yakalama", "model", "takip", "cizim"))
            self._yaz(g, aciklama + " ms", (round(10 * o), y - round(6 * o)), 0.42 * o,
                      (230, 230, 230), ince)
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
