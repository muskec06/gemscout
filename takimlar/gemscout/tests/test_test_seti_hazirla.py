"""training/test_seti_hazirla.py: elemeler ve YOLO dönüşümü (ağ gerektirmez)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "training"))

import test_seti_hazirla as t  # noqa: E402


def _kutu(etiket, x0=0.1, x1=0.2, y0=0.1, y1=0.2, grup="0"):
    return {"LabelName": etiket, "XMin": str(x0), "XMax": str(x1), "YMin": str(y0),
            "YMax": str(y1), "IsGroupOf": grup, "IsDepiction": "0"}


BILGI = {"a": {"License": t.CC_BY_20, "Rotation": "0.0", "Author": "user_42"}}
INSAN, ARAC = "/m/01g317", "/m/0k4j"


def test_takma_ad():
    assert t.takma_ad_mi("dave_7")
    assert t.takma_ad_mi("nimame")
    assert not t.takma_ad_mi("Jane Doe")
    assert not t.takma_ad_mi("jane.doe")
    assert not t.takma_ad_mi("JaneDoe")


def test_uygun_ve_elemeler():
    assert t.uygun_mu("a", [_kutu(INSAN)], BILGI, set())
    assert not t.uygun_mu("a", [_kutu(INSAN)], BILGI, {"a"})  # çocuk etiketi
    assert not t.uygun_mu("a", [_kutu(INSAN), _kutu(t.PLAKA)], BILGI, set())
    assert not t.uygun_mu("a", [_kutu(INSAN), _kutu("/m/05r655")], BILGI, set())  # Girl
    assert not t.uygun_mu("a", [_kutu(INSAN, grup="1")], BILGI, set())
    assert not t.uygun_mu("a", [_kutu(INSAN, x1=0.9, y1=0.9)], BILGI, set())  # yakın plan
    assert t.uygun_mu("a", [_kutu(ARAC, x1=0.35, y1=0.35)], BILGI, set())  # araç %6,25
    bilgi = {"a": dict(BILGI["a"], Author="Jane Doe")}
    assert not t.uygun_mu("a", [_kutu(INSAN)], bilgi, set())


def test_yolo_satirlari():
    satirlar = t.yolo_satirlari([_kutu(ARAC, 0.2, 0.4, 0.5, 0.9), _kutu("/m/0dzct")])
    assert satirlar == ["1 0.300000 0.700000 0.200000 0.400000"]
