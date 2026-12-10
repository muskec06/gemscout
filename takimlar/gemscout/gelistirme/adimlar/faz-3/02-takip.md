# 02 — Çoklu nesne takibi

**Amaç:** Tespitlere kalıcı kimlik vermek (`src/gemscout/takip.py`; şartname: tespit + takip).

**Yapılacaklar**
- ByteTrack benzeri, yalnız NumPy: yüksek/düşük skor iki aşamalı IoU eşleme, sabit hızlı
  Kalman (x, y, a, h), kayıp iz tutma süresi; sınıf bazında. Bağımlılık eklenmez.
- Birim testleri: yapay yörüngelerde kimlik sürekliliği, kısa kapanmada kimlik korunması.
- Uygulamaya bağla: çıktı satırı `kare, iz_no, sinif, kutu, skor`.
- Ölçü: kısa video üzerinde kimlik değişimi sayısı (etiketli takip verisi yoksa yalnız tutarlılık).

**Bitti sayılır:** Testler yeşil; uygulama izleri yazıyor; takip süresi kare başına ölçülü.

**Kapsam dışı:** yeniden tanıma (görünüm özelliği).
