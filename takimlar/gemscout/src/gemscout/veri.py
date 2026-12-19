"""Test seti okuma ve ön işleme.

Biçim (nesne tespiti): test-seti/goruntuler/<ad>.jpg, test-seti/etiketler/<ad>.txt (YOLO:
`sinif xc yc w h`, 0–1 normalize), test-seti/siniflar.txt.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

# test-seti/siniflar.txt ile aynı sıra.
SINIFLAR = ("insan", "arac")

# COCO (0-79) sınıf numarası → gemscout sınıfı; listede olmayanlar atılır (veri-ve-model.md).
COCO_ESLEME = {0: 0, 2: 1, 3: 1, 5: 1, 7: 1}  # person; car, motorcycle, bus, truck
KIMLIK_ESLEME = {0: 0, 1: 1}  # ince ayarlı 2 sınıflı model: insan, arac

GORUNTU_UZANTILARI = (".jpg", ".jpeg", ".png", ".bmp")


@dataclass
class Ornek:
    ad: str
    goruntu_yolu: Path
    etiket_yolu: Path | None


def siniflari_oku(test_seti: Path) -> list[str]:
    yol = Path(test_seti) / "siniflar.txt"
    return [s.strip() for s in yol.read_text(encoding="utf-8").splitlines() if s.strip()]


def ornekleri_listele(test_seti: Path) -> list[Ornek]:
    """Görüntüleri ada göre sıralı (belirlenimci) listeler."""
    test_seti = Path(test_seti)
    ornekler = []
    for yol in sorted((test_seti / "goruntuler").iterdir()):
        if yol.suffix.lower() not in GORUNTU_UZANTILARI:
            continue
        etiket = test_seti / "etiketler" / f"{yol.stem}.txt"
        ornekler.append(Ornek(yol.stem, yol, etiket if etiket.exists() else None))
    return ornekler


def yolo_etiket_oku(yol: Path | None, genislik: int, yukseklik: int) -> np.ndarray:
    """YOLO etiketlerini piksel kutularına çevirir: (n, 5) → sinif, x1, y1, x2, y2."""
    if yol is None:
        return np.zeros((0, 5), np.float64)
    satirlar = []
    for satir in Path(yol).read_text(encoding="utf-8").splitlines():
        p = satir.split()
        if len(p) != 5:
            continue
        c, xc, yc, w, h = int(p[0]), *map(float, p[1:])
        satirlar.append(
            [c, (xc - w / 2) * genislik, (yc - h / 2) * yukseklik,
             (xc + w / 2) * genislik, (yc + h / 2) * yukseklik]
        )
    return np.array(satirlar, np.float64).reshape(-1, 5)


def goruntu_oku(yol: Path) -> np.ndarray:
    """BGR uint8 görüntü."""
    import cv2

    g = cv2.imread(str(yol), cv2.IMREAD_COLOR)
    if g is None:
        raise ValueError(f"görüntü okunamadı: {yol}")
    return g


def letterbox(goruntu: np.ndarray, boyut: int = 416, dolgu: int = 114) -> tuple[np.ndarray, float]:
    """En-boy oranını koruyarak küçültür, sol üste yerleştirir (YOLOX/mmdet düzeni).

    Dönen tensör 1×3×boyut×boyut float32, BGR, 0–255; oran = girdi / özgün.
    """
    import cv2

    y, x = goruntu.shape[:2]
    oran = min(boyut / y, boyut / x)
    yeni = (max(1, round(x * oran)), max(1, round(y * oran)))
    kucuk = cv2.resize(goruntu, yeni, interpolation=cv2.INTER_LINEAR)
    # Kanallar tek tek kopyalanır: kartta (A53) HWC→CHW devriğinden belirgin hızlı (K-042).
    tensor = np.empty((1, 3, boyut, boyut), np.float32)
    tensor[:, :, yeni[1] :, :] = dolgu
    tensor[:, :, : yeni[1], yeni[0] :] = dolgu
    for c, kanal in enumerate(cv2.split(kucuk)):
        tensor[0, c, : yeni[1], : yeni[0]] = kanal
    return tensor, oran
