# 03 — Görüntü çıktısı (MJPEG / ekran / dosya)

**Amaç:** Demo videosu ve canlı izleme için kutu + iz no + FPS bindirilmiş görüntü.

**Yapılacaklar**
- `src/gemscout/cizim.py`: kutu, sınıf rengi, iz no, köşede FPS ve sağlayıcı (TIDL/CPU).
- Çıktılar: MP4 dosyası (OpenCV), yerel ağda MJPEG HTTP (standart kütüphane `http.server`,
  yalnız görüntü yayını; çıkarım kartta kalır), isteğe bağlı ekran (HDMI) penceresi.
- Kişisel veri: kaydedilen demo görüntüsünde yüz/plaka seçilemeyecek uzaklık (şartname md. 8).

**Bitti sayılır:** Test setinden üretilen kısa videoda bindirilmiş MP4; MJPEG sunucusu testte açılıp kapanıyor.

**Kapsam dışı:** MAVLink/ROS 2 (04).
