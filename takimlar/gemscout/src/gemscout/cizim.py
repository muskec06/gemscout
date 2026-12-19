"""Görüntü bindirmesi (HUD), MP4 dosyası ve HDMI ekran penceresi (faz-3/03).

Ekran için OpenCV'nin GUI desteği gerekir: kartın sistem OpenCV'sinde (python3-opencv) vardır,
pip'teki headless sürümde ve masaüstüsüz imajda yoktur; orada web sayfası (web.py) kullanılır.
"""

from __future__ import annotations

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
        import cv2

        g[y0:y1, x0:x1] = cv2.convertScaleAbs(g[y0:y1, x0:x1], alpha=1 - saydamlik)


class Cizici:
    """Demo/izleme bindirmesi (HUD).

    Varsayılan: üstte tek şerit (kart, hızlandırıcı, FPS, model süresi, insan/araç sayısı, geçen
    süre), kutular, iz no ve kısa kuyruk (K-045; web sayfası izle.html aynı düzeni çizer).

    ayrinti=True (geliştirme):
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
                 parcalar: tuple[int, int] = (1, 1), ortusme: float = 0.05,
                 kuyruk: int | None = None, ayrinti: bool = False):
        self.hizlandirici = ("TIDL C7x/MMA" if saglayici.startswith("TIDL")
                             else "CPU (TIDL yok)")
        self.model, self.girdi = model, girdi
        self.parcalar, self.ortusme, self.ayrinti = parcalar, ortusme, ayrinti
        self.kuyruk = kuyruk if kuyruk is not None else (20 if ayrinti else 8)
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
        if self.ayrinti and self.parcalar != (1, 1):
            for x0, y0, x1, y1 in parca_kutulari(g.shape, self.parcalar, self.ortusme):
                for x in (x0, x1 - 1):
                    if 0 < x < W - 1:
                        for y in range(y0, y1, round(16 * o)):
                            cv2.line(g, (x, y), (x, min(y + round(8 * o), y1)),
                                     (200, 200, 200), ince)

        # Kuyruklar ve kutular
        serit = 0 if self.ayrinti else round(44 * o)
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
                etiket = f"#{no} INSAN {skor:.2f}" if self.ayrinti else f"INSAN #{no}"
                (tw, th), _ = cv2.getTextSize(etiket, cv2.FONT_HERSHEY_SIMPLEX, 0.45 * o, ince)
                tx, ty = max(min(p1[0], W - tw - 4), 0), max(p1[1] - 4, serit + th + 6)
                cv2.rectangle(g, (tx, ty - th - 4), (tx + tw + 4, ty + 2), renk, -1)
                self._yaz(g, etiket, (tx + 2, ty - 1), 0.45 * o, (0, 0, 0), ince)
            else:
                cv2.rectangle(g, p1, p2, renk, ince)
                ty = max(p1[1] - 3, serit + round(10 * o))
                self._yaz(g, f"#{no}", (p1[0], ty), 0.38 * o, renk, ince)
        for no in list(self.gecmis):  # bu karede görünmeyen izlerin kuyruğu silinir
            if no not in gorulen:
                del self.gecmis[no]

        sayi = {c: int(np.sum(izler[:, 5] == c)) if len(izler) else 0 for c in SINIF_ADLARI}
        if zaman is not None and self.baslangic is None:
            self.baslangic = zaman
        gecen = 0.0 if zaman is None or self.baslangic is None else zaman - self.baslangic
        bu = (sureler or {})
        if self.ayrinti:
            self._ayrinti_panelleri(g, o, fps, kare_no, gecen, len(izler), sayi, bu, ince)
        else:
            self._serit(g, o, serit, fps, gecen, sayi, bu, ince)
        return g

    def _serit(self, g, o, boy, fps, gecen, sayi, bu, ince) -> None:
        _panel(g, 0, 0, g.shape[1], boy, 0.65)
        gri, kalin = (205, 205, 205), max(1, round(2 * o))
        for metin, x, olc, renk, k in (
            ("GEMSCOUT", 12, 0.65, (255, 255, 255), kalin),
            (f"T3 Gemstone O1  |  {self.hizlandirici}", 150, 0.5, gri, ince),
            (f"{fps:.0f} FPS", 490, 0.85, (120, 255, 120), kalin),
            (f"model {bu.get('model', 0.0):.0f} ms", 615, 0.5, gri, ince),
            (f"INSAN {sayi[0]}", 800, 0.8, RENKLER[0], kalin),
            (f"ARAC {sayi[1]}", 960, 0.8, RENKLER[1], kalin),
            (f"{int(gecen // 60):02d}:{int(gecen % 60):02d}", 1205, 0.55, gri, ince),
        ):
            self._yaz(g, metin, (round(x * g.shape[1] / 1280), round(30 * o)),
                      olc * o, renk, k)

    def _ayrinti_panelleri(self, g, o, fps, kare_no, gecen, iz_sayisi, sayi, bu, ince) -> None:
        import cv2

        H, W = g.shape[:2]
        # Sol üst panel
        satir = round(24 * o)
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
        sag = [(f"INSAN {sayi[0]:3d}", RENKLER[0]), (f"ARAC  {sayi[1]:3d}", RENKLER[1]),
               (f"IZ {iz_sayisi:3d}  kare {kare_no:05d}  {int(gecen // 60):02d}:"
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


class Ekran:
    """HDMI'da tam ekran pencere. Tüm çağrılar aynı iş parçacığından yapılmalıdır (GTK)."""

    AD = "gemscout"

    def __init__(self):
        self.kapatildi = False  # kullanıcı Esc ya da q'ya bastı
        self._acik = False

    def goster(self, g: np.ndarray) -> None:
        import cv2

        if not self._acik:
            try:
                cv2.namedWindow(self.AD, cv2.WINDOW_NORMAL)
                cv2.setWindowProperty(self.AD, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
            except cv2.error as e:
                raise RuntimeError("ekran penceresi açılamadı: masaüstü (DISPLAY) ve GUI destekli "
                                   "OpenCV (python3-opencv) gerekir; yoksa --web") from e
            self._acik = True
        cv2.imshow(self.AD, g)
        if cv2.waitKey(1) & 0xFF in (27, ord("q")):
            self.kapatildi = True

    def kapat(self) -> None:
        import cv2

        if self._acik:
            cv2.destroyWindow(self.AD)
            cv2.waitKey(1)


def _izleme_dongusu(kanal, cizici_ayar: dict) -> None:
    """IzlemeSureci'nin alt süreci: kare al → çiz → göster → yanıtla."""
    import signal
    import threading
    import time
    from multiprocessing.shared_memory import SharedMemory

    if threading.current_thread() is threading.main_thread():
        signal.signal(signal.SIGINT, signal.SIG_IGN)  # Ctrl-C'yi ana süreç yönetir
    pencere = bellek = None
    try:
        import cv2

        cv2.setNumThreads(1)  # çekirdekler tespit hattına kalsın
        cizici = Cizici(**cizici_ayar)
        pencere = Ekran()
        kanal.send(("hazir", 0.0, False))
        while (istek := kanal.recv()) is not None:
            t0 = time.perf_counter()
            ad, sekil, *kalan = istek
            if bellek is None or bellek.name != ad:
                if bellek is not None:
                    bellek.close()
                bellek = SharedMemory(ad)
            g = cizici.ciz(np.frombuffer(bellek.buf, np.uint8, int(np.prod(sekil)))
                           .reshape(sekil).copy(), *kalan)
            pencere.goster(g)
            kanal.send(("tamam", (time.perf_counter() - t0) * 1000.0, pencere.kapatildi))
    except EOFError:  # ana süreç kapandı
        pass
    except Exception as e:
        kanal.send(("hata", str(e), False))
    finally:
        if pencere is not None:
            pencere.kapat()
        if bellek is not None:
            bellek.close()


class IzlemeSureci:
    """HDMI ekranını ayrı süreçte çizer.

    Aynı süreçte çizim, son işleme ve takiple Python kilidini (GIL) paylaşıp ikisini de
    yavaşlatıyordu (K-044).
    """

    def __init__(self, cizici_ayar: dict):
        import multiprocessing

        ctx = multiprocessing.get_context("spawn")  # TIDL oturumu ve iş parçacıkları kopyalanmaz
        self._kanal, uzak = ctx.Pipe()
        self._surec = ctx.Process(target=_izleme_dongusu, daemon=True,
                                  args=(uzak, cizici_ayar))
        self._surec.start()
        uzak.close()
        self._bellek = None  # kare, boru yerine paylaşımlı bellekten geçer
        self.kapatildi = False
        self._yanit()  # alt süreç hazır olana dek bekler

    def _yanit(self):
        try:
            tur, deger, self.kapatildi = self._kanal.recv()
        except EOFError as e:
            raise RuntimeError("izleme süreci beklenmedik biçimde kapandı") from e
        if tur == "hata":
            raise RuntimeError(deger)
        return deger

    def goster(self, goruntu: np.ndarray, *kalan) -> float:
        """Cizici.ciz parametreleri. Kare gösterilince çizim süresini (ms) döndürür."""
        from multiprocessing.shared_memory import SharedMemory

        if self._bellek is None or self._bellek.size < goruntu.nbytes:
            self._bellegi_birak()
            self._bellek = SharedMemory(create=True, size=goruntu.nbytes)
        # Alt süreç yanıt verene dek yeni kare yazılmaz; ayrıca kilit gerekmez.
        np.frombuffer(self._bellek.buf, np.uint8, goruntu.nbytes)[:] = goruntu.reshape(-1)
        self._kanal.send((self._bellek.name, goruntu.shape, *kalan))
        return self._yanit()

    def _bellegi_birak(self) -> None:
        if self._bellek is not None:
            self._bellek.close()
            self._bellek.unlink()
            self._bellek = None

    def kapat(self) -> None:
        try:
            self._kanal.send(None)
        except OSError:  # süreç zaten kapanmış
            pass
        self._surec.join(timeout=10.0)
        if self._surec.is_alive():
            self._surec.terminate()
        self._kanal.close()
        self._bellegi_birak()
