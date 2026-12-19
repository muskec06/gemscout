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

from .kaynak import Kare, coz, kareler
from .takip import Takipci
from .tespit import Dedektor


@dataclass
class Sonuc:
    kare: Kare
    tespitler: np.ndarray  # (n, 6): x1, y1, x2, y2, skor, sınıf
    model_ms: float
    izler: np.ndarray  # (m, 7): x1, y1, x2, y2, skor, sınıf, iz_no
    takip_ms: float
    toplam_ms: float  # adım sürelerinin toplamı (yakalama dahil, kuyruk beklemesi hariç)
    on_ms: float = 0.0  # parçalama + letterbox
    son_ms: float = 0.0  # kutu taşıma + NMS
    gecikme_ms: float = 0.0  # kare elde edildikten izler çıkana dek geçen gerçek süre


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

    def koy(o) -> bool:
        while not dur.is_set():
            try:
                k.put(o, timeout=0.1)
                return True
            except queue.Full:
                continue
        return False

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
                elif not koy(kare):
                    return
        except BaseException as e:  # okuyucu hatası ana döngüde yükseltilir
            koy(e)
            return
        finally:
            if hasattr(kaynak, "close"):
                kaynak.close()  # art arda bağlı hatlarda önceki iş parçacığını da durdurur
        koy(_BITTI)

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
        # Süren model çağrısı bitmeden oturum kapanırsa süreç çöker; CPU'da bir kare kartta
        # 10 sn sürebilir, bu yüzden bekleme süresi uzundur.
        is_.join(timeout=60.0)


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

    def ver(self, f: Callable[[], None], atla: bool = False) -> None:
        """atla: işçi meşgulse iş bırakılır, ana döngü beklemez."""
        if self._hata is not None:
            raise self._hata
        try:
            self._k.put(f, block=not atla)
        except queue.Full:
            pass

    def kapat(self) -> None:
        self._k.put(None)
        self._is.join()
        if self._hata is not None:
            raise self._hata


def _olc(f: Callable, *a):
    t0 = time.perf_counter()
    s = f(*a)
    return s, (time.perf_counter() - t0) * 1000.0


def isle(
    kaynak: Iterator[Kare], dedektor: Dedektor, takipci: Takipci | None = None,
    paralel: bool = False,
) -> Iterator[Sonuc]:
    """Ön işleme → model → son işleme + takip. paralel: üç adım ayrı iş parçacığında, ardışık
    karelerde eş zamanlı yürür (K-042). Sıra korunur, sonuç sıralı koşuyla aynıdır."""
    takipci = takipci or Takipci()

    def on():
        for kare in kaynak:
            yield kare, *_olc(dedektor.on_isle, kare.goruntu)

    def model(girdi):
        for kare, parcalar, on_ms in girdi:
            yield kare, on_ms, *dedektor.modeli_calistir(parcalar)

    def hat(adim):
        return onden_oku(adim, derinlik=1) if paralel else adim

    adimlar = hat(model(hat(on())))
    try:
        for kare, on_ms, ham, model_ms in adimlar:
            tespitler, son_ms = _olc(dedektor.son_isle_kare, ham)
            izler, takip_ms = _olc(takipci.guncelle, tespitler)
            yield Sonuc(kare=kare, tespitler=tespitler, model_ms=model_ms, izler=izler,
                        takip_ms=takip_ms, on_ms=on_ms, son_ms=son_ms,
                        toplam_ms=kare.yakalama_ms + on_ms + model_ms + son_ms + takip_ms,
                        gecikme_ms=(time.perf_counter() - kare.zaman) * 1000.0)
    finally:
        adimlar.close()


