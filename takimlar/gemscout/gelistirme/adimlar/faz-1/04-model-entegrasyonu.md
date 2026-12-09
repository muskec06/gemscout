# 04 — İnce ayarlı modelin entegrasyonu

**Amaç:** Sahibin ürettiği ince ayarlı modeli `model/`'e alıp hazır COCO modeliyle aynı test
setinde karşılaştırmak.

**Yapılacaklar**
- `model/`'e koy (100 MB üstüyse HuggingFace + `model/indir.txt`, SHA256); model/README güncelle.
- `tespit.py`: 2 sınıflı model çıktısı için eşleme seçeneği (COCO_ESLEME yerine kimlik eşlemesi);
  çıktı biçimi değişirse testler.
- calistir.py → sonuc.json; README "Sonuçlar"da hazır model ile ince ayar karşılaştırması
  (ortam: x86 CPU), "Eğitim verisi" ve "Eğitim süreci" maddeleri.
- İnce ayar hazır modelden kötüyse hazır modelle devam et, nedenini yaz.

**Bitti sayılır:** Seçilen model main'de, calistir.py basarili, README güncel.

**Kapsam dışı:** TIDL, takip.

**Bağımlılık:** SAHIP #5 (model.onnx). Gelmediyse bu adım "ertelendi"; 05'e geç.
