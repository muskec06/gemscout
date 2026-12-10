"""training/visdrone_donustur.py ve ayrim_denetle.py (sentetik örnekler, ağ gerektirmez)."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "training"))

import ayrim_denetle as ad  # noqa: E402
import visdrone_donustur as vd  # noqa: E402

SATIRLAR = [
    "10,20,30,40,1,1,0,0",  # pedestrian → insan
    "100,50,20,10,1,4,0,1",  # car → arac
    "0,0,50,50,0,0,0,0",  # yok sayılan bölge → maske
    "60,60,10,10,0,6,0,0",  # skor 0 truck → maske
    "70,70,10,10,1,3,0,0",  # bicycle → atılır
    "190,90,20,20,1,9,0,0",  # bus, sınırdan taşan → kırpılır
    "",
]


def test_etiket_ayirma():
    yolo, kutular, maskeler = vd.etiketleri_ayir(SATIRLAR, 200, 100)
    assert [k[0] for k in kutular] == [0, 1, 1]
    assert yolo[0] == "0 0.125000 0.400000 0.150000 0.400000"
    assert kutular[2] == (1, 190.0, 90.0, 10.0, 10.0)
    assert maskeler == [(0.0, 0.0, 50.0, 50.0), (60.0, 60.0, 10.0, 10.0)]


def test_donustur_uctan_uca(tmp_path):
    cv2 = pytest.importorskip("cv2")
    k = tmp_path / "VisDrone2019-DET-train"
    (k / "images").mkdir(parents=True)
    (k / "annotations").mkdir()
    cv2.imwrite(str(k / "images" / "a.jpg"), np.full((100, 200, 3), 255, np.uint8))
    (k / "annotations" / "a.txt").write_text("\n".join(SATIRLAR))
    sayac = vd.donustur(k, tmp_path / "out")
    assert sayac == {"goruntu": 1, "insan": 1, "arac": 2, "maske": 2}
    coco = json.loads((tmp_path / "out" / "coco.json").read_text())
    assert [c["name"] for c in coco["categories"]] == ["insan", "arac"]
    assert coco["annotations"][1]["bbox"] == [100.0, 50.0, 20.0, 10.0]
    g = cv2.imread(str(tmp_path / "out" / "images" / "a.jpg"))
    assert abs(int(g[25, 25, 0]) - 114) <= 3  # maskelenmiş
    assert int(g[90, 150, 0]) > 240  # dokunulmamış


def test_parca_baslangiclari_ve_kesik_kutu():
    assert vd.baslangiclar(100, 640) == [0]
    assert vd.baslangiclar(1360, 640) == [0, 512, 720]
    icerde, kesik = vd.parca_kutulari(
        [(0, 10, 10, 20, 20), (1, 95, 10, 20, 20), (1, 85, 50, 20, 20)], 0, 0, 100, 100)
    assert icerde == [(0, 10, 10, 20, 20), (1, 85, 50, 15, 20)]  # %75 görünür kalır
    assert kesik == [(95, 10, 5, 20)]  # %25 görünür → maskelenir


def test_donustur_parcali(tmp_path):
    cv2 = pytest.importorskip("cv2")
    k = tmp_path / "VisDrone2019-DET-train"
    (k / "images").mkdir(parents=True)
    (k / "annotations").mkdir()
    cv2.imwrite(str(k / "images" / "a.jpg"), np.full((100, 200, 3), 255, np.uint8))
    (k / "annotations" / "a.txt").write_text("\n".join(SATIRLAR))
    sayac = vd.donustur(k, tmp_path / "out", parca=100)
    adlar = sorted(p.name for p in (tmp_path / "out" / "images").iterdir())
    assert adlar == ["a_0_0.jpg", "a_100_0.jpg", "a_80_0.jpg"]  # başlangıçlar 0, 80, 100
    assert sayac["goruntu"] == 3


def test_ayrim_yakin_kopya_bulur(tmp_path):
    cv2 = pytest.importorskip("cv2")
    rng = np.random.default_rng(0)
    for klasor in ("test", "egitim"):
        (tmp_path / klasor).mkdir()
    # Gerçek görüntüye benzer düşük frekanslı içerik: 8×8 rastgele desen büyütülür.
    a, b = (cv2.resize((rng.random((8, 8, 3)) * 255).astype(np.uint8), (64, 64),
                       interpolation=cv2.INTER_NEAREST) for _ in range(2))
    cv2.imwrite(str(tmp_path / "test" / "a.png"), a)
    cv2.imwrite(str(tmp_path / "egitim" / "b.png"), b)
    argv = ["--test", str(tmp_path / "test"), "--egitim", str(tmp_path / "egitim")]
    assert ad.main(argv) == 0
    cv2.imwrite(str(tmp_path / "egitim" / "a_kopya.png"), cv2.GaussianBlur(a, (3, 3), 0))
    assert ad.main(argv) == 1


def test_ayrim_duz_alan_yanlis_alarmi_elenir(tmp_path):
    cv2 = pytest.importorskip("cv2")
    for klasor in ("test", "egitim"):
        (tmp_path / klasor).mkdir()
    duz = np.full((160, 170, 3), 50, np.uint8)
    duz[:, :80] = 200
    serit = duz.copy()
    for x in range(0, 80, 20):  # sol yarıda 10 px'lik şeritler: ortalama yine 200
        serit[:, x : x + 10] = 150
        serit[:, x + 10 : x + 20] = 250
    cv2.imwrite(str(tmp_path / "test" / "a.png"), serit)
    cv2.imwrite(str(tmp_path / "egitim" / "b.png"), duz)
    assert ad.ahash(tmp_path / "test" / "a.png") == ad.ahash(tmp_path / "egitim" / "b.png")
    argv = ["--test", str(tmp_path / "test"), "--egitim", str(tmp_path / "egitim")]
    assert ad.main(argv) == 0  # aHash aynı, dHash farklı → kopya değil
