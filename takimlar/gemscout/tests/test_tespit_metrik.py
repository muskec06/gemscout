"""mAP hesabı (bilinen sonuçlu sentetik örnekler), NMS, son işleme ve letterbox."""

import numpy as np
import pytest

from gemscout.metrik import tespit_metrikleri
from gemscout.tespit import (
    HAZIR_MODEL,
    Dedektor,
    _dikis_birlestir,
    iou_matrisi,
    nms,
    parca_kutulari,
)
from gemscout.veri import letterbox, yolo_etiket_oku

G = np.array([[0, 10, 10, 50, 50]], float)  # sinif, x1, y1, x2, y2


def _t(*satirlar):
    return np.array(satirlar, float).reshape(-1, 6)


def test_kusursuz_tahmin():
    m = tespit_metrikleri([_t([10, 10, 50, 50, 0.9, 0])], [G], 2)
    assert m["map_50"] == pytest.approx(1.0)
    assert m["map_50_95"] == pytest.approx(1.0)
    assert m["ap_50_sinif"] == [1.0, None]  # sınıf 1'in gerçeği yok → ortalamaya girmez
    assert (m["precision"], m["recall"]) == (1.0, 1.0)


def test_once_yanlis_sonra_dogru():
    # Skoru yüksek FP, sonra TP: kesinlik zarfı her geri çağırma noktasında 0.5.
    t = _t([100, 100, 140, 140, 0.9, 0], [10, 10, 50, 50, 0.8, 0])
    m = tespit_metrikleri([t], [G], 1)
    assert m["map_50"] == pytest.approx(0.5)
    assert m["precision"] == pytest.approx(0.5)


def test_yarim_geri_cagirma():
    g = np.array([[0, 10, 10, 50, 50], [0, 100, 100, 140, 140]], float)
    m = tespit_metrikleri([_t([10, 10, 50, 50, 0.9, 0])], [g], 1)
    assert m["map_50"] == pytest.approx(51 / 101)
    assert m["recall"] == pytest.approx(0.5)


def test_iou_esiklerine_gore_map_50_95():
    # IoU = 0.6 → 0.50, 0.55, 0.60 eşiklerinde TP; 10 eşikten 3'ü.
    g = np.array([[0, 0, 0, 100, 100]], float)
    m = tespit_metrikleri([_t([0, 0, 100, 60, 0.9, 0])], [g], 1)
    assert iou_matrisi(np.array([[0, 0, 100, 60.0]]), g[:, 1:])[0, 0] == pytest.approx(0.6)
    assert m["map_50"] == pytest.approx(1.0)
    assert m["map_50_95"] == pytest.approx(0.3)


def test_yanlis_sinif_dogru_sayilmaz_ve_skor_esigi():
    m = tespit_metrikleri([_t([10, 10, 50, 50, 0.9, 1])], [G], 2)
    assert m["map_50"] == pytest.approx(0.0)
    m = tespit_metrikleri([_t([10, 10, 50, 50, 0.1, 0])], [G], 1)
    assert m["map_50"] == pytest.approx(1.0)
    assert m["recall"] == 0.0  # 0.3 eşiğinin altında


def test_nms():
    k = np.array([[0, 0, 10, 10], [1, 1, 10, 10], [20, 20, 30, 30]], float)
    assert nms(k, np.array([0.9, 0.8, 0.7]), 0.65).tolist() == [0, 2]


class _SahteOturum:
    def ek_metrikler(self):
        return {}


def test_son_isleme_eslemesi_ve_cift_kutu():
    d = Dedektor(HAZIR_MODEL, oturum=_SahteOturum())
    dets = np.array([[10, 10, 50, 50, 0.9], [11, 11, 50, 50, 0.6], [0, 0, 5, 5, 0.8]], np.float32)
    etiket = np.array([2, 7, 16])  # car, truck (aynı nesne), dog (atılır)
    t = d.son_isle(dets, etiket, 0.5, (200, 200, 3))
    assert t.shape == (1, 6)
    assert t[0].tolist() == pytest.approx([20, 20, 100, 100, 0.9, 1])


def test_kimlik_eslemesi_gemscout_modeli():
    d = Dedektor("model/yolox_tiny_lite_gemscout.onnx", oturum=_SahteOturum())
    dets = np.array([[[10, 10, 50, 50, 0.9], [0, 0, 5, 5, 0.8]]], np.float32)  # [1, N, 5]
    t = d.son_isle(dets, np.array([[1, 0]]), 1.0, (200, 200, 3))
    assert t[:, 5].tolist() == [1, 0]
    assert Dedektor(oturum=_SahteOturum()).esleme == {0: 0, 1: 1}  # varsayılan: ince ayarlı
    assert Dedektor(HAZIR_MODEL, oturum=_SahteOturum()).esleme[2] == 1  # hazır model: COCO


def test_letterbox_ve_etiket(tmp_path):
    g = np.zeros((100, 200, 3), np.uint8)
    tensor, oran = letterbox(g, 416)
    assert tensor.shape == (1, 3, 416, 416) and tensor.dtype == np.float32
    assert oran == pytest.approx(2.08)
    assert tensor[0, 0, 300, 0] == 114  # alt dolgu
    yol = tmp_path / "e.txt"
    yol.write_text("1 0.5 0.5 0.2 0.4\n")
    assert yolo_etiket_oku(yol, 200, 100).tolist() == [[1, 80, 30, 120, 70]]


