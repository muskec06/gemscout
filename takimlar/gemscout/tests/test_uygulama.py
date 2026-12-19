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


def test_donusumlu_varsayilani_kaynaga_gore(tmp_path, monkeypatch):
    import gemscout.tespit
    import gemscout.uygulama

    secilen = []
    monkeypatch.setattr(gemscout.tespit, "Dedektor", lambda *a, **k: secilen.append(k["donusumlu"]))
    monkeypatch.setattr(gemscout.uygulama, "calistir", lambda *a, **k: {})
    for ek in ([str(tmp_path)], ["/dev/video2"], ["v.mp4"], ["v.mp4", "--tam-tarama"],
               [str(tmp_path), "--donusumlu"]):
        assert main(["calistir", "--kaynak", *ek]) == 0
    assert secilen == [False, True, True, False, True]


def test_ekran_ayni_is_parcaciginda_acilir_kapanir_ve_tusla_durur(tmp_path, monkeypatch):
    import threading

    import gemscout.cizim

    cagri = []

    class Sahte:
        kapatildi = False

        def goster(self, g):
            cagri.append(("goster", threading.get_ident()))
            self.kapatildi = True  # kullanıcı Esc'ye bastı

        def kapat(self):
            cagri.append(("kapat", threading.get_ident()))

    class Oturum:
        saglayici = "sahte"

        def calistir(self, x):
            return np.array([[[10, 10, 50, 50, 0.9]]], np.float32), np.array([[1]])

    monkeypatch.setattr(gemscout.cizim, "Ekran", Sahte)
    d = calistir(str(GORUNTULER), Dedektor(oturum=Oturum(), girdi_boyutu=64, esleme={1: 1}),
                 sessiz=True, ekran=True, video_yolu=tmp_path / "v.mp4")
    assert d["kare_sayisi"] < len(list(GORUNTULER.iterdir()))
    assert cagri[-1][0] == "kapat" and len({t for _, t in cagri}) == 1


def test_arka_isci_mesgulse_izleme_isi_atlanir():
    import threading

    from gemscout.uygulama import ArkaIsci

    birak, basladi, yapilan = threading.Event(), threading.Event(), []
    isci = ArkaIsci(derinlik=1)
    isci.ver(lambda: (basladi.set(), birak.wait(5)))
    assert basladi.wait(5)
    isci.ver(lambda: yapilan.append("kuyrukta"), atla=True)
    isci.ver(lambda: yapilan.append("atlandi"), atla=True)  # beklemeden döner
    birak.set()
    isci.ver(lambda: yapilan.append("beklenen"))
    isci.kapat()
    assert yapilan == ["kuyrukta", "beklenen"]


class _SahteEkran:
    kapatildi = False

    def goster(self, g):
        self.kapatildi = True

    def kapat(self):
        pass


def test_izleme_sureci_gosterir_ve_hatayi_iletir():
    import multiprocessing
    import threading

    import pytest

    import gemscout.cizim as cizim

    # Pencere açmadan: döngü iş parçacığında, sahte ekranla koşar.
    izleme = cizim.IzlemeSureci.__new__(cizim.IzlemeSureci)
    izleme._kanal, uzak = multiprocessing.Pipe()
    izleme._bellek, izleme.kapatildi = None, False
    eski, cizim.Ekran = cizim.Ekran, _SahteEkran
    try:
        is_ = threading.Thread(target=cizim._izleme_dongusu, args=(uzak, {"saglayici": "sahte"}))
        is_.start()
        izleme._yanit()
        g = np.zeros((120, 160, 3), np.uint8)
        assert izleme.goster(g, np.empty((0, 7)), 1.0) > 0 and izleme.kapatildi
        with pytest.raises(RuntimeError):
            izleme.goster(g, None, 1.0)
        is_.join(5)
        assert not is_.is_alive()
    finally:
        cizim.Ekran = eski
        izleme._bellegi_birak()


def test_coz_sirayi_korur_bozuk_kareyi_atlar():
    import cv2

    from gemscout.kaynak import Kare, coz

    ham = [cv2.imencode(".png", np.full((8, 8, 3), i, np.uint8))[1] for i in range(3)]
    ham.insert(1, np.arange(50, dtype=np.uint8))
    akis = [Kare(no=i, zaman=0.0, goruntu=h, yakalama_ms=1.0, sikisik=True)
            for i, h in enumerate(ham)]
    akis.append(Kare(no=4, zaman=0.0, goruntu=np.full((8, 8, 3), 9, np.uint8), yakalama_ms=1.0))
    k = list(coz(iter(akis)))
    assert [(x.no, int(x.goruntu[0, 0, 0]), x.sikisik) for x in k] == [
        (0, 0, False), (2, 1, False), (3, 2, False), (4, 9, False)]
    assert k[0].yakalama_ms > 1.0 and k[-1].yakalama_ms == 1.0
