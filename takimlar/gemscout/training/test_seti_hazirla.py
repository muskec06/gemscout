"""Open Images V7 doğrulama ve test bölümlerinden insan/araç test setini YOLO biçiminde hazırlar.

Kaynak: https://storage.googleapis.com/openimages/web/factsfigures_v7.html
Lisans: etiketler CC BY 4.0 (Google LLC); görüntüler CC BY 2.0 olarak listelenir ve her
görüntünün lisansı meta veriden ayrıca denetlenir. Görüntü başına atıf test-seti/atif.md'de.

Kurallar (CLAUDE.md, şartname md. 8, K-006):
- Yalnız lisansı CC BY 2.0 olan ve döndürme gerektirmeyen görüntüler.
- Çocuk (Boy/Girl) kutusu ya da etiketi, plaka kutusu, yakın plan yüz kutusu olan görüntü elenir.
- Hedef sınıflarda grup ya da tasvir (poster vb.) kutusu olan görüntü elenir; eşlemesi
  belirsiz araç alt sınıfı (Taxi, Ambulance, ...) olan görüntü elenir.
- Yazar adı kişi adı olabilecek görüntüler elenir (`takma_ad_mi`; repoda ad soyad bulunmaz).
- Gözle denetimde elenenler `test_seti_elenen.txt`'de (kimlik + neden): yüz/plaka/çocuk
  görünüyor, yazar adı yine de kişi adı, sahne uygunsuz.
- Seçim belirlenimcidir: aynı girdi aynı test setini verir.

Kullanım (takım klasöründen):
  python3 training/test_seti_hazirla.py --adaylar 80      # aday listesini basar
  python3 training/test_seti_hazirla.py --sayi 40         # test-seti/'ni yazar
"""

from __future__ import annotations

import argparse
import csv
import html
import os
import re
import shutil
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
# Yalnız doğrulama ve test bölümleri: modeli eğitmek için bu bölümler kullanılmaz.
BOLUMLER = ("validation", "test")
GCS = "https://storage.googleapis.com/openimages"
META_URL = {
    "kutular": GCS + "/v5/{b}-annotations-bbox.csv",
    "goruntuler": GCS + "/2018_04/{b}/{b}-images-with-rotation.csv",
    "etiketler": GCS + "/v5/{b}-annotations-human-imagelabels-boxable.csv",
}
GORUNTU_URL = "https://open-images-dataset.s3.amazonaws.com/{}/{}.jpg"
CC_BY_20 = "https://creativecommons.org/licenses/by/2.0/"

SINIFLAR = ("insan", "arac")
# Open Images etiketi → test seti sınıf numarası
HEDEF = {
    "/m/01g317": 0,  # Person
    "/m/04yx4": 0,  # Man
    "/m/03bt1vf": 0,  # Woman
    "/m/0k4j": 1,  # Car
    "/m/01bjv": 1,  # Bus
    "/m/07r04": 1,  # Truck
    "/m/0h2r6": 1,  # Van
    "/m/04_sv": 1,  # Motorcycle
}
COCUK = {"/m/01bl7v", "/m/05r655"}  # Boy, Girl
PLAKA = "/m/01jfm_"
YUZ = "/m/0dzct"
# Bu sınıflardan biri varsa insan/araç etiketleri eksik ya da belirsiz olabilir.
BELIRSIZ = {
    "/m/01prls",  # Land vehicle
    "/m/07yv9",  # Vehicle
    "/m/0pg52",  # Taxi
    "/m/012n7d",  # Ambulance
    "/m/01lcw4",  # Limousine
}
YAKIN_YUZ_ALANI = 0.0025  # görüntü alanına oran; üstü "yakın plan yüz" sayılır
EN_AZ_KUTU, EN_COK_KUTU = 1, 40
KUCUK_KUTU_ALANI = 0.01
# Sınıf başına en büyük kutu alanı oranı: yakın plan kişi (okunur yüz) ya da yakın plan araç
# (okunur plaka) olan sahne elenir; plaka gözle denetimde ayrıca aranır.
EN_BUYUK_HEDEF_ALANI = {0: 0.03, 1: 0.10}
EN_BUYUK_KENAR = 640  # küçük çözünürlük: uzak yüz/plaka okunamaz


def indir(url: str, hedef: Path) -> Path:
    if not hedef.exists():
        hedef.parent.mkdir(parents=True, exist_ok=True)
        gecici = hedef.with_suffix(hedef.suffix + ".tmp")
        with urllib.request.urlopen(url, timeout=120) as y, open(gecici, "wb") as f:
            shutil.copyfileobj(y, f)
        gecici.rename(hedef)
    return hedef


