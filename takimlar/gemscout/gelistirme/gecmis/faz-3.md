# Faz 3 — Uygulama

## Taşınan devir notları

### faz-3/01 — bitti (53759c3)
- Ne var: src/gemscout/kaynak.py (kareler(): kamera V4L2 MJPG 1280×720, gst:, klasör, video), uygulama.py (isle() üreteci, Ozet adım süreleri), `python3 -m gemscout calistir`
- Sıradaki adım kullanacak: uygulama.isle() → Sonuc(kare, tespitler (n,6), model_ms, toplam_ms); takip ve çizim bu döngüye eklenir
- Çalıştır: `PYTHONPATH=takimlar/gemscout/src python3 -m gemscout calistir --kaynak takimlar/gemscout/test-seti/goruntuler --kare-sayisi 40` (x86 CPU 26.9 FPS uçtan uca)
- Karar: yok
- Açık/sorun: pip opencv-python-headless GStreamer'sız: MIPI CSI (gst:) için kartın sistem cv2'si gerekir; USB V4L2 yeterli
