"""Canlı çıkarım döngüsü: kaynak → tespit → takip → çizim/çıktı (faz-3/01–03).

`python3 -m gemscout calistir --kaynak /dev/video0` ile çalışır. Her kare için adım süreleri
ayrı ölçülür (yakalama, model, toplam); özet JSON kart ölçümlerinde README'ye kaynak olur.
"""

from __future__ import annotations

import json
import queue
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .kaynak import Kare, kareler
from .takip import Takipci
from .tespit import Dedektor


@dataclass
class Sonuc:
    kare: Kare
    tespitler: np.ndarray  # (n, 6): x1, y1, x2, y2, skor, sınıf
    model_ms: float
    izler: np.ndarray  # (m, 7): x1, y1, x2, y2, skor, sınıf, iz_no
    takip_ms: float
    toplam_ms: float  # yakalama dahil kare başına süre


@dataclass
class Ozet:
    saglayici: str
    parcalar: str
    sureler: dict[str, list[float]] = field(default_factory=dict)
    tespit_sayisi: int = 0
    iz_kareleri: dict[int, int] = field(default_factory=dict)  # iz_no → görüldüğü kare sayısı
    baslangic: float = field(default_factory=time.perf_counter)

    def ekle(self, ad: str, ms: float) -> None:
        self.sureler.setdefault(ad, []).append(ms)

    def sozluk(self) -> dict:
        kare = len(self.sureler.get("toplam", []))
        gecen = time.perf_counter() - self.baslangic
        d: dict = {
            "saglayici": self.saglayici,
            "parcalar": self.parcalar,
            "kare_sayisi": kare,
            "tespit_sayisi": self.tespit_sayisi,
            "fps_uctan_uca": round(kare / gecen, 3) if gecen > 0 else 0.0,
            "iz_sayisi": len(self.iz_kareleri),
            "iz_ort_uzunluk": round(float(np.mean(list(self.iz_kareleri.values()))), 2)
            if self.iz_kareleri else 0.0,
        }
        for ad, v in self.sureler.items():
            a = np.asarray(v)
            d[f"{ad}_ort_ms"] = round(float(a.mean()), 3)
            d[f"{ad}_p95_ms"] = round(float(np.percentile(a, 95)), 3)
        return d


_BITTI = object()


def onden_oku(kaynak: Iterator[Kare], derinlik: int = 2, canli: bool = False) -> Iterator[Kare]:
    """Kaynağı ayrı iş parçacığında okur: kare yakalama/çözme model çalışırken sürer.

    canli=True: kuyruk doluysa en eski kare atılır (gecikme birikmez; kamera için).
    canli=False: hiçbir kare atılmaz (dosya/klasör; ölçüm tekrarlanabilir kalır).
    """
    k: queue.Queue = queue.Queue(maxsize=derinlik)
    dur = threading.Event()

    def oku() -> None:
        try:
            for kare in kaynak:
                if dur.is_set():
                    return
                if canli:
                    while True:
                        try:
                            k.put_nowait(kare)
                            break
                        except queue.Full:
                            try:
                                k.get_nowait()
                            except queue.Empty:
                                pass
                else:
                    while not dur.is_set():
                        try:
                            k.put(kare, timeout=0.1)
                            break
                        except queue.Full:
                            continue
        except BaseException as e:  # okuyucu hatası ana döngüde yükseltilir
            k.put(e)
            return
        k.put(_BITTI)

    is_ = threading.Thread(target=oku, daemon=True)
    is_.start()
    try:
        while True:
            o = k.get()
            if o is _BITTI:
                return
            if isinstance(o, BaseException):
                raise o
            yield o
    finally:
        dur.set()


class ArkaIsci:
    """Çizim/kodlama gibi işleri sırayla, ana döngüyü bekletmeden yürütür (sıra korunur)."""

    def __init__(self, derinlik: int = 2):
        self._k: queue.Queue = queue.Queue(maxsize=derinlik)
        self._hata: BaseException | None = None
        self._is = threading.Thread(target=self._dongu, daemon=True)
        self._is.start()

    def _dongu(self) -> None:
        while True:
            f = self._k.get()
            if f is None:
                return
            try:
                f()
            except BaseException as e:
                self._hata = e

    def ver(self, f: Callable[[], None]) -> None:
        if self._hata is not None:
            raise self._hata
        self._k.put(f)

    def kapat(self) -> None:
        self._k.put(None)
        self._is.join()
        if self._hata is not None:
            raise self._hata


def isle(
    kaynak: Iterator[Kare], dedektor: Dedektor, takipci: Takipci | None = None
) -> Iterator[Sonuc]:
    takipci = takipci or Takipci()
    for kare in kaynak:
        t0 = time.perf_counter()
        tespitler, model_ms = dedektor.tespit_et(kare.goruntu)
        t1 = time.perf_counter()
        izler = takipci.guncelle(tespitler)
        t2 = time.perf_counter()
        yield Sonuc(kare=kare, tespitler=tespitler, model_ms=model_ms, izler=izler,
                    takip_ms=(t2 - t1) * 1000.0,
                    toplam_ms=kare.yakalama_ms + (t2 - t0) * 1000.0)


