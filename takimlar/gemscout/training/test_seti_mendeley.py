"""Asıl (hava) test setini Mendeley "Drone Imagery Object Detection - YOLO" kümesinden üretir.

Kaynak: https://data.mendeley.com/datasets/2x835nv2nh (sürüm 1, CC BY 4.0,
DOI 10.17632/2x835nv2nh.1).
Küme Litvanya'da 13 drone videosundan alınmış 3717 kare (1280×720) ve YOLO etiketleri içerir;
sınıflar 0 car, 1 bus, 2 truck, 3 pedestrian. Eğitim verisi (VisDrone) farklı kaynaktır.

Seçim belirlenimcidir: her videodan eşit aralıklı kareler; yaya içeren videolarda yalnız yaya
içeren karelerden ve iki kat sayıda. Görüntüler özgün 1280×720 çözünürlükte kalır (K-030).

Kullanım:
  python3 training/test_seti_mendeley.py --zip frames_for_label.zip --hedef test-seti
  (zip: https://data.mendeley.com/public-api/zip/2x835nv2nh/download/1 içindeki dosya)
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import zipfile
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

ZIP_SHA256 = "1b98b49b1e49660264b737727a56d028d4c5ecdb56fde5a62b96492829da4f54"
ESLEME = {3: 0, 0: 1, 1: 1, 2: 1}  # pedestrian → insan; car, bus, truck → arac
EN_BUYUK_KENAR = 1280  # özgün 1280×720 korunur (K-030); 45–90 m: yüz/plaka okunmaz
KARE_SAYISI = 12  # yaya içermeyen video başına
KARE_SAYISI_YAYA = 24  # yaya içeren video başına
AD = re.compile(r"^(L\d+)_frame_(\d+)$")


def etiket_esle(metin: str) -> list[str]:
    """Kaynak YOLO satırlarını gemscout sınıflarına çevirir (koordinatlar aynen kalır)."""
    satirlar = []
    for satir in metin.splitlines():
        p = satir.split()
        if len(p) != 5:
            continue
        sinif = ESLEME.get(int(p[0]))
        if sinif is not None:
            satirlar.append(" ".join([str(sinif), *p[1:]]))
    return satirlar


def esit_aralikli(ogeler: list, sayi: int) -> list:
    """Sıralı listeden belirlenimci, eşit aralıklı `sayi` öğe seçer."""
    if len(ogeler) <= sayi:
        return list(ogeler)
    indeksler = np.linspace(0, len(ogeler) - 1, sayi).round().astype(int)
    return [ogeler[i] for i in sorted(set(indeksler.tolist()))]


def kareleri_sec(etiketler: dict[str, list[str]]) -> list[str]:
    """etiketler: kare adı → eşlenmiş satırlar. Seçilen kare adlarını sıralı döndürür."""
    videolar: dict[str, list[str]] = defaultdict(list)
    for ad in sorted(etiketler):
        m = AD.match(ad)
        if m:
            videolar[m.group(1)].append(ad)
    secilen = []
    for kareler in videolar.values():
        yayali = [k for k in kareler if any(s.startswith("0 ") for s in etiketler[k])]
        if yayali:
            secilen += esit_aralikli(yayali, KARE_SAYISI_YAYA)
        else:
            secilen += esit_aralikli([k for k in kareler if etiketler[k]], KARE_SAYISI)
    return sorted(secilen)


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ayr.add_argument("--zip", type=Path, required=True, help="frames_for_label.zip")
    ayr.add_argument("--hedef", type=Path, required=True, help="test-seti klasörü")
    a = ayr.parse_args(argv)

    h = hashlib.sha256()
    with a.zip.open("rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    if h.hexdigest() != ZIP_SHA256:
        raise SystemExit(f"SHA256 uyuşmuyor: {h.hexdigest()}")

    with zipfile.ZipFile(a.zip) as z:
        adlar = {Path(n).stem: n for n in z.namelist() if n.endswith(".txt")}
        etiketler = {k: etiket_esle(z.read(v).decode()) for k, v in adlar.items()}
        kareler = kareleri_sec(etiketler)
        for alt in ("goruntuler", "etiketler"):
            shutil.rmtree(a.hedef / alt, ignore_errors=True)
            (a.hedef / alt).mkdir(parents=True)
        for ad in kareler:
            veri = np.frombuffer(z.read(adlar[ad][:-4] + ".jpg"), np.uint8)
            g = cv2.imdecode(veri, cv2.IMREAD_COLOR)
            oran = EN_BUYUK_KENAR / max(g.shape[:2])
            g = cv2.resize(g, None, fx=oran, fy=oran, interpolation=cv2.INTER_AREA)
            yeni = ad.lower()
            cv2.imwrite(str(a.hedef / "goruntuler" / f"{yeni}.jpg"), g,
                        [cv2.IMWRITE_JPEG_QUALITY, 90])
            (a.hedef / "etiketler" / f"{yeni}.txt").write_text(
                "".join(s + "\n" for s in etiketler[ad]))
    (a.hedef / "siniflar.txt").write_text("insan\narac\n")
    sayac = [0, 0]
    for ad in kareler:
        for s in etiketler[ad]:
            sayac[int(s[0])] += 1
    print(f"{len(kareler)} görüntü; kutu: insan {sayac[0]}, arac {sayac[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
