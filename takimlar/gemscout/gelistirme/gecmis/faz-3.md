# Faz 3 — Uygulama (bitti, 2026-12-10; 05 ertelendi)

| Adım | Durum | Commit |
| --- | --- | --- |
| [faz-2/04-kartta-olcum](../adimlar/faz-2/04-kartta-olcum.md) (faz 2'den) | ertelendi → faz 4 tablosunda | |
| [01-kamera-hatti](../adimlar/faz-3/01-kamera-hatti.md) | bitti | 53759c3 |
| [02-takip](../adimlar/faz-3/02-takip.md) | bitti | 64ee8a4 |
| [03-goruntu-cikti](../adimlar/faz-3/03-goruntu-cikti.md) | bitti | 274c3f7 |
| [04-mavlink-cikisi](../adimlar/faz-3/04-mavlink-cikisi.md) | bitti | f944d62 |
| [05-kartta-uygulama](../adimlar/faz-3/05-kartta-uygulama.md) | ertelendi → faz 4 tablosunda | |
| [06-faz3-kapisi](../adimlar/faz-3/06-faz3-kapisi.md) | bitti | 758c573 |

## Taşınan devir notları

### faz-3/01 — bitti (53759c3)
- Ne var: src/gemscout/kaynak.py (kareler(): kamera V4L2 MJPG 1280×720, gst:, klasör, video), uygulama.py (isle() üreteci, Ozet adım süreleri), `python3 -m gemscout calistir`
- Sıradaki adım kullanacak: uygulama.isle() → Sonuc(kare, tespitler (n,6), model_ms, toplam_ms); takip ve çizim bu döngüye eklenir
- Çalıştır: `PYTHONPATH=takimlar/gemscout/src python3 -m gemscout calistir --kaynak takimlar/gemscout/test-seti/goruntuler --kare-sayisi 40` (x86 CPU 26.9 FPS uçtan uca)
- Karar: yok
- Açık/sorun: pip opencv-python-headless GStreamer'sız: MIPI CSI (gst:) için kartın sistem cv2'si gerekir; USB V4L2 yeterli

### faz-3/02 — bitti (64ee8a4)
- Ne var: src/gemscout/takip.py (Takipci: ByteTrack benzeri iki aşamalı IoU eşleme + Kalman, NumPy), uygulama.Sonuc.izler (m,7), `calistir --izler iz.csv`
- Sıradaki adım kullanacak: Sonuc.izler (x1,y1,x2,y2,skor,sınıf,iz_no) çizim için; Ozet takip_ms, iz_sayisi
- Çalıştır: `python3 -m gemscout calistir --kaynak <klasör> --izler /tmp/iz.csv`
- Karar: yok (eşikler ByteTrack varsayılanları: 0.5/0.1, yeni iz 0.6, 30 kare kayıp)
- Açık/sorun: etiketli takip verisi yok; kayan pencere benzetiminde (60 kare, ~124 nesne) 112 iz ≥55 kare kesintisiz, takip 4.5 ms/kare (x86)

### faz-3/03 — bitti (274c3f7)
- Ne var: src/gemscout/cizim.py (ciz(): kutu/iz no/FPS/sağlayıcı bindirmesi, VideoYazici MP4, MjpegSunucu), `calistir --video --mjpeg`
- Sıradaki adım kullanacak: uygulama.calistir döngüsü (çıkış kanalları buraya eklenir), Sonuc.izler
- Çalıştır: `python3 -m gemscout calistir --kaynak /tmp/kayan --video /tmp/demo.mp4` (kayan pencere: 19 FPS, çizim 4.9 ms, x86)
- Karar: ekran çıktısı yerine MJPEG (pip opencv headless, GUI yok)
- Açık/sorun: yayalar küçük ölçekte hâlâ kaçıyor (insan AP 0.13)

### faz-3/04 — bitti (f944d62)
- Ne var: src/gemscout/yayin.py (mesaj(): kare başına JSON, UdpYayin), `calistir --udp adres:port`
- Sıradaki adım kullanacak: README'de çıkış biçimi; kartta yer istasyonuna yayın denemesi (05)
- Çalıştır: `python3 -m gemscout calistir --kaynak <klasör> --udp 127.0.0.1:14560`
- Karar: K-034 (MAVLink kütüphanesi yok, UDP-JSON)
- Açık/sorun: yok

### faz-3/06 — bitti (758c573)
- Ne var: faz 3 kontrol listesi tamam (CI x86+arm64 yeşil; calistir: kaynak → tespit → takip → MP4/MJPEG/UDP; 70 test); faz 4 adımları; gecmis/faz-3.md
- Sıradaki adım kullanacak: README bölümleri, gelistirme/katman-dokumu.md, emülasyon/CPU tabloları
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: yok
- Açık/sorun: kart/kamera adımları (faz-2/04, faz-3/05, faz-4/02, 04) SAHIP #2–#4, #6/#7 bekliyor
