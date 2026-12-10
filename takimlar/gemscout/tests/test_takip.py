"""Çoklu nesne takibi (faz-3/02): yapay yörüngelerde kimlik sürekliliği."""

import numpy as np

from gemscout.takip import Takipci


def _kutu(x, y, w=12, h=10, skor=0.9, sinif=1):
    return [x, y, x + w, y + h, skor, sinif]


def _kimlikler(cikti):
    return {round(r[0]): int(r[6]) for r in cikti}


def test_iki_nesne_kimligini_korur():
    t = Takipci()
    gorulen = {}
    for k in range(20):
        c = t.guncelle(np.array([_kutu(10 + 3 * k, 50), _kutu(200 - 2 * k, 80)]))
        assert len(c) == 2
        for r in c:
            gorulen.setdefault(int(r[6]), []).append(r[0])
    assert len(gorulen) == 2
    assert all(len(v) == 20 for v in gorulen.values())


def test_kisa_kapanmada_kimlik_korunur():
    t = Takipci()
    for k in range(10):
        no = t.guncelle(np.array([_kutu(10 + 4 * k, 50)]))[0, 6]
    for _ in range(5):  # 5 kare görünmez; Kalman öngörür
        assert len(t.guncelle(np.zeros((0, 6)))) == 0
    c = t.guncelle(np.array([_kutu(10 + 4 * 15, 50)]))
    assert len(c) == 1 and c[0, 6] == no


def test_dusuk_skorlu_tespit_izi_surdurur():
    t = Takipci()
    for k in range(5):
        no = t.guncelle(np.array([_kutu(10 + 2 * k, 50)]))[0, 6]
    c = t.guncelle(np.array([_kutu(20, 50, skor=0.2)]))  # ByteTrack ikinci aşama
    assert len(c) == 1 and c[0, 6] == no
    # düşük skorlu tespit tek başına yeni iz açmaz
    assert len(Takipci().guncelle(np.array([_kutu(10, 10, skor=0.3)]))) == 0


def test_siniflar_karismaz_ve_yeni_iz_onaylanir():
    t = Takipci()
    t.guncelle(np.array([_kutu(10, 10, sinif=0)]))
    c = t.guncelle(np.array([_kutu(10, 10, sinif=0), _kutu(11, 10, sinif=1)]))
    assert list(c[:, 5]) == [0.0]  # sınıf 1 izi henüz aday
    c = t.guncelle(np.array([_kutu(10, 10, sinif=0), _kutu(11, 10, sinif=1)]))
    assert sorted(c[:, 5]) == [0.0, 1.0] and len(set(c[:, 6])) == 2


def test_uzun_kayipta_iz_silinir():
    t = Takipci(en_cok_kayip=3)
    t.guncelle(np.array([_kutu(10, 10)]))
    for _ in range(4):
        t.guncelle(np.zeros((0, 6)))
    assert t.izler == []
