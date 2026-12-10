"""Test seti ile eğitim görüntüleri arasında yakın kopya olmadığını denetler (algısal özet).

İki aşama: 64 bitlik ortalama özette (aHash, 8×8 gri) en yakın eğitim görüntüsü ESIK içindeyse
aday olur; aday 256 bitlik fark özetiyle (dHash, 17×16 yatay gradyan) de DHASH_ESIK içindeyse
çakışma sayılır ve 1 ile çıkılır. dHash, düz alanlarda (gökyüzü, yol) aHash'in verdiği yanlış
alarmları eler; yeniden boyutlanmış ya da sıkıştırılmış gerçek kopyalar iki aşamayı da geçer.
Kullanım: python3 training/ayrim_denetle.py --test test-seti/goruntuler --egitim veri/train/images
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

ESIK = 5  # aHash: ≤ 5 bit fark aday
DHASH_ESIK = 26  # dHash: 256 bitin ≤ %10'u farklıysa kopya
UZANTILAR = (".jpg", ".jpeg", ".png")


def ahash(yol: Path) -> int:
    import cv2

    g = cv2.imread(str(yol), cv2.IMREAD_GRAYSCALE)
    if g is None:
        raise ValueError(f"okunamadı: {yol}")
    k = cv2.resize(g, (8, 8), interpolation=cv2.INTER_AREA).astype(np.float64)
    bitler = (k > k.mean()).flatten()
    return int("".join("1" if b else "0" for b in bitler), 2)


def dhash(yol: Path) -> np.ndarray:
    import cv2

    g = cv2.imread(str(yol), cv2.IMREAD_GRAYSCALE)
    k = cv2.resize(g, (17, 16), interpolation=cv2.INTER_AREA).astype(np.int16)
    return (k[:, 1:] > k[:, :-1]).flatten()


def ozetler(klasor: Path) -> dict[str, int]:
    return {
        y.name: ahash(y) for y in sorted(Path(klasor).rglob("*")) if y.suffix.lower() in UZANTILAR
    }


def en_yakin(test: dict[str, int], egitim: dict[str, int]) -> list[tuple[int, str, str]]:
    """Her test görüntüsü için (uzaklık, test, eğitim) en yakın eşleşme."""
    if not egitim:
        return []
    e_ad = list(egitim)
    e_ozet = np.array([egitim[a] for a in e_ad], dtype=np.uint64)
    sonuc = []
    for ad, o in test.items():
        x = np.bitwise_xor(e_ozet, np.uint64(o))
        uzak = np.array([bin(int(v)).count("1") for v in x])
        j = int(np.argmin(uzak))
        sonuc.append((int(uzak[j]), ad, e_ad[j]))
    return sorted(sonuc)


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ayr.add_argument("--test", type=Path, required=True)
    ayr.add_argument("--egitim", type=Path, required=True, nargs="+")
    a = ayr.parse_args(argv)
    test = ozetler(a.test)
    egitim: dict[str, int] = {}
    for k in a.egitim:
        egitim.update({f"{k.name}/{ad}": o for ad, o in ozetler(k).items()})
    eslesme = en_yakin(test, egitim)
    yollar = {f"{k.name}/{y.name}": y for k in a.egitim for y in Path(k).rglob("*")}
    t_yol = {y.name: y for y in Path(a.test).rglob("*")}
    cakisan = []
    for e in eslesme:
        if e[0] > ESIK:
            continue
        fark = int(np.count_nonzero(dhash(t_yol[e[1]]) != dhash(yollar[e[2]])))
        if fark <= DHASH_ESIK:
            cakisan.append(e)
        else:
            print(json.dumps({"aday_elendi": list(e), "dhash_fark": fark}, ensure_ascii=False))
    print(json.dumps({"test": len(test), "egitim": len(egitim), "esik": ESIK,
                      "dhash_esik": DHASH_ESIK,
                      "en_kucuk_uzaklik": eslesme[0][0] if eslesme else None,
                      "cakisan": [list(e) for e in cakisan[:10]]}, ensure_ascii=False))
    return 1 if cakisan else 0


if __name__ == "__main__":
    raise SystemExit(main())
