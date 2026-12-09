"""Metrikler ve sonuc.json şeması (olcum/README.md).

mAP hesabı 03. adımda eklenir; burada yalnız şema ve gecikme özetleri var.
"""

from __future__ import annotations

import json
import math
from collections.abc import Sequence
from typing import Any

ZORUNLU_ALANLAR = ("metrik_adi", "metrik_degeri")
SAYISAL_ALANLAR = ("fps", "gecikme_ort_ms", "gecikme_p95_ms", "ornek_sayisi")


def _sayi_mi(deger: Any) -> bool:
    return (
        isinstance(deger, int | float)
        and not isinstance(deger, bool)
        and math.isfinite(deger)
    )


def sonuc_dogrula(sonuc: dict[str, Any]) -> list[str]:
    """Şema hatalarının listesini döndürür; boş liste geçerli demektir."""
    hatalar: list[str] = []
    if not isinstance(sonuc, dict):
        return ["sonuc bir sözlük değil"]
    for alan in ZORUNLU_ALANLAR:
        if alan not in sonuc:
            hatalar.append(f"{alan} eksik")
    if "metrik_adi" in sonuc and not isinstance(sonuc["metrik_adi"], str):
        hatalar.append("metrik_adi metin değil")
    if "metrik_degeri" in sonuc and not _sayi_mi(sonuc["metrik_degeri"]):
        hatalar.append("metrik_degeri sayı değil")
    for alan in SAYISAL_ALANLAR:
        if alan in sonuc and not _sayi_mi(sonuc[alan]):
            hatalar.append(f"{alan} sayı değil")
    if "ek_metrikler" in sonuc:
        ek = sonuc["ek_metrikler"]
        if not isinstance(ek, dict):
            hatalar.append("ek_metrikler sözlük değil")
        else:
            for ad, deger in ek.items():
                if not isinstance(ad, str) or not _sayi_mi(deger):
                    hatalar.append(f"ek_metrikler[{ad!r}] sayı değil")
    bilinen = set(ZORUNLU_ALANLAR) | set(SAYISAL_ALANLAR) | {"ek_metrikler"}
    for alan in sonuc:
        if alan not in bilinen:
            hatalar.append(f"bilinmeyen alan: {alan}")
    return hatalar


def gecikme_ozeti(sureler_ms: Sequence[float]) -> dict[str, float]:
    """Gecikme ortalaması, p95 ve FPS (sıralı en yakın sıra yöntemiyle p95)."""
    if not sureler_ms:
        return {}
    sirali = sorted(sureler_ms)
    ort = sum(sirali) / len(sirali)
    sira = max(0, math.ceil(0.95 * len(sirali)) - 1)
    return {
        "gecikme_ort_ms": round(ort, 3),
        "gecikme_p95_ms": round(sirali[sira], 3),
        "fps": round(1000.0 / ort, 3) if ort > 0 else 0.0,
    }


def sonuc_yaz(yol: str, sonuc: dict[str, Any]) -> None:
    """Şemayı doğrulayıp sonuc.json'ı belirlenimci sırayla yazar."""
    hatalar = sonuc_dogrula(sonuc)
    if hatalar:
        raise ValueError("geçersiz sonuc.json: " + "; ".join(hatalar))
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


IOU_ESIKLERI_COCO = tuple(round(0.5 + 0.05 * i, 2) for i in range(10))


def _ap_101(geri_cagirma, kesinlik) -> float:
    """COCO tarzı 101 noktalı enterpolasyonlu ortalama kesinlik."""
    import numpy as np

    k = np.concatenate([kesinlik, [0.0]])
    for i in range(len(k) - 2, -1, -1):  # kesinlik zarfı (sağdan monoton)
        k[i] = max(k[i], k[i + 1])
    r = np.concatenate([geri_cagirma, [np.inf]])
    noktalar = np.linspace(0, 1, 101)
    idx = np.searchsorted(r, noktalar, side="left")
    return float(np.mean(k[idx]))


def tespit_metrikleri(
    tahminler: Sequence[Any],
    gercekler: Sequence[Any],
    sinif_sayisi: int,
    iou_esikleri: Sequence[float] = IOU_ESIKLERI_COCO,
    pr_skor_esigi: float = 0.3,
) -> dict[str, Any]:
    """mAP@0.5, mAP@0.5:0.95, sınıf bazında AP@0.5 ve precision/recall (IoU 0.5, skor eşiği).

    tahminler[i]: (n, 6) x1,y1,x2,y2,skor,sinif; gercekler[i]: (m, 5) sinif,x1,y1,x2,y2.
    Gerçek örneği olmayan sınıf ortalamaya katılmaz (COCO kuralı).
    """
    import numpy as np

    from .tespit import iou_matrisi

    ap = np.full((sinif_sayisi, len(iou_esikleri)), np.nan)
    tp_pr = fp_pr = fn_pr = 0
    for c in range(sinif_sayisi):
        g_kutular = [np.asarray(g)[np.asarray(g)[:, 0] == c, 1:5] for g in gercekler]
        g_sayi = sum(len(g) for g in g_kutular)
        # Tüm tahminler: (görüntü, skor, kutu); skor azalan, eşitlikte görüntü/sıra.
        kayit = []
        for i, t in enumerate(tahminler):
            t = np.asarray(t).reshape(-1, 6)
            for j in np.nonzero(t[:, 5] == c)[0]:
                kayit.append((-t[j, 4], i, int(j)))
        kayit.sort()
        for e, esik in enumerate(iou_esikleri):
            eslendi = [np.zeros(len(g), bool) for g in g_kutular]
            dogru = np.zeros(len(kayit))
            for n, (_, i, j) in enumerate(kayit):
                g = g_kutular[i]
                if len(g) == 0:
                    continue
                iou = iou_matrisi(np.asarray(tahminler[i])[j : j + 1, :4], g)[0]
                iou[eslendi[i]] = -1.0
                en_iyi = int(np.argmax(iou))
                if iou[en_iyi] >= esik:
                    eslendi[i][en_iyi] = True
                    dogru[n] = 1
            if g_sayi == 0:
                continue
            tp = np.cumsum(dogru)
            fp = np.cumsum(1 - dogru)
            r = tp / g_sayi
            p = tp / np.maximum(tp + fp, 1e-9)
            ap[c, e] = _ap_101(r, p) if len(kayit) else 0.0
            if esik == 0.5:
                skorlar = np.array([-k[0] for k in kayit])
                ust = skorlar >= pr_skor_esigi
                tp_c = int(dogru[ust].sum())
                tp_pr += tp_c
                fp_pr += int(ust.sum()) - tp_c
                fn_pr += g_sayi - tp_c
    e50 = list(iou_esikleri).index(0.5) if 0.5 in iou_esikleri else 0
    gecerli = ~np.isnan(ap[:, 0])
    return {
        "map_50": float(np.mean(ap[gecerli, e50])) if gecerli.any() else 0.0,
        "map_50_95": float(np.mean(ap[gecerli])) if gecerli.any() else 0.0,
        "ap_50_sinif": [None if np.isnan(v) else float(v) for v in ap[:, e50]],
        "precision": tp_pr / max(tp_pr + fp_pr, 1),
        "recall": tp_pr / max(tp_pr + fn_pr, 1),
    }
