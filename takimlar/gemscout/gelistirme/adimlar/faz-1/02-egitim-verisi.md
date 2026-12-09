# 02 — Eğitim verisi hazırlama

**Amaç:** VisDrone2019-DET'i insan/araç YOLO biçimine çeviren, test setinden ayrımı kanıtlayan,
not defterinin kendisi indirip çalıştıracağı betikler.

**Yapılacaklar**
- `training/visdrone_donustur.py`: VisDrone etiketleri → YOLO (pedestrian, people → insan;
  car, van, truck, bus, motor → arac; diğerleri ve "ignored regions" kutuları maskelenir ya da
  atılır, kararını yaz). Görüntüler repoya girmez (K-007).
- Eğitim/doğrulama ayrımı: VisDrone train → eğitim, val → doğrulama. Test seti farklı kaynak;
  `training/ayrim_denetle.py` görüntü özetleriyle (ör. 64-bit aHash) test↔eğitim çakışması
  olmadığını gösterir; sonuç README "Test verisi" maddesine.
- İsteğe bağlı sentetik görüntüler (K-008) yalnız eğitime eklenebilir; yoksa atla.
- Küçük örnekle birim testleri (dönüşüm, sınıf eşlemesi).

**Bitti sayılır:** Betikler testli; örnek VisDrone etiket satırlarıyla doğru YOLO çıktısı.

**Kapsam dışı:** eğitimin kendisi, VisDrone'un oturumda tamamen indirilmesi.
