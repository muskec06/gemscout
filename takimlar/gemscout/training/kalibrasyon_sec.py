"""TIDL INT8 kalibrasyonu için VisDrone train'den belirlenimci görüntü seçer (faz-2/02).

Test seti kalibrasyonda asla kullanılmaz. Seçim: train görüntü adları sıralanır, eşit aralıkla
N tanesi alınır; her birinden eğitimdeki gibi 640×640 bir parça kesilir (parça konumu sıraya göre
döner: sol üst, sağ üst, sol alt, sağ alt, orta). Böylece kalibrasyon, kartta 2×1 taramada modelin
gördüğü ölçeğe yakın olur.

Kaynak iki biçimde verilebilir:
  --dizin   yerel VisDrone2019-DET-train/images klasörü
  --kaggle  Kaggle dosya listesi (satır başına bir yol); seçilenler Kaggle API'den tek tek iner
            (hesap bilgisi ortamdan; repoya yazılmaz)
Örnek:
  python training/kalibrasyon_sec.py --dizin indir/VisDrone2019-DET-train/images --cikti /tmp/kal
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

KAGGLE_VERI = "hassanmojab/visdrone-det"
KAGGLE_URL = "https://www.kaggle.com/api/v1/datasets/download/" + KAGGLE_VERI + "?fileName="
PARCA = 640


def esit_aralikli(adlar: list[str], n: int) -> list[str]:
    adlar = sorted(adlar)
    if n >= len(adlar):
        return adlar
    return [adlar[(i * len(adlar)) // n] for i in range(n)]


def parca_konumu(sira: int, gen: int, yuk: int, boyut: int = PARCA) -> tuple[int, int, int, int]:
    """sira'ya göre dönen 5 konumdan biri; görüntü küçükse tamamı."""
    bg, by = min(boyut, gen), min(boyut, yuk)
    secenek = [(0, 0), (gen - bg, 0), (0, yuk - by), (gen - bg, yuk - by),
               ((gen - bg) // 2, (yuk - by) // 2)]
    x0, y0 = secenek[sira % len(secenek)]
    return x0, y0, x0 + bg, y0 + by


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    kay = a.add_mutually_exclusive_group(required=True)
    kay.add_argument("--dizin", type=Path)
    kay.add_argument("--kaggle", type=Path, help="Kaggle dosya listesi")
    a.add_argument("--cikti", required=True, type=Path)
    a.add_argument("--sayi", type=int, default=64)
    g = a.parse_args()

    import cv2

    if g.dizin:
        adlar = [str(p) for p in g.dizin.glob("*.jpg")]
    else:
        adlar = [s.strip() for s in g.kaggle.read_text().splitlines()
                 if "-DET-train/" in s and "/images/" in s and s.strip().endswith(".jpg")]
    if not adlar:
        sys.exit("kalibrasyon_sec: train görüntüsü bulunamadı")
    secilen = esit_aralikli(adlar, g.sayi)
    g.cikti.mkdir(parents=True, exist_ok=True)
    indirme = g.cikti / ".indirme"
    for i, ad in enumerate(secilen):
        kaynak = Path(ad)
        if g.kaggle:
            indirme.mkdir(exist_ok=True)
            kaynak = indirme / Path(ad).name
            if not kaynak.exists():
                subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(kaynak),
                                KAGGLE_URL + ad], check=True)
        goruntu = cv2.imread(str(kaynak), cv2.IMREAD_COLOR)
        if goruntu is None:
            sys.exit(f"kalibrasyon_sec: okunamadı: {kaynak}")
        x0, y0, x1, y1 = parca_konumu(i, goruntu.shape[1], goruntu.shape[0])
        cv2.imwrite(str(g.cikti / f"{i:03d}_{Path(ad).stem}.jpg"), goruntu[y0:y1, x0:x1])
    print(f"kalibrasyon_sec: {len(secilen)} parça → {g.cikti}")


if __name__ == "__main__":
    main()
