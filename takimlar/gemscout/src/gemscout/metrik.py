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