def calistir(
    tanim: str,
    dedektor: Dedektor,
    kare_sayisi: int | None = None,
    sure_sn: float | None = None,
    ozet_yolu: Path | None = None,
    sessiz: bool = False,
    iz_yolu: Path | None = None,
    video_yolu: Path | None = None,
    mjpeg_portu: int | None = None,
    udp_hedefi: str | None = None,
    paralel: bool = True,
) -> dict:
    """iz_yolu: iz satırları CSV (kare,iz_no,sinif,x1,y1,x2,y2,skor); video_yolu: bindirmeli MP4;
    mjpeg_portu: yerel ağda MJPEG yayını; udp_hedefi: "adres:port" UDP-JSON sonuç akışı.
    Çizim süresi ayrı ölçülür (cizim_ms). paralel: kare okuma ve çizim/kodlama ayrı iş
    parçacıklarında, model ile eş zamanlı (K-037); canlı kaynakta eski kareler atılır."""
    from .cizim import Cizici, MjpegSunucu, VideoYazici
    from .yayin import UdpYayin, mesaj

    nx, ny = dedektor.parcalar
    ozet = Ozet(saglayici=dedektor.oturum.saglayici, parcalar=f"{nx}x{ny}")
    bitis = None if sure_sn is None else time.perf_counter() + sure_sn
    csv = None
    if iz_yolu is not None:
        iz_yolu.parent.mkdir(parents=True, exist_ok=True)
        csv = iz_yolu.open("w")
        csv.write("kare,iz_no,sinif,x1,y1,x2,y2,skor\n")
    video = VideoYazici(video_yolu) if video_yolu is not None else None
    mjpeg = MjpegSunucu(mjpeg_portu) if mjpeg_portu is not None else None
    if mjpeg is not None and not sessiz:
        print(f"MJPEG yayını: http://<kart-adresi>:{mjpeg.port}/")
    udp = UdpYayin(udp_hedefi) if udp_hedefi is not None else None
    son_fps, onceki = 0.0, None
    cizici = Cizici(ozet.saglayici, girdi=dedektor.girdi_boyutu, parcalar=dedektor.parcalar,
                    ortusme=dedektor.ortusme)
    son_cizim = 0.0
    kaynak = kareler(tanim, en_cok=kare_sayisi)
    if paralel:
        from .kaynak import tur_belirle

        kaynak = onden_oku(kaynak, canli=tur_belirle(tanim) in ("kamera", "gstreamer"))
    isci = ArkaIsci() if paralel and (video is not None or mjpeg is not None) else None

    def cizim_isi(s: Sonuc, fps: float) -> None:
        nonlocal son_cizim
        t0 = time.perf_counter()
        sureler = {"yakalama": s.kare.yakalama_ms, "model": s.model_ms,
                   "takip": s.takip_ms, "cizim": son_cizim}
        g = cizici.ciz(s.kare.goruntu, s.izler, fps, s.kare.no, s.kare.zaman, sureler)
        if video is not None:
            video.yaz(g)
        if mjpeg is not None:
            mjpeg.guncelle(g)
        son_cizim = (time.perf_counter() - t0) * 1000.0
        ozet.ekle("cizim", son_cizim)

    for s in isle(kaynak, dedektor):
        simdi = time.perf_counter()  # çıkış anına göre (önden okumada yakalama anı öne kayar)
        if onceki is not None:
            son_fps = 0.9 * son_fps + 0.1 * (1.0 / max(simdi - onceki, 1e-6))
        onceki = simdi
        if video is not None or mjpeg is not None:
            if isci is not None:
                isci.ver(lambda s=s, f=son_fps: cizim_isi(s, f))
            else:
                cizim_isi(s, son_fps)
        if udp is not None:
            udp.gonder(mesaj(s.kare.no, s.kare.zaman, s.izler, s.kare.goruntu.shape,
                             ozet.saglayici))
        ozet.ekle("yakalama", s.kare.yakalama_ms)
        ozet.ekle("model", s.model_ms)
        ozet.ekle("takip", s.takip_ms)
        ozet.ekle("toplam", s.toplam_ms)
        ozet.tespit_sayisi += len(s.tespitler)
        for r in s.izler:
            no = int(r[6])
            ozet.iz_kareleri[no] = ozet.iz_kareleri.get(no, 0) + 1
            if csv is not None:
                csv.write(f"{s.kare.no},{no},{int(r[5])},{r[0]:.1f},{r[1]:.1f},"
                          f"{r[2]:.1f},{r[3]:.1f},{r[4]:.3f}\n")
        if not sessiz and s.kare.no % 30 == 0:
            print(f"kare {s.kare.no}: {len(s.tespitler)} tespit, {s.toplam_ms:.1f} ms")
        if bitis is not None and time.perf_counter() >= bitis:
            break
    if isci is not None:
        isci.kapat()
    if csv is not None:
        csv.close()
    if video is not None:
        video.kapat()
    if mjpeg is not None:
        mjpeg.kapat()
    if udp is not None:
        udp.kapat()
    d = ozet.sozluk()
    if ozet_yolu is not None:
        ozet_yolu.parent.mkdir(parents=True, exist_ok=True)
        ozet_yolu.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    return d
