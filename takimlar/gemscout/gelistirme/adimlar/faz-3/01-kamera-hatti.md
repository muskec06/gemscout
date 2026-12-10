# 01 — Kare kaynağı ve canlı çıkarım döngüsü

**Amaç:** Kamera (USB UVC / MIPI CSI), video dosyası ya da görüntü klasöründen kare alıp
`Dedektor` ile sürekli tespit yapan uygulama: `python3 -m gemscout calistir --kaynak ...`.

**Yapılacaklar**
- `src/gemscout/kaynak.py`: tek arayüz (`kareler()` üreteci; zaman damgası, kare no). USB için
  OpenCV V4L2 (`/dev/videoN`, 1280×720 MJPG isteği), video dosyası, klasör. MIPI CSI için
  GStreamer boru hattı metni (kartta doğrulanır; şimdilik seçenek olarak).
- `src/gemscout/uygulama.py`: kaynak → tespit (2×1) → kare başına süre ölçümü (yakalama, ön işleme,
  model, birleştirme ayrı); `--sure`, `--kare-sayisi` sınırları; özet JSON.
- Test: CI'da test setinden üretilen kısa video ve klasör kaynağıyla döngü (CPU).

**Bitti sayılır:** Video/klasör kaynağıyla CI'da yeşil; kamera kaynağı kodu hazır (kartta 05'te denenir).

**Kapsam dışı:** takip (02), görüntü çıktısı (03).
