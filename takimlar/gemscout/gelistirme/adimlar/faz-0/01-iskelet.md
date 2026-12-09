# 01 — İskelet

**Amaç:** Çalışan boş paket, kurulum/denetim betikleri ve CI.

**Yapılacaklar**
- `src/gemscout/` Python paketi (3.10 uyumlu): `cikarim.py` (oturum açma; TIDL yoksa CPU'ya
  düşme; hangi sağlayıcının kullanıldığını döndürür), `metrik.py`, `veri.py`, `takip.py`,
  `__main__.py`. Kullanılmayanlar yalnız iskelet.
- `src/degerlendir.py --test-seti D --sonuc F`: şimdilik "henüz uygulanmadı" deyip 1 ile çıkar.
- `degerlendir.sh`: yukarıdaki komutu çağırır (şablon metni kalmasın).
- `gelistirme/kur.sh`: idempotent; geliştirme bağımlılıkları (ruff, pytest, onnxruntime,
  numpy, opencv-python-headless). En çok 10 satır çıktı, ayrıntı /tmp/kur.log.
- `gelistirme/denetle.sh`: ruff + pytest -q + kontrol.py + calistir.py; loglar /tmp'de,
  yalnız özet; son satır `denetle: TAMAM|HATA`. Model/test seti yokken kontrol.py ve
  calistir.py hatası "beklenen" olarak işaretlenir (03. adımda kaldırılır).
- `.github/workflows/gemscout-test.yml`: push'ta ubuntu-22.04 ve ubuntu-22.04-arm, Python
  3.10; ruff, pytest, `python3 olcum/calistir.py --takim gemscout` (K-003).
- `tests/`: sağlayıcı seçimi ve sonuc.json şeması için birim testleri.
- README.md: şablon açıklamasını sil; bilinen alanları doldur (proje adı, özet, problem,
  takım: gemscout, kaptan: muskec06, danışman: yok, yapay zekâ aracı: Claude Code).

**Bitti sayılır:** kur.sh ve denetle.sh temiz (beklenen hatalar dışında); push edildi.

**Kapsam dışı:** model, veri seti, metrik hesabı.