def test_parca_kutulari():
    assert parca_kutulari((360, 640, 3), (1, 1), 0.2) == [(0, 0, 640, 360)]
    k = parca_kutulari((360, 640, 3), (2, 1), 0.2)
    assert k == [(0, 0, 356, 360), (284, 0, 640, 360)]  # ~%20 örtüşme, kenarlar tam
    assert len(parca_kutulari((360, 640, 3), (3, 2), 0.2)) == 6


class _ParcaOturum:
    """Her parçada parçanın sol üstünde 10×10 araç kutusu döndürür."""

    def ek_metrikler(self):
        return {}

    def calistir(self, tensor):
        return np.array([[[0, 0, 10, 10, 0.9]]], np.float32), np.array([[1]])


def test_parcali_tespit_koordinat_ve_birlestirme():
    d = Dedektor(oturum=_ParcaOturum(), parcalar=(2, 1), ortusme=0.2)
    t, _ = d.tespit_et(np.zeros((360, 640, 3), np.uint8))
    # oran = 416/360; kutu 10/oran ≈ 8.65 px; ikinci parça x0 = 284'e kaydırılır
    assert t.shape == (2, 6)
    assert sorted(t[:, 0].round(1).tolist()) == [0.0, 284.0]


SOL, SAG = (0, 0, 656, 720), (624, 0, 1280, 720)  # 1280×720, 2×1, %5


def _dikis(a, b, eksen=0, bolgeler=(SOL, SAG)):
    t = _dikis_birlestir(np.array(a, float).reshape(-1, 6), bolgeler[0],
                         np.array(b, float).reshape(-1, 6), bolgeler[1], eksen)
    return sorted(t.tolist())


def test_dikis_iki_parcada_da_kesik_nesne_tek_kutu_olur():
    # Canlı görülen durum: araç 612–688; sol parça 656'da, sağ parça 624'te keser.
    t = _dikis([[612, 200, 656, 260, 0.6, 1]], [[624, 198, 688, 262, 0.8, 1]])
    assert t == [[612, 198, 688, 262, 0.8, 1]]
    ust, alt = (0, 0, 640, 369), (0, 351, 640, 720)
    t = _dikis([[100, 300, 150, 368, 0.7, 1]], [[101, 351, 150, 420, 0.5, 1]], 1, (ust, alt))
    assert t == [[100, 300, 150, 420, 0.7, 1]]


def test_dikis_yalniz_biri_kesikse_butun_olan_kalir():
    butun, kesik = [629, 100, 700, 150, 0.5, 1], [630, 101, 655, 150, 0.9, 1]
    assert _dikis([kesik], [butun]) == [[629, 100, 700, 150, 0.9, 1]]


def test_dikis_farkli_nesneler_birlesmez():
    ust, alt = [612, 100, 656, 150, 0.6, 1], [624, 160, 688, 210, 0.8, 1]
    insan = [624, 100, 688, 150, 0.8, 0]
    uzak = [900, 100, 950, 150, 0.8, 1]
    sol, sag = [600, 300, 640, 340, 0.7, 1], [642, 300, 700, 340, 0.7, 1]  # yan yana iki araç
    for a, b in (([ust], [alt]), ([ust], [insan]), ([ust], [uzak]), ([sol], [sag]), ([ust], [])):
        assert _dikis(a, b) == sorted(a + b)


class _SayacOturum(_ParcaOturum):
    def __init__(self):
        self.cagri = 0

    def calistir(self, tensor):
        self.cagri += 1
        return super().calistir(tensor)


def test_donusumlu_tarama_tek_parca_ve_onbellek():
    o = _SayacOturum()
    d = Dedektor(oturum=o, parcalar=(2, 1), ortusme=0.2, donusumlu=True)
    g = np.zeros((360, 640, 3), np.uint8)
    t1, _ = d.tespit_et(g)  # yalnız sol parça
    assert o.cagri == 1 and t1.shape == (1, 6) and t1[0, 0] == 0.0
    t2, _ = d.tespit_et(g)  # sağ parça taranır, sol önbellekten gelir
    assert o.cagri == 2 and sorted(t2[:, 0].round(1).tolist()) == [0.0, 284.0]


def test_nms_tum_ciftlere_bakan_yalin_surumle_ayni():
    def yalin(k, s, esik):
        sira, tut = list(np.argsort(-s, kind="stable")), []
        while sira:
            i = sira.pop(0)
            tut.append(int(i))
            sira = [j for j in sira if iou_matrisi(k[[i]], k[[j]])[0, 0] <= esik]
        return tut

    r = np.random.default_rng(0)
    for n in (0, 1, 2, 30, 60):
        for yuvarla in (False, True):  # yuvarlama: eşit koordinat ve sıfır alanlı kutu
            k = r.uniform(0, 80, (n, 4))
            k[:, 2:] = k[:, :2] + r.uniform(0, 30, (n, 2))
            k = np.round(k / 5) * 5 if yuvarla else k
            s = np.round(r.uniform(0, 1, n), 1)
            assert nms(k, s, 0.5).tolist() == yalin(k, s, 0.5)
