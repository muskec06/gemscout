"""degerlendir.py komut satırı: şimdilik 'henüz uygulanmadı' ile 1 döner."""

import degerlendir


def test_henuz_uygulanmadi(tmp_path, capsys):
    kod = degerlendir.main(["--test-seti", str(tmp_path), "--sonuc", str(tmp_path / "s.json")])
    assert kod == 1
    assert "henüz uygulanmadı" in capsys.readouterr().err
