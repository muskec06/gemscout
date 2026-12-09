"""sonuc.json şeması ve gecikme özetleri."""

import json

import pytest

from gemscout.metrik import gecikme_ozeti, sonuc_dogrula, sonuc_yaz

GECERLI = {
    "metrik_adi": "mAP@0.5",
    "metrik_degeri": 0.71,
    "fps": 24.3,
    "gecikme_ort_ms": 41.2,
    "gecikme_p95_ms": 55.0,
    "ornek_sayisi": 500,
    "ek_metrikler": {"precision": 0.8, "tidl_kullanildi": 0.0},
}


def test_gecerli_sonuc():
    assert sonuc_dogrula(GECERLI) == []


@pytest.mark.parametrize(
    "bozuk",
    [
        {"metrik_degeri": 0.5},
        {"metrik_adi": "mAP@0.5"},
        {"metrik_adi": 1, "metrik_degeri": 0.5},
        {"metrik_adi": "m", "metrik_degeri": "0.5"},
        {"metrik_adi": "m", "metrik_degeri": True},
        {"metrik_adi": "m", "metrik_degeri": float("nan")},
        {"metrik_adi": "m", "metrik_degeri": 0.5, "fps": "hızlı"},
        {"metrik_adi": "m", "metrik_degeri": 0.5, "ek_metrikler": {"p": "x"}},
        {"metrik_adi": "m", "metrik_degeri": 0.5, "ek_metrikler": [1]},
        {"metrik_adi": "m", "metrik_degeri": 0.5, "fazla": 1},
    ],
)
def test_gecersiz_sonuc(bozuk):
    assert sonuc_dogrula(bozuk)


def test_sonuc_yaz_belirlenimci(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    sonuc_yaz(str(a), GECERLI)
    sonuc_yaz(str(b), dict(reversed(list(GECERLI.items()))))
    assert a.read_text() == b.read_text()
    assert json.loads(a.read_text()) == GECERLI


def test_sonuc_yaz_gecersizi_reddeder(tmp_path):
    with pytest.raises(ValueError):
        sonuc_yaz(str(tmp_path / "x.json"), {"metrik_adi": "m"})


def test_gecikme_ozeti():
    oz = gecikme_ozeti([10.0] * 19 + [100.0])
    assert oz["gecikme_ort_ms"] == 14.5
    assert oz["gecikme_p95_ms"] == 10.0
    assert gecikme_ozeti(list(range(1, 101)))["gecikme_p95_ms"] == 95
    assert gecikme_ozeti([]) == {}
