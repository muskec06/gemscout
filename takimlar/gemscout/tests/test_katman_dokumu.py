"""Katman dökümü ayrıştırıcıları (TIDL araçları gerektirmez)."""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "training"))

import katman_dokumu as kd  # noqa: E402

NETLOG = """Num of Layer Detected : 2
---
  Num|TIDL Layer Name |Out Data Name |Group |#Ins |#Outs |Inbuf |Outbuf |In NCHW |Out NCHW |MACS |
---
    0|TIDL_DataLayer |input | 0| -1| 1| x x | 0 | 0 0 0 0 0 0 | 1 1 1 3 416 416 | 0 |
    1|TIDL_ConvolutionLayer |1 | 0| 1| 1| 0 x | 1 | 1 1 1 3 416 416 | 1 1 1 12 208 208 | 14017536 |
Total Giga Macs : 0.0140
"""


def test_allowed_ve_netlog(tmp_path):
    (tmp_path / "allowedNode.txt").write_text("2\n3\n0\n1\n2\n1\n5\n")
    n, altlar = kd.allowed_oku(tmp_path / "allowedNode.txt")
    assert n == 2 and altlar == [[0, 1, 2], [5]]
    (tmp_path / "net.txt").write_text(NETLOG)
    k = kd.netlog_oku(tmp_path / "net.txt")
    assert [x["tur"] for x in k] == ["Data", "Convolution"]
    assert k[1]["giris"] == "3×416×416" and k[1]["cikis"] == "12×208×208"
    assert k[1]["mac"] == 14017536


def test_ozet_cpuda_kalan_dugumu_sayar():
    k = [{"sira": 0, "tur": "Convolution", "cikti": "1", "giris": "", "cikis": "", "mac": 10**9}]
    metin = kd.ozet(Counter({"Conv": 1, "Relu": 1}), 7, [[0, 1, 2, 3, 4]], k, {"1"})
    assert "| ARM CPU'da kalan düğüm | 2 |" in metin
    assert "| 0 | Convolution | 1 |  |  | 1000.0 | 16 |" in metin
