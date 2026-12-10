"""test-seti/ üzerinde değerlendirme yapıp sonuc.json yazar.

Ön işleme → çıkarım (TIDL varsa onda, yoksa CPU; K-004) → son işleme (eşleme + NMS) → metrik.
Gecikme yalnız çıkarım çağrısını ölçer; ilk ISINMA çağrısı ölçüme girmez.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from gemscout.metrik import gecikme_ozeti, sonuc_yaz, tespit_metrikleri
from gemscout.tespit import VARSAYILAN_MODEL, Dedektor
from gemscout.veri import SINIFLAR, goruntu_oku, ornekleri_listele, siniflari_oku, yolo_etiket_oku

ISINMA = 3


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description="gemscout değerlendirme")
    ayr.add_argument("--test-seti", required=True, type=Path, help="test-seti/ klasörü")
    ayr.add_argument("--sonuc", required=True, type=Path, help="yazılacak sonuc.json yolu")
    ayr.add_argument("--model", type=Path, default=VARSAYILAN_MODEL)
    ayr.add_argument("--parcalar", default="2x1",
                     help="yatayxdikey parça sayısı; 1x1 = tüm kare (K-027)")
    a = ayr.parse_args(argv)

    siniflar = siniflari_oku(a.test_seti)
    if tuple(siniflar) != SINIFLAR:
        print(f"degerlendir: beklenmeyen siniflar.txt: {siniflar}", file=sys.stderr)
        return 1
    ornekler = ornekleri_listele(a.test_seti)
    if not ornekler:
        print("degerlendir: test setinde görüntü yok", file=sys.stderr)
        return 1

    nx, ny = (int(v) for v in a.parcalar.lower().split("x"))
    dedektor = Dedektor(a.model, parcalar=(nx, ny))
    oturum = dedektor.oturum
    print(f"degerlendir: {len(ornekler)} örnek, sağlayıcı {oturum.saglayici}"
          + (f" (CPU'ya düşüldü: {oturum.dusus_nedeni})" if oturum.dusus_nedeni else ""),
          file=sys.stderr)

    goruntuler = [goruntu_oku(o.goruntu_yolu) for o in ornekler]
    for g in goruntuler[:ISINMA]:
        dedektor.tespit_et(g)

    tahminler, gercekler, sureler = [], [], []
    for o, g in zip(ornekler, goruntuler, strict=True):
        t, ms = dedektor.tespit_et(g)
        tahminler.append(t)
        sureler.append(ms)
        gercekler.append(yolo_etiket_oku(o.etiket_yolu, g.shape[1], g.shape[0]))

    m = tespit_metrikleri(tahminler, gercekler, len(SINIFLAR))
    ek = {"map_50_95": round(m["map_50_95"], 4), "precision": round(m["precision"], 4),
          "recall": round(m["recall"], 4), "parca_sayisi": float(nx * ny)}
    for ad, ap in zip(SINIFLAR, m["ap_50_sinif"], strict=True):
        if ap is not None:
            ek[f"ap_50_{ad}"] = round(ap, 4)
    ek.update(oturum.ek_metrikler())
    sonuc = {"metrik_adi": "mAP@0.5", "metrik_degeri": round(m["map_50"], 4),
             "ornek_sayisi": len(ornekler), "ek_metrikler": ek, **gecikme_ozeti(sureler)}
    a.sonuc.parent.mkdir(parents=True, exist_ok=True)
    sonuc_yaz(str(a.sonuc), sonuc)

    # Tahminler ayrıca saklanır (olcum/README.md: CIKTI_DIZINI'ne yazılan dosyalar saklanır).
    tahmin_yolu = a.sonuc.parent / "tahminler.json"
    with open(tahmin_yolu, "w", encoding="utf-8") as f:
        kayit = {o.ad: np.round(t, 2).tolist() for o, t in zip(ornekler, tahminler, strict=True)}
        json.dump(kayit, f)
    print(f"degerlendir: mAP@0.5={sonuc['metrik_degeri']} fps={sonuc.get('fps')}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
