"""Canlı çıkarım döngüsü: kaynak → tespit → (takip, çizim sonraki adımlarda) (faz-3/01).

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
from .tespit import Dedektor


@dataclass
class Sonuc:
    kare: Kare
    tespitler: np.ndarray  # (n, 6): x1, y1, x2, y2, skor, sınıf
    model_ms: float
    toplam_ms: float  # yakalama dahil kare başına süre


@dataclass
class Ozet:
    saglayici: str
    parcalar: str
    sureler: dict[str, list[float]] = field(default_factory=dict)
    tespit_sayisi: int = 0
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
        }
        for ad, v in self.sureler.items():
            a = np.asarray(v)
            d[f"{ad}_ort_ms"] = round(float(a.mean()), 3)
            d[f"{ad}_p95_ms"] = round(float(np.percentile(a, 95)), 3)
        return d


def isle(kaynak: Iterator[Kare], dedektor: Dedektor) -> Iterator[Sonuc]:
    for kare in kaynak:
        t0 = time.perf_counter()
        tespitler, model_ms = dedektor.tespit_et(kare.goruntu)
        toplam = kare.yakalama_ms + (time.perf_counter() - t0) * 1000.0
        yield Sonuc(kare=kare, tespitler=tespitler, model_ms=model_ms, toplam_ms=toplam)


def calistir(
    tanim: str,
    dedektor: Dedektor,
    kare_sayisi: int | None = None,
    sure_sn: float | None = None,
    ozet_yolu: Path | None = None,
    sessiz: bool = False,
) -> dict:
    nx, ny = dedektor.parcalar
    ozet = Ozet(saglayici=dedektor.oturum.saglayici, parcalar=f"{nx}x{ny}")
    bitis = None if sure_sn is None else time.perf_counter() + sure_sn
    for s in isle(kareler(tanim, en_cok=kare_sayisi), dedektor):
        ozet.ekle("yakalama", s.kare.yakalama_ms)
        ozet.ekle("model", s.model_ms)
        ozet.ekle("toplam", s.toplam_ms)
        ozet.tespit_sayisi += len(s.tespitler)
        if not sessiz and s.kare.no % 30 == 0:
            print(f"kare {s.kare.no}: {len(s.tespitler)} tespit, {s.toplam_ms:.1f} ms")
        if bitis is not None and time.perf_counter() >= bitis:
            break
    d = ozet.sozluk()
    if ozet_yolu is not None:
        ozet_yolu.parent.mkdir(parents=True, exist_ok=True)
        ozet_yolu.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    return d
