# Faz 4 — eski devir notları

### faz-4/01 — bitti (38031d5)
- Ne var: README tüm bölümler (durum, düzenek planı, metrik gerekçesi, katkı, YZ araçları, CI ve uygulama hattı sayıları)
- Sıradaki adım kullanacak: README "Demo videosu" bölümü (03), "Donanım düzeneği" fotoğraf yeri (04)
- Çalıştır: `python3 olcum/kontrol.py --takim gemscout` (uygun)
- Karar: yok
- Açık/sorun: kart sütunları ve düzenek fotoğrafı yok (kart bekleniyor); README bunu açıkça yazıyor

### faz-4/03 — bitti (59ae299)
- Ne var: gelistirme/demo-senaryosu.md (60 sn tek plan: düzenek → komut → MJPEG'de kutu/iz/TIDL/FPS → özet), README ve SAHIP #9 bağlantısı
- Sıradaki adım kullanacak: sahip videoyu çekince README "Demo videosu"na YouTube bağlantısı
- Çalıştır: —
- Karar: kart yoksa PC çekimi "kartta" gibi gösterilmez (kurgusuz koşulu)
- Açık/sorun: kart + kamera (SAHIP #2, #7)

### faz-4/01b-insan-640 — bitti ((dc6c263))
- Ne var: model/yolox_tiny_lite_gemscout_640.onnx (v3, varsayılan) + model/tidl/yolox_tiny_lite_gemscout_640/; katman-dokumu.md v3 (7.6 GMAC); README tabloları
- Sonuç: 2×1 mAP@0.5 TIDL emülasyonu 0.541→0.583, insan 0.128→0.196; x86 CPU 0.520→0.566 (FPS 33.5→13.8)
- Sıradaki adım kullanacak: kartta v3 ve v2 2×1 hızı (faz-2/04); yetmezse `--model model/yolox_tiny_lite_gemscout.onnx`
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: K-036
- Açık/sorun: Kaggle eğitimi 3 sa 10 dk; TIDL 640 derlemesi PC'de ~2 sa (20 kalibrasyon turu)

### faz-4 başarım (K-037, K-038) — bitti ((aeda6fe))
- Ne var: uygulama.onden_oku/ArkaIsci (paralel hat), Dedektor(donusumlu=), `calistir --donusumlu/--sirali`; VARSAYILAN_ORTUSME 0.05; tarama 1x1/2x1/2x2
- Sonuç (x86 CPU, v3): test seti 2×1 0.566→0.583, 2×2 0.595; VisDrone val (548, yalnız yerel ölçüm) 2×1 0.649, 2×2 0.667; dönüşümlü 9.8→17.3 FPS
- Sıradaki adım kullanacak: kartta 2×1/2×2 × paralel/sıralı/dönüşümlü FPS (faz-2/04, faz-3/05)
- Çalıştır: `PYTHONPATH=src python3 -m gemscout calistir --kaynak <klasör> --video o.mp4 [--donusumlu]`
- Açık/sorun: yok — emülasyon %5: 2×1 0.5887, 2×2 0.5879 (README tablosunda)

### faz-2/04 + faz-4/02 (kart) — bitti / kısmi (ölçüm: 275900f)
- Ne var: docs/kart-olcum/*.json (ham sonuçlar), README kart tabloları; artefakt uyumu doğrulandı (kart TIDL = emülasyon, 0.5887)
- Sıradaki adım kullanacak: ön/son işleme ve takip darboğazı K-042'de giderildi (aşağıda)
- Çalıştır: `sudo python3 olcum/calistir.py --takim gemscout` (102 sn)
- Karar: K-041 (v3 2×1 kalır)
- Açık/sorun: paket kurulumundan sonra yazılımsal yeniden başlatmada C7x IPC açılmadı, güç kesilince düzeldi
- Kalan: 02'yi eMMC'deki Minimal v2026.1'de tekrarla
