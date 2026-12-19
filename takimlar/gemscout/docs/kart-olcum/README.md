# Kart ölçümleri (ham JSON)

README "Sonuçlar" bölümündeki kart sayılarının kaynağı. Tarih: 2026-12-19, kod: 275900f
(aksi belirtilmedikçe).

Ortam: T3 Gemstone O1, Ubuntu 22.04.5 (T3 Gemstone OS **Desktop v2026.3, SD karttan**),
çekirdek 6.12.24-ti, t3-gem-o1-edgeai 11.0-3, onnxruntime 1.15.0 (TIDL). Referans imaj
(Minimal v2026.1, eMMC) değildir.

- `juri-v3-2x1-tidl*.json`: `sudo python3 olcum/calistir.py --takim gemscout` (temiz klon, internetsiz).
- `v3-*`, `v2-*`: `src/degerlendir.py --model ... --parcalar ...`; `cpu` olanlar `GEMSCOUT_TIDL_ARTIFACTS=cpu`.
- `*-hizlandirma-sonrasi.json`, `uyg-*`: K-042 sonrası kod; `once-uyg-*`: önceki kod (275900f).
- `*-k046.json`: K-046 sonrası kod (bd94b36; `juri-*` temiz klonda jüri komutu). `izle-web-*-k046` 60 sn,
  `once-izle-web-*-k045` 25 sn, aynı otopark sahnesi.
- `canli-*`: Logitech C270, `calistir --kaynak /dev/video2 --sure ...` (K-043 sonrası kod); `once-canli-*`: tek tamponlu
  önceki kod (kamera 14.9 FPS'e düşüyordu). `*-isi.txt`: unix zamanı, sıcaklık (m°C), boş bellek (kB).
- `izle-*`: C270, 60 sn, `gelistirme/demo.sh web|ekran` (sistem OpenCV'si 4.5.4); `cizilen_kare`: izleyiciye verilen
  kare. `izle-yok-*`: aynı kod, görüntü çıktısı yok; `*-video-*`: 600 karelik 720p MP4 (test seti karelerinden).
- `once-izle-ekran-*` (45 sn, çizim aynı süreçte, her kare çizilir), `once-izle-web-*` (kartta çizim + JPEG kodlama):
  K-044/K-045 öncesi ara sürümler.
- `mjpeg-*`: `uyg-*` ile aynı, kaldırılan `--mjpeg` yayını ve kartın kendisinden bir izleyici (K-043 kodu).
- `uyg-*`, `once-uyg-*`: `python3 -m gemscout calistir --kaynak test-seti/goruntuler --ozet ...` (193 kare, diskten JPEG;
  kamera değildir).
