"""TIDL derleme betiğinin TIDL araçları gerektirmeyen kısımları."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "training"))

import tidl_derle as td  # noqa: E402


def test_secenekler_yolox_meta(monkeypatch, tmp_path):
    monkeypatch.setenv("TIDL_TOOLS_PATH", "/araclar")
    s = td.secenekler(tmp_path, tmp_path / "m.prototxt", 20, 5, 8)
    assert s["tidl_tools_path"] == "/araclar"
    assert s["object_detection:meta_arch_type"] == 6
    assert s["advanced_options:calibration_frames"] == 20
    assert "object_detection:meta_arch_type" not in td.secenekler(tmp_path, None, 2, 1, 16)


def test_kalibrasyon_esit_aralikli(tmp_path):
    for i in range(10):
        (tmp_path / f"{i:02d}.jpg").write_bytes(b"")
    (tmp_path / "not.txt").write_text("")
    secilen = td.kalibrasyon_listesi(tmp_path, 3)
    assert [p.name for p in secilen] == ["00.jpg", "03.jpg", "06.jpg"]
    with pytest.raises(SystemExit):
        td.kalibrasyon_listesi(tmp_path / "yok", 3) if (tmp_path / "yok").mkdir() is None else None


def test_kalibrasyon_secimi_belirlenimci():
    import kalibrasyon_sec as ks

    adlar = [f"g{i:02d}.jpg" for i in range(10)][::-1]
    assert ks.esit_aralikli(adlar, 4) == ["g00.jpg", "g02.jpg", "g05.jpg", "g07.jpg"]
    assert ks.parca_konumu(0, 1920, 1080) == (0, 0, 640, 640)
    assert ks.parca_konumu(3, 1920, 1080) == (1280, 440, 1920, 1080)
    assert ks.parca_konumu(4, 500, 300) == (0, 0, 500, 300)


def test_prototxt_esikleri_onnx_ile_esitlenir():
    metin = (
        "nms_param {\n  nms_threshold: 0.45\n  top_k: 200\n}\n"
        "keep_top_k: 200\nconfidence_threshold: 0.3\n"
    )
    yeni = td.prototxt_esitle(metin, 0.01, 0.65)
    assert "nms_threshold: 0.65" in yeni and "confidence_threshold: 0.01" in yeni
    assert "  top_k: 1000" in yeni and "keep_top_k: 200" in yeni