def meta_oku(onbellek: Path) -> tuple[dict, dict, set]:
    kutular: dict[str, list[dict]] = defaultdict(list)
    bilgi: dict[str, dict] = {}
    cocuk_etiketli: set[str] = set()
    for bolum in BOLUMLER:
        yollar = {}
        for ad, sablon in META_URL.items():
            url = sablon.format(b=bolum)
            yollar[ad] = indir(url, onbellek / url.rsplit("/", 1)[1])
        with open(yollar["kutular"], newline="") as f:
            for r in csv.DictReader(f):
                kutular[r["ImageID"]].append(r)
        with open(yollar["goruntuler"], newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                bilgi[r["ImageID"]] = r
        with open(yollar["etiketler"], newline="") as f:
            for r in csv.DictReader(f):
                if r["LabelName"] in COCUK and r["Confidence"] == "1":
                    cocuk_etiketli.add(r["ImageID"])
    return kutular, bilgi, cocuk_etiketli


def yazar(b: dict) -> str:
    return html.unescape(b["Author"]).strip()


def takma_ad_mi(ad: str) -> bool:
    """Yazar adı kişi adı değil, kullanıcı adı mı? (repoda ad soyad bulunmaz; şartname md. 8)

    Boşluksuz ve rakam/alt çizgi içeren ya da tamamen küçük harfli adlar kabul edilir;
    nokta/tireyle birleştirilmiş iki ad (ör. "ad.soyad") kabul edilmez.
    """
    if not ad or re.search(r"\s", ad) or re.search(r"[A-Za-z]{2,}[.-]+[A-Za-z]{2,}", ad):
        return False
    return bool(re.search(r"[0-9_]", ad)) or ad.islower()


def _alan(k: dict) -> float:
    return (float(k["XMax"]) - float(k["XMin"])) * (float(k["YMax"]) - float(k["YMin"]))


def uygun_mu(kimlik: str, kutular: list[dict], bilgi: dict, cocuk_etiketli: set) -> bool:
    b = bilgi.get(kimlik)
    if b is None or b["License"] != CC_BY_20 or b["Rotation"] != "0.0":
        return False
    if kimlik in cocuk_etiketli or not takma_ad_mi(yazar(b)):
        return False
    hedef_sayisi = 0
    for k in kutular:
        ad = k["LabelName"]
        if ad in COCUK or ad == PLAKA or ad in BELIRSIZ:
            return False
        if ad == YUZ and _alan(k) > YAKIN_YUZ_ALANI:
            return False
        if ad in HEDEF:
            if k["IsGroupOf"] == "1" or k["IsDepiction"] == "1":
                return False
            if _alan(k) > EN_BUYUK_HEDEF_ALANI[HEDEF[ad]]:
                return False
            hedef_sayisi += 1
    return EN_AZ_KUTU <= hedef_sayisi <= EN_COK_KUTU


def siralama_anahtari(kimlik: str, kutular: list[dict]) -> tuple:
    hedefler = [k for k in kutular if k["LabelName"] in HEDEF]
    siniflar = {HEDEF[k["LabelName"]] for k in hedefler}
    kucuk = sum(1 for k in hedefler if _alan(k) < KUCUK_KUTU_ALANI)
    # Önce araç içerenler (az bulunan sınıf), sonra iki sınıfı birden içerenler, sonra küçük
    # (uzak) nesnesi çok olanlar (hava görüşüne en yakın sahneler); eşitlikte kimlik sırası.
    return (-(1 in siniflar), -len(siniflar), -kucuk, kimlik)


def elenenleri_oku(yol: Path) -> dict[str, str]:
    elenen: dict[str, str] = {}
    if yol.exists():
        for satir in yol.read_text(encoding="utf-8").splitlines():
            satir = satir.split("#", 1)[0].strip()
            if satir:
                kimlik, _, neden = satir.partition(" ")
                elenen[kimlik] = neden.strip()
    return elenen


def yolo_satirlari(kutular: list[dict]) -> list[str]:
    satirlar = []
    for k in kutular:
        if k["LabelName"] not in HEDEF:
            continue
        x0, x1 = float(k["XMin"]), float(k["XMax"])
        y0, y1 = float(k["YMin"]), float(k["YMax"])
        satirlar.append(
            f"{HEDEF[k['LabelName']]} {(x0 + x1) / 2:.6f} {(y0 + y1) / 2:.6f} "
            f"{x1 - x0:.6f} {y1 - y0:.6f}"
        )
    return sorted(satirlar)


def goruntu_yaz(kaynak: Path, hedef: Path) -> tuple[int, int]:
    """En büyük kenarı EN_BUYUK_KENAR'a küçültüp JPEG (kalite 90) yazar; boyutu döndürür."""
    import cv2

    g = cv2.imread(str(kaynak), cv2.IMREAD_COLOR)
    if g is None:
        raise RuntimeError(f"görüntü okunamadı: {kaynak}")
    y, x = g.shape[:2]
    oran = EN_BUYUK_KENAR / max(x, y)
    if oran < 1:
        g = cv2.resize(g, (round(x * oran), round(y * oran)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(hedef), g, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return g.shape[1], g.shape[0]


def _md(metin: str) -> str:
    return metin.replace("|", "\\|").replace("\n", " ").strip()


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ayr.add_argument("--onbellek", type=Path, default=Path.home() / ".cache/gemscout/oi")
    ayr.add_argument("--cikti", type=Path, default=KOK / "test-seti")
    ayr.add_argument("--elenen", type=Path, default=KOK / "training/test_seti_elenen.txt")
    ayr.add_argument("--sayi", type=int, default=40)
    ayr.add_argument("--adaylar", type=int, default=0, help="yalnız ilk N adayı listele")
    a = ayr.parse_args(argv)

    kutular, bilgi, cocuk_etiketli = meta_oku(a.onbellek)
    uygun = [i for i, k in kutular.items() if uygun_mu(i, k, bilgi, cocuk_etiketli)]
    uygun.sort(key=lambda i: siralama_anahtari(i, kutular[i]))
    elenen = elenenleri_oku(a.elenen)
    print(f"uygun aday: {len(uygun)}; gözle elenen: {len(elenen)}", file=sys.stderr)

    if a.adaylar:
        for i in uygun[: a.adaylar]:
            durum = f"ELENDİ({elenen[i]})" if i in elenen else "-"
            print(i, siralama_anahtari(i, kutular[i])[:2], yazar(bilgi[i]), durum, sep="\t")
        return 0

    secilen = [i for i in uygun if i not in elenen][: a.sayi]
    if len(secilen) < a.sayi:
        print(f"yeterli aday yok: {len(secilen)}", file=sys.stderr)
        return 1

    for alt in ("goruntuler", "etiketler"):
        d = a.cikti / alt
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    (a.cikti / "siniflar.txt").write_text("\n".join(SINIFLAR) + "\n", encoding="utf-8")

    atif = [
        "# Test seti atıfları",
        "",
        "Kaynak: [Open Images V7](https://storage.googleapis.com/openimages/web/index.html) "
        "doğrulama ve test bölümleri. Kutu etiketleri Google LLC tarafından "
        "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) ile lisanslanmıştır; "
        "sınıflar insan/araç olarak birleştirildi ve YOLO biçimine çevrildi. Görüntüler "
        "[CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) lisanslıdır; en büyük "
        f"kenarı {EN_BUYUK_KENAR} piksele küçültülüp yeniden kodlandı. Üretim: "
        "`training/test_seti_hazirla.py`.",
        "",
        "| Dosya | Başlık | Yazar | Özgün sayfa | Lisans |",
        "| --- | --- | --- | --- | --- |",
    ]
    for n, i in enumerate(secilen, 1):
        kaynak = indir(GORUNTU_URL.format(bilgi[i]["Subset"], i), a.onbellek / "img" / f"{i}.jpg")
        goruntu_yaz(kaynak, a.cikti / "goruntuler" / f"{i}.jpg")
        (a.cikti / "etiketler" / f"{i}.txt").write_text(
            "\n".join(yolo_satirlari(kutular[i])) + "\n", encoding="utf-8"
        )
        b = bilgi[i]
        atif.append(
            f"| {i}.jpg | {_md(b['Title']) or '-'} | [{_md(yazar(b))}]({b['AuthorProfileURL']})"
            f" | [bağlantı]({b['OriginalLandingURL']}) | [CC BY 2.0]({CC_BY_20}) |"
        )
        print(f"\r{n}/{len(secilen)}", end="", file=sys.stderr)
    print(file=sys.stderr)
    (a.cikti / "atif.md").write_text("\n".join(atif) + "\n", encoding="utf-8")
    print(f"test seti yazıldı: {len(secilen)} görüntü → {os.path.relpath(a.cikti)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