def calistir(
    tanim: str,
    dedektor: Dedektor,
    kare_sayisi: int | None = None,
    sure_sn: float | None = None,
    ozet_yolu: Path | None = None,
    sessiz: bool = False,
    iz_yolu: Path | None = None,
    video_yolu: Path | None = None,
    web_portu: int | None = None,
    udp_hedefi: str | None = None,
    paralel: bool = True,
    ekran: bool = False,
    ayrinti: bool = False,
) -> dict:
    """iz_yolu: iz satırları CSV (kare,iz_no,sinif,x1,y1,x2,y2,skor); video_yolu: bindirmeli MP4;
    web_portu: yerel ağda izleme sayfası; udp_hedefi: "adres:port" UDP-JSON sonuç akışı.
    Çizim süresi ayrı ölçülür (cizim_ms). paralel: kare okuma, ön işleme, model ve
    çizim/kodlama ayrı iş parçacıklarında, eş zamanlı (K-037, K-042); canlı kaynakta
    eski kareler atılır. ekran: HDMI'da tam ekran pencere (Esc/q ile çıkılır).
    ayrinti: ekran ve MP4'te geliştirme bilgileri (süre dağılımı, tarama çizgileri ...)."""
    from .cizim import Cizici, Ekran, IzlemeSureci, VideoYazici
    from .web import WebSunucu
    from .yayin import UdpYayin, mesaj

    nx, ny = dedektor.parcalar
    ozet = Ozet(saglayici=dedektor.oturum.saglayici, parcalar=f"{nx}x{ny}")
    cizici_ayar = {"saglayici": ozet.saglayici, "girdi": dedektor.girdi_boyutu,
                   "parcalar": dedektor.parcalar, "ortusme": dedektor.ortusme, "ayrinti": ayrinti}
    # Yalnız izleme çıktısı varsa çizim ayrı süreçte yapılır ve yetişemediği kareyi atlar;
    # tespit ve takip beklemez (K-044). MP4 kaydında hiçbir kare atlanmaz.
    izleme = None
    if paralel and video_yolu is None and ekran:
        izleme = IzlemeSureci(cizici_ayar)
        ozet.baslangic = time.perf_counter()
    bitis = None if sure_sn is None else time.perf_counter() + sure_sn
    csv = None
    if iz_yolu is not None:
        iz_yolu.parent.mkdir(parents=True, exist_ok=True)
        csv = iz_yolu.open("w")
        csv.write("kare,iz_no,sinif,x1,y1,x2,y2,skor\n")
    video = VideoYazici(video_yolu) if video_yolu is not None else None
    web = WebSunucu(web_portu) if web_portu is not None else None
    if web is not None and not sessiz:
        print(f"İzleme sayfası: http://<kart-adresi>:{web.port}/", flush=True)
    pencere = Ekran() if ekran and izleme is None else None
    gorsel = any(x is not None for x in (video, web, pencere, izleme))
    udp = UdpYayin(udp_hedefi) if udp_hedefi is not None else None
    son_fps, onceki = 0.0, None
    cizici = Cizici(**cizici_ayar)
    son_cizim = 0.0
    kaynak = kareler(tanim, en_cok=kare_sayisi, ham=paralel)
    if paralel:
        from .kaynak import tur_belirle

        canli = tur_belirle(tanim) in ("kamera", "gstreamer")
        # Canlıda tek kare beklesin: kuyruk uzadıkça izlenen görüntü eskir.
        kaynak = onden_oku(kaynak, derinlik=1 if canli else 2, canli=canli)
        if canli:
            # JPEG çözme kartta kare başına ~29 ms: yalnız işlenecek kare, ayrı iş parçacığında
            # çözülür; atılan kareler işlemciyi yormaz ve kamera beklemez (K-044).
            kaynak = onden_oku(coz(kaynak), derinlik=1)
    cizim_atla = video is None
    isci = ArkaIsci(derinlik=1 if cizim_atla else 2) if paralel and gorsel else None
    ilk_zaman = None

    def cizim_isi(s: Sonuc, fps: float) -> None:
        nonlocal son_cizim, ilk_zaman
        t0 = time.perf_counter()
        if web is not None:
            ilk_zaman = s.kare.zaman if ilk_zaman is None else ilk_zaman
            web.guncelle(s.kare.goruntu, s.izler, {
                "fps": round(fps, 1), "model_ms": round(s.model_ms, 1),
                "gecen": round(s.kare.zaman - ilk_zaman, 1),
                "hizlandirici": cizici.hizlandirici}, s.kare.jpeg)
        sureler = {"yakalama": s.kare.yakalama_ms, "model": s.model_ms,
                   "takip": s.takip_ms, "cizim": son_cizim}
        istek = (s.kare.goruntu, s.izler, fps, s.kare.no, s.kare.zaman, sureler)
        if izleme is not None:
            izleme.goster(*istek)
        elif video is not None or pencere is not None:
            g = cizici.ciz(*istek)
            if video is not None:
                video.yaz(g)
            if pencere is not None:
                pencere.goster(g)
        son_cizim = (time.perf_counter() - t0) * 1000.0
        ozet.ekle("cizim", son_cizim)

    sonuclar = isle(kaynak, dedektor, paralel=paralel)
    for s in sonuclar:
        simdi = time.perf_counter()  # çıkış anına göre (önden okumada yakalama anı öne kayar)
        if onceki is not None:
            son_fps = 0.9 * son_fps + 0.1 * (1.0 / max(simdi - onceki, 1e-6))
        onceki = simdi
        if gorsel:
            if isci is not None:
                isci.ver(lambda s=s, f=son_fps: cizim_isi(s, f), atla=cizim_atla)
            else:
                cizim_isi(s, son_fps)
        if udp is not None:
            udp.gonder(mesaj(s.kare.no, s.kare.zaman, s.izler, s.kare.goruntu.shape,
                             ozet.saglayici))
        ozet.ekle("yakalama", s.kare.yakalama_ms)
        ozet.ekle("on_isleme", s.on_ms)
        ozet.ekle("model", s.model_ms)
        ozet.ekle("son_isleme", s.son_ms)
        ozet.ekle("takip", s.takip_ms)
        ozet.ekle("toplam", s.toplam_ms)
        ozet.ekle("gecikme", s.gecikme_ms)
        ozet.tespit_sayisi += len(s.tespitler)
        for r in s.izler:
            no = int(r[6])
            ozet.iz_kareleri[no] = ozet.iz_kareleri.get(no, 0) + 1
            if csv is not None:
                csv.write(f"{s.kare.no},{no},{int(r[5])},{r[0]:.1f},{r[1]:.1f},"
                          f"{r[2]:.1f},{r[3]:.1f},{r[4]:.3f}\n")
        if not sessiz and s.kare.no % 30 == 0:
            print(f"kare {s.kare.no}: {len(s.tespitler)} tespit, {s.toplam_ms:.1f} ms")
        if any(x is not None and x.kapatildi for x in (pencere, izleme)):
            break
        if bitis is not None and time.perf_counter() >= bitis:
            break
    d = ozet.sozluk()  # FPS, iş parçacıklarının kapanma süresini içermez
    if gorsel:
        d["cizilen_kare"] = len(ozet.sureler.get("cizim", []))
    sonuclar.close()
    if pencere is not None:
        if isci is not None:
            isci.ver(pencere.kapat)  # pencereyi açan iş parçacığı kapatır
        else:
            pencere.kapat()
    try:
        if isci is not None:
            isci.kapat()
    finally:
        if izleme is not None:
            izleme.kapat()
    if csv is not None:
        csv.close()
    if video is not None:
        video.kapat()
    if web is not None:
        web.kapat()
    if udp is not None:
        udp.kapat()
    if ozet_yolu is not None:
        ozet_yolu.parent.mkdir(parents=True, exist_ok=True)
        ozet_yolu.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    return d
