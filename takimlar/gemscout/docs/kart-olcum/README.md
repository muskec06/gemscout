# Kart ölçümleri (ham JSON)

README "Sonuçlar" bölümündeki kart sayılarının kaynağı. Tarih: 2026-12-19, kod: 275900f
(aksi belirtilmedikçe).

Ortam: T3 Gemstone O1, Ubuntu 22.04.5 (T3 Gemstone OS **Desktop v2026.3, SD karttan**),
çekirdek 6.12.24-ti, t3-gem-o1-edgeai 11.0-3, onnxruntime 1.15.0 (TIDL). Referans imaj
(Minimal v2026.1, eMMC) değildir.

- `juri-v3-2x1-tidl*.json`: `sudo python3 olcum/calistir.py --takim gemscout` (temiz klon, internetsiz).
- `v3-*`, `v2-*`: `src/degerlendir.py --model ... --parcalar ...`; `cpu` olanlar `GEMSCOUT_TIDL_ARTIFACTS=cpu`.
- `*-hizlandirma-sonrasi.json`, `uyg-*`: K-042 sonrası kod; `once-uyg-*`: önceki kod (275900f).
- `canli-*`: Logitech C270, `calistir --kaynak /dev/video2 --sure ...` (K-043 sonrası kod); `once-canli-*`: tek tamponlu
  önceki kod (kamera 14.9 FPS'e düşüyordu). `*-isi.txt`: unix zamanı, sıcaklık (m°C), boş bellek (kB).
- `mjpeg-*`: `uyg-*` ile aynı, ek olarak `--mjpeg 8080` ve kartın kendisinden bir izleyici.
- `uyg-*`, `once-uyg-*`: `python3 -m gemscout calistir --kaynak test-seti/goruntuler --ozet ...` (193 kare, diskten JPEG;
  kamera değildir).
