# 03 — CPU referans hattı

**Amaç:** Hazır (ön-eğitimli) bir tespit modeliyle `calistir.py`'nin CPU'da `basarili` dönmesi.

**Yapılacaklar**
- 02'de seçilen ön-eğitimli ONNX modeli `model/` altına ya da indir.txt (SHA256) ile.
- `veri.py`: test-seti biçimini okur (goruntuler/, etiketler/ YOLO, siniflar.txt).
- `metrik.py`: mAP@0.5 ve mAP@0.5:0.95, sınıf bazında AP, precision/recall; küçük sentetik
  örnekle birim testi (bilinen sonuç).
- `degerlendir.py`: ön işleme → çıkarım → son işleme (NMS) → metrik → `sonuc.json`
  (fps, gecikme_ort_ms, gecikme_p95_ms, ornek_sayisi; ek_metrikler'de sağlayıcı adı).
- `test-seti/`: 02. adımdaki betikle üretilen Open Images alt kümesi + ATIF.md (K-006); faz 1'de asıl küme gelir.
- denetle.sh'tan "beklenen hata" işaretlerini kaldır; CI iki mimaride yeşil.

**Bitti sayılır:** `python3 olcum/calistir.py --takim gemscout` → basarili (x86 ve arm64 CI).

**Kapsam dışı:** ince ayar, TIDL, takip.
