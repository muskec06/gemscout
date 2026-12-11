"""Canlı çıkarım döngüsü: kaynak → tespit → takip → çizim/çıktı (faz-3/01–03).

`python3 -m gemscout calistir --kaynak /dev/video0` ile çalışır. Her kare için adım süreleri
ayrı ölçülür (yakalama, model, toplam); özet JSON kart ölçümlerinde README'ye kaynak olur.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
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
) -> dict:
    """iz_yolu: iz satırları CSV (kare,iz_no,sinif,x1,y1,x2,y2,skor); video_yolu: bindirmeli MP4;
    mjpeg_portu: yerel ağda MJPEG yayını; udp_hedefi: "adres:port" UDP-JSON sonuç akışı.
    Çizim süresi ayrı ölçülür (cizim_ms)."""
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
    for s in isle(kareler(tanim, en_cok=kare_sayisi), dedektor):
        if video is not None or mjpeg is not None:
            t0 = time.perf_counter()
            if onceki is not None:
                son_fps = 0.9 * son_fps + 0.1 * (1.0 / max(s.kare.zaman - onceki, 1e-6))
            onceki = s.kare.zaman
            sureler = {"yakalama": s.kare.yakalama_ms, "model": s.model_ms,
                       "takip": s.takip_ms, "cizim": son_cizim}
            g = cizici.ciz(s.kare.goruntu, s.izler, son_fps, s.kare.no, s.kare.zaman, sureler)
            if video is not None:
                video.yaz(g)
            if mjpeg is not None:
                mjpeg.guncelle(g)
            son_cizim = (time.perf_counter() - t0) * 1000.0
            ozet.ekle("cizim", son_cizim)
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
