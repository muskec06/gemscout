"""VisDrone2019-DET'i gemscout sınıflarına (insan, araç) çevirir: YOLO etiketleri + COCO JSON.

VisDrone yalnız eğitimde kullanılır; görüntüleri repoya ve test-seti/'ne girmez (K-007).
Not defteri (training/gemscout_egitim.ipynb) veriyi kendisi indirip bu betiği çalıştırır.

VisDrone satırı: x,y,w,h,skor,kategori,kesilme,örtülme. Kategoriler: 0 yok sayılan bölge,
1 pedestrian, 2 people, 3 bicycle, 4 car, 5 van, 6 truck, 7 tricycle, 8 awning-tricycle,
9 bus, 10 motor, 11 others.
- insan(0) = 1, 2; arac(1) = 4, 5, 6, 9, 10 (COCO eşlemesiyle uyumlu: car/truck/bus/motorcycle).
- 0 (yok sayılan bölge) ve skor 0 kutular: görüntüde gri (114) ile maskelenir, etiket olmaz.
- 3, 7, 8, 11: etiket olmaz, maskelenmez (bisiklet/üç teker COCO eşlemesinde de araç değil).

Parçalama (--parca N, K-027): görüntü küçültülmeden N×N örtüşen (%20) parçalara bölünür; küçük
nesneler eğitimde çıkarımdaki parçalı taramayla benzer ölçekte görülür. Parça sınırında görünür
kısmı %40'ın altında kalan kutu etiketlenmez, görünen kısmı maskelenir; etiketsiz parça atılır.

Kullanım:
  python3 training/visdrone_donustur.py --kaynak VisDrone2019-DET-train --hedef veri/train
  (parçalı: sonuna --parca 640)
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
ORTUSME = 0.2
EN_AZ_GORUNUR = 0.4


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


def baslangiclar(uzunluk: int, boyut: int, ortusme: float = ORTUSME) -> list[int]:
    """Bir eksende parça başlangıçları: adım boyut*(1-ortusme), son parça kenara dayanır."""
    if uzunluk <= boyut:
        return [0]
    adim = int(boyut * (1 - ortusme))
    bas = list(range(0, uzunluk - boyut, adim))
    return bas + [uzunluk - boyut]


def parca_kutulari(kutular, x0: int, y0: int, gen: int, yuk: int):
    """Parçaya düşen kutular (parça koordinatında) ve maskelenecek kesik kutular."""
    icerde, kesik = [], []
    for s, x, y, w, h in kutular:
        a0, b0 = max(x, x0), max(y, y0)
        a1, b1 = min(x + w, x0 + gen), min(y + h, y0 + yuk)
        if a1 <= a0 or b1 <= b0:
            continue
        kutu = (a0 - x0, b0 - y0, a1 - a0, b1 - b0)
        if (a1 - a0) * (b1 - b0) >= EN_AZ_GORUNUR * w * h:
            icerde.append((s, *kutu))
        else:
            kesik.append(kutu)
    return icerde, kesik


def _yaz(hedef: Path, ad: str, g, kutular, coco: dict, sayac: dict) -> None:
    import cv2

    yuk, gen = g.shape[:2]
    cv2.imwrite(str(hedef / "images" / f"{ad}.jpg"), g, [cv2.IMWRITE_JPEG_QUALITY, 95])
    yolo = [f"{s} {(x + w / 2) / gen:.6f} {(y + h / 2) / yuk:.6f} {w / gen:.6f} {h / yuk:.6f}"
            for s, x, y, w, h in kutular]
    (hedef / "labels" / f"{ad}.txt").write_text("\n".join(yolo) + ("\n" if yolo else ""))
    gid = len(coco["images"])
    coco["images"].append({"id": gid, "file_name": f"{ad}.jpg", "width": gen, "height": yuk})
    for s, x, y, w, h in kutular:
        coco["annotations"].append({
            "id": len(coco["annotations"]), "image_id": gid, "category_id": s,
            "bbox": [round(x, 2), round(y, 2), round(w, 2), round(h, 2)],
            "area": round(w * h, 2), "iscrowd": 0,
        })
        sayac[SINIF_ADLARI[s]] += 1
    sayac["goruntu"] += 1


def _maskele(g, kutular) -> None:
    for x, y, w, h in kutular:
        g[int(y) : int(y + h + 0.999), int(x) : int(x + w + 0.999)] = MASKE_RENGI


def donustur(kaynak: Path, hedef: Path, parca: int = 0) -> dict:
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
        _, kutular, maskeler = etiketleri_ayir(satirlar, gen, yuk)
        _maskele(g, maskeler)
        sayac["maske"] += len(maskeler)
        if not parca:
            _yaz(hedef, g_yol.stem, g, kutular, coco, sayac)
            continue
        for y0 in baslangiclar(yuk, parca):
            for x0 in baslangiclar(gen, parca):
                pg, py = min(parca, gen - x0), min(parca, yuk - y0)
                icerde, kesik = parca_kutulari(kutular, x0, y0, pg, py)
                if not icerde:
                    continue
                p = g[y0 : y0 + py, x0 : x0 + pg].copy()
                _maskele(p, kesik)
                _yaz(hedef, f"{g_yol.stem}_{x0}_{y0}", p, icerde, coco, sayac)
    with open(hedef / "coco.json", "w", encoding="utf-8") as f:
        json.dump(coco, f)
    return sayac


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ayr.add_argument("--kaynak", type=Path, required=True, help="VisDrone2019-DET-<bölüm> klasörü")
    ayr.add_argument("--hedef", type=Path, required=True)
    ayr.add_argument("--parca", type=int, default=0,
                     help="parça boyutu (piksel); 0 = parçalama yok")
    a = ayr.parse_args(argv)
    print(json.dumps(donustur(a.kaynak, a.hedef, a.parca), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
