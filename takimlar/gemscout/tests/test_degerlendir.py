"""degerlendir.py uçtan uca: gerçek modelle küçük test setinde geçerli, belirlenimci sonuc."""

import json
import shutil
from pathlib import Path

import pytest

import degerlendir
from gemscout.metrik import sonuc_dogrula

KOK = Path(__file__).resolve().parents[1]


def test_bos_test_seti_hata(tmp_path):
    (tmp_path / "goruntuler").mkdir()
    (tmp_path / "siniflar.txt").write_text("insan\narac\n")
    argv = ["--test-seti", str(tmp_path), "--sonuc", str(tmp_path / "s.json")]
    assert degerlendir.main(argv) == 1


def test_uctan_uca(tmp_path):
    pytest.importorskip("onnxruntime")
    pytest.importorskip("cv2")
    ts = tmp_path / "ts"
    for alt in ("goruntuler", "etiketler"):
        (ts / alt).mkdir(parents=True)
    shutil.copy(KOK / "test-seti/siniflar.txt", ts)
    for yol in sorted((KOK / "test-seti/goruntuler").glob("*.jpg"))[:4]:
        shutil.copy(yol, ts / "goruntuler")
        shutil.copy(KOK / "test-seti/etiketler" / f"{yol.stem}.txt", ts / "etiketler")
    sonuclar = []
    for n in range(2):
        cikti = tmp_path / f"c{n}" / "sonuc.json"
        assert degerlendir.main(["--test-seti", str(ts), "--sonuc", str(cikti)]) == 0
        s = json.loads(cikti.read_text())
        assert sonuc_dogrula(s) == []
        assert s["ornek_sayisi"] == 4 and 0 <= s["metrik_degeri"] <= 1
        assert "tidl_kullanildi" in s["ek_metrikler"]
        assert (cikti.parent / "tahminler.json").exists()
        for alan in ("fps", "gecikme_ort_ms", "gecikme_p95_ms"):
            s.pop(alan)
        sonuclar.append(s)
    assert sonuclar[0] == sonuclar[1]  # zaman dışı her şey belirlenimci
