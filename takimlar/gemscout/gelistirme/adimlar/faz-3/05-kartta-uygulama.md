# 05 — Kartta canlı uygulama ve CPU–TIDL karşılaştırması

**Amaç:** Kartta kamera hattının uçtan uca FPS'ini ve gecikme dağılımını TIDL ve CPU için ölçmek.

**Bağımlılık:** faz-2/04 (kart erişimi; SAHIP #3/#6 ya da #7) ve kamera (SAHIP #2). Yoksa "ertelendi".

**Yapılacaklar**
- `calistir --kaynak /dev/video0` TIDL (varsayılan) ve `GEMSCOUT_TIDL_ARTIFACTS=cpu`; 2×1 ve 2×2; paralel ve `--sirali`, `--donusumlu` (K-037).
- Adım süreleri (yakalama, ön işleme, model, birleştirme, takip, çizim); README'ye kart sütunları.
- Isı/kararlılık: 10 dk kesintisiz koşu, FPS düşüşü.

**Bitti sayılır:** Kart sonuçları README'de (ölçülen JSON'dan).

**Kapsam dışı:** model değişikliği.
