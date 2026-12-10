"""Sağlayıcı seçimi (K-004): TIDL yoksa CPU'ya düşülür."""

from gemscout.cikarim import (
    CPU_SAGLAYICI,
    TIDL_SAGLAYICI,
    Oturum,
    saglayici_sec,
    varsayilan_artifact_dizini,
)


def test_tidl_yoksa_cpu():
    secilen, neden = saglayici_sec([CPU_SAGLAYICI], "/var/olmayan")
    assert secilen == [CPU_SAGLAYICI]
    assert neden == "tidl_saglayici_yok"


def test_artifact_tanimsizsa_cpu():
    secilen, neden = saglayici_sec([TIDL_SAGLAYICI, CPU_SAGLAYICI], None)
    assert secilen == [CPU_SAGLAYICI]
    assert neden == "tidl_artifact_tanimsiz"


def test_artifact_dizini_yoksa_cpu(tmp_path):
    secilen, neden = saglayici_sec([TIDL_SAGLAYICI, CPU_SAGLAYICI], str(tmp_path / "yok"))
    assert secilen == [CPU_SAGLAYICI]
    assert neden == "tidl_artifact_dizini_yok"


def test_bos_artifact_dizini_cpu(tmp_path):
    secilen, neden = saglayici_sec([TIDL_SAGLAYICI, CPU_SAGLAYICI], str(tmp_path))
    assert secilen == [CPU_SAGLAYICI]
    assert neden == "tidl_artifact_bos"


def test_tidl_secilir(tmp_path):
    (tmp_path / "subgraph_0_tidl_net.bin").write_bytes(b"")
    secilen, neden = saglayici_sec([TIDL_SAGLAYICI, CPU_SAGLAYICI], str(tmp_path))
    assert secilen == [TIDL_SAGLAYICI, CPU_SAGLAYICI]
    assert neden == ""


def test_ek_metrik_saglayiciyi_bildirir():
    assert Oturum(None, CPU_SAGLAYICI).ek_metrikler() == {"tidl_kullanildi": 0.0}
    assert Oturum(None, TIDL_SAGLAYICI).ek_metrikler() == {"tidl_kullanildi": 1.0}


def test_gercek_cpu_oturumu(tmp_path):
    """Küçük bir ONNX grafiğiyle uçtan uca CPU oturumu (onnx paketi yoksa atlanır)."""
    import numpy as np
    import pytest

    pytest.importorskip("onnxruntime")
    onnx = pytest.importorskip("onnx")
    from onnx import TensorProto, helper

    g = helper.make_graph(
        [helper.make_node("Relu", ["x"], ["y"])],
        "g",
        [helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 3])],
        [helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 3])],
    )
    m = helper.make_model(g, opset_imports=[helper.make_opsetid("", 13)])
    m.ir_version = 8
    yol = tmp_path / "m.onnx"
    onnx.save(m, str(yol))
    from gemscout.cikarim import oturum_ac

    o = oturum_ac(str(yol), tidl_artifact_dizini="")
    assert o.saglayici == CPU_SAGLAYICI
    y = o.calistir(np.array([[-1.0, 0.0, 2.0]], dtype=np.float32))[0]
    assert y.tolist() == [[0.0, 0.0, 2.0]]


def test_varsayilan_artifact_dizini_modele_ozgu():
    assert varsayilan_artifact_dizini("model/yolox_a.onnx") == "model/tidl/yolox_a"


def test_cpu_zorlanabilir():
    secilen, neden = saglayici_sec([TIDL_SAGLAYICI, CPU_SAGLAYICI], "cpu")
    assert secilen == [CPU_SAGLAYICI]
    assert neden == "cpu_zorlandi"
