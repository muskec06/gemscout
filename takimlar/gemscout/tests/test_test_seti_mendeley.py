"""training/test_seti_mendeley.py seçim ve eşleme testleri."""

import importlib.util
from pathlib import Path

_YOL = Path(__file__).resolve().parents[1] / "training" / "test_seti_mendeley.py"
_spec = importlib.util.spec_from_file_location("test_seti_mendeley", _YOL)
tsm = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tsm)


def test_etiket_esle():
    metin = "0 0.5 0.5 0.1 0.1\n3 0.2 0.2 0.01 0.02\n1 0.1 0.1 0.2 0.2\n9 0.1 0.1 0.1 0.1\nbozuk\n"
    assert tsm.etiket_esle(metin) == [
        "1 0.5 0.5 0.1 0.1", "0 0.2 0.2 0.01 0.02", "1 0.1 0.1 0.2 0.2"]


def test_esit_aralikli():
    assert tsm.esit_aralikli(list(range(10)), 3) == [0, 4, 9]
    assert tsm.esit_aralikli([1, 2], 5) == [1, 2]


def test_kareleri_sec_yaya_onceligi():
    et = {f"L1_frame_{i:04d}": ["1 0.5 0.5 0.1 0.1"] for i in range(100)}
    et.update({f"L2_frame_{i:04d}": ["1 0.5 0.5 0.1 0.1"] for i in range(100)})
    for i in range(0, 100, 2):
        et[f"L2_frame_{i:04d}"] = ["0 0.5 0.5 0.01 0.01"]
    et["L1_frame_0000"] = []
    sec = tsm.kareleri_sec(et)
    l1 = [k for k in sec if k.startswith("L1")]
    l2 = [k for k in sec if k.startswith("L2")]
    assert len(l1) == tsm.KARE_SAYISI and "L1_frame_0000" not in l1
    assert len(l2) == tsm.KARE_SAYISI_YAYA
    assert all(et[k][0].startswith("0 ") for k in l2)
    assert sec == tsm.kareleri_sec(dict(et))
