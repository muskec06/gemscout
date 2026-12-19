"""Kare kaynakları ve canlı çıkarım döngüsü (faz-3/01); kamera kartta denenir."""

import json
from pathlib import Path

import cv2
import numpy as np

from gemscout.__main__ import main
from gemscout.kaynak import kareler, tur_belirle
from gemscout.tespit import Dedektor
from gemscout.uygulama import Ozet, calistir

GORUNTULER = Path(__file__).resolve().parents[1] / "test-seti" / "goruntuler"


def _video(yol: Path, n: int = 4) -> Path:
    yaz = cv2.VideoWriter(str(yol), cv2.VideoWriter_fourcc(*"MJPG"), 10, (320, 180))
    for i in range(n):
        yaz.write(np.full((180, 320, 3), 40 * i, np.uint8))
    yaz.release()
    return yol


def test_tur_belirle(tmp_path):
    assert tur_belirle("0") == "kamera"
    assert tur_belirle("/dev/video2") == "kamera"
    assert tur_belirle("gst:v4l2src ! appsink") == "gstreamer"
    assert tur_belirle(str(tmp_path)) == "klasor"
    assert tur_belirle(str(tmp_path / "a.mp4")) == "video"


def test_klasor_sirali_ve_sinirli(tmp_path):
    for ad in ["b.jpg", "a.png", "not.txt"]:
        if ad.endswith(".txt"):
            (tmp_path / ad).write_text("")
        else:
            cv2.imwrite(str(tmp_path / ad), np.full((8, 8, 3), ord(ad[0]), np.uint8))
    k = list(kareler(str(tmp_path)))
    assert [x.no for x in k] == [0, 1]
    assert k[0].goruntu[0, 0, 0] == ord("a")
    assert len(list(kareler(str(tmp_path), en_cok=1))) == 1


def test_video_kaynagi(tmp_path):
    k = list(kareler(str(_video(tmp_path / "v.avi"))))
    assert len(k) == 4 and k[0].goruntu.shape == (180, 320, 3)
    assert all(x.yakalama_ms >= 0 for x in k)


def test_ozet_istatistikleri():
    o = Ozet(saglayici="CPUExecutionProvider", parcalar="2x1")
    for ms in [10.0, 20.0, 30.0]:
        o.ekle("toplam", ms)
    d = o.sozluk()
    assert d["kare_sayisi"] == 3 and d["toplam_ort_ms"] == 20.0 and d["toplam_p95_ms"] == 29.0


def test_uctan_uca_klasor(tmp_path):
    d = calistir(str(GORUNTULER), Dedektor(parcalar=(2, 1)), kare_sayisi=3,
                 ozet_yolu=tmp_path / "ozet.json", sessiz=True, iz_yolu=tmp_path / "iz.csv")
    assert d["kare_sayisi"] == 3 and d["tespit_sayisi"] > 0 and d["iz_sayisi"] > 0
    satirlar = (tmp_path / "iz.csv").read_text().splitlines()
    assert satirlar[0] == "kare,iz_no,sinif,x1,y1,x2,y2,skor" and len(satirlar) > 1
    assert d["parcalar"] == "2x1" and d["model_ort_ms"] > 0
    assert json.loads((tmp_path / "ozet.json").read_text())["kare_sayisi"] == 3


def test_komut_satiri(tmp_path, capsys):
    video = str(_video(tmp_path / "v.avi", 2))
    assert main(["calistir", "--kaynak", video, "--parcalar", "1x1"]) == 0
    assert json.loads(capsys.readouterr().out.strip().splitlines()[-1])["kare_sayisi"] == 2


def test_onden_oku_sira_ve_canli_atma():
    import time as _t

    from gemscout.kaynak import Kare
    from gemscout.uygulama import ArkaIsci, onden_oku

    def kaynak(n):
        for i in range(n):
            yield Kare(no=i, zaman=0.0, goruntu=np.zeros((2, 2, 3), np.uint8), yakalama_ms=0.0)

    assert [k.no for k in onden_oku(kaynak(20), derinlik=2)] == list(range(20))
    canli = []
    for k in onden_oku(kaynak(50), derinlik=1, canli=True):
        canli.append(k.no)
        _t.sleep(0.002)
    assert canli[-1] == 49 and canli == sorted(canli)

    sira = []
    isci = ArkaIsci()
    for i in range(10):
        isci.ver(lambda i=i: sira.append(i))
    isci.kapat()
    assert sira == list(range(10))


def test_paralel_hat_siraliyla_ayni_ve_erken_kapanir():
    import threading

    from gemscout.kaynak import Kare
    from gemscout.tespit import Dedektor
    from gemscout.uygulama import isle

    class Oturum:
        saglayici = "sahte"

        def calistir(self, x):  # girdiye bağlı tek kutu: sıra karışırsa sonuç değişir
            v = float(x[0, 0, 0, 0])
            return np.array([[[v, 10, v + 40, 50, 0.9]]], np.float32), np.array([[1]])

    def kosu(paralel, en_cok=None):
        kareler = (Kare(i, 0.0, np.full((72, 128, 3), 3 * i, np.uint8), 0.0) for i in range(30))
        d = Dedektor(oturum=Oturum(), esleme={1: 1}, girdi_boyutu=64, parcalar=(2, 1))
        hat, cikti = isle(kareler, d, paralel=paralel), []
        for s in hat:
            cikti.append((s.kare.no, s.tespitler, s.izler))
            if len(cikti) == en_cok:
                break
        hat.close()
        return cikti

    sirali, paralel = kosu(False), kosu(True)
    assert [s[0] for s in paralel] == list(range(30))
    for a, b in zip(sirali, paralel, strict=True):
        assert np.array_equal(a[1], b[1]) and np.array_equal(a[2], b[2])
    once = threading.active_count()
    assert len(kosu(True, en_cok=3)) == 3
    assert threading.active_count() <= once  # erken çıkışta iş parçacığı kalmaz
