"""VisDrone2019-DET'i gemscout sınıflarına (insan, araç) çevirir: YOLO etiketleri + COCO JSON.

VisDrone yalnız eğitimde kullanılır; görüntüleri repoya ve test-seti/'ne girmez (K-007).
Not defteri (training/gemscout_egitim.ipynb) veriyi kendisi indirip bu betiği çalıştırır.

VisDrone satırı: x,y,w,h,skor,kategori,kesilme,örtülme. Kategoriler: 0 yok sayılan bölge,
1 pedestrian, 2 people, 3 bicycle, 4 car, 5 van, 6 truck, 7 tricycle, 8 awning-tricycle,
9 bus, 10 motor, 11 others.
- insan(0) = 1, 2; arac(1) = 4, 5, 6, 9, 10 (COCO eşlemesiyle uyumlu: car/truck/bus/motorcycle).
- 0 (yok sayılan bölge) ve skor 0 kutular: görüntüde gri (114) ile maskelenir, etiket olmaz.
- 3, 7, 8, 11: etiket olmaz, maskelenmez (bisiklet/üç teker COCO eşlemesinde de araç değil).

Kullanım:
  python3 training/visdrone_donustur.py --kaynak VisDrone2019-DET-train --hedef veri/train
Çıktı: hedef/images/*.jpg (maskeli), hedef/labels/*.txt (YOLO), hedef/coco.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

INSAN, ARAC = 0, 1
ESLEME = {1: INSAN, 2: INSAN, 4: ARAC, 5: ARAC, 6: ARAC, 9: ARAC, 10: ARAC}
MASKE_KATEGORI = 0
SINIF_ADLARI = ("insan", "arac")
MASKE_RENGI = 114


def satir_coz(satir: str) -> tuple[list[float], int, int] | None:
    """(x, y, w, h), skor, kategori; boş/bozuk satırda None."""
    p = [s for s in satir.strip().rstrip(",").split(",") if s != ""]
    if len(p) < 6:
        return None
    x, y, w, h = (float(v) for v in p[:4])
    return [x, y, w, h], int(p[4]), int(p[5])


def etiketleri_ayir(satirlar, genislik: int, yukseklik: int):
    """YOLO satırları, COCO kutuları ve maskelenecek bölgeler.

    Dönen: (yolo: list[str], kutular: list[(sinif, x, y, w, h)], maskeler: list[(x, y, w, h)])
    """
    yolo, kutular, maskeler = [], [], []
    for satir in satirlar:
        c = satir_coz(satir)
        if c is None:
            continue
        (x, y, w, h), skor, kat = c
        # Görüntü sınırına kırp
        x0, y0 = max(0.0, x), max(0.0, y)
        x1, y1 = min(float(genislik), x + w), min(float(yukseklik), y + h)
        if x1 <= x0 or y1 <= y0:
            continue
        if kat == MASKE_KATEGORI or (skor == 0 and kat in ESLEME):
            maskeler.append((x0, y0, x1 - x0, y1 - y0))
            continue
        if kat not in ESLEME:
            continue
        s = ESLEME[kat]
        kutular.append((s, x0, y0, x1 - x0, y1 - y0))
        yolo.append(
            f"{s} {(x0 + x1) / 2 / genislik:.6f} {(y0 + y1) / 2 / yukseklik:.6f} "
            f"{(x1 - x0) / genislik:.6f} {(y1 - y0) / yukseklik:.6f}"
        )
    return yolo, kutular, maskeler


def donustur(kaynak: Path, hedef: Path) -> dict:
    import cv2

    (hedef / "images").mkdir(parents=True, exist_ok=True)
    (hedef / "labels").mkdir(parents=True, exist_ok=True)
    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": i, "name": ad} for i, ad in enumerate(SINIF_ADLARI)],
    }
    sayac = {"goruntu": 0, "insan": 0, "arac": 0, "maske": 0}
    for g_yol in sorted((kaynak / "images").glob("*.jpg")):
        g = cv2.imread(str(g_yol))
        if g is None:
            print(f"okunamadı: {g_yol}", file=sys.stderr)
            continue
        yuk, gen = g.shape[:2]
        e_yol = kaynak / "annotations" / f"{g_yol.stem}.txt"
        satirlar = e_yol.read_text().splitlines() if e_yol.exists() else []
        yolo, kutular, maskeler = etiketleri_ayir(satirlar, gen, yuk)
        for x, y, w, h in maskeler:
            g[int(y) : int(y + h + 0.999), int(x) : int(x + w + 0.999)] = MASKE_RENGI
        cv2.imwrite(str(hedef / "images" / g_yol.name), g, [cv2.IMWRITE_JPEG_QUALITY, 95])
        metin = "\n".join(yolo) + ("\n" if yolo else "")
        (hedef / "labels" / f"{g_yol.stem}.txt").write_text(metin)
        gid = len(coco["images"])
        coco["images"].append({"id": gid, "file_name": g_yol.name, "width": gen, "height": yuk})
        for s, x, y, w, h in kutular:
            coco["annotations"].append({
                "id": len(coco["annotations"]), "image_id": gid, "category_id": s,
                "bbox": [round(x, 2), round(y, 2), round(w, 2), round(h, 2)],
                "area": round(w * h, 2), "iscrowd": 0,
            })
            sayac[SINIF_ADLARI[s]] += 1
        sayac["goruntu"] += 1
        sayac["maske"] += len(maskeler)
    with open(hedef / "coco.json", "w", encoding="utf-8") as f:
        json.dump(coco, f)
    return sayac


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ayr.add_argument("--kaynak", type=Path, required=True, help="VisDrone2019-DET-<bölüm> klasörü")
    ayr.add_argument("--hedef", type=Path, required=True)
    a = ayr.parse_args(argv)
    print(json.dumps(donustur(a.kaynak, a.hedef), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
