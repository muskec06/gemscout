# 03 — Eğitim not defteri (Colab) ve egit.sh

**Amaç:** Sahibin "Tümünü çalıştır" ile ücretsiz Colab'da (T4) ya da kendi GPU'sunda
`training/egit.sh` ile YOLOX-tiny-lite'ı insan/araç için ince ayarlayıp TIDL uyumlu
`model.onnx` (+ prototxt) üretmesi (SAHIP #5).

**Yapılacaklar**
- Eğitim çerçevesi: TI edgeai-mmdetection ya da edgeai-yolox (lite varyantı ve TIDL uyumlu
  dışa aktarım; lisansı oku, README'ye yaz). COCO ön-eğitimli tiny-lite ağırlıklarından başla,
  2 sınıf, 416×416; süre Colab ücretsiz oturumuna sığsın (epoch sayısını buna göre seç).
- `training/gemscout_egitim.ipynb`: kurulum, VisDrone indirme + 02 betikleri, eğitim,
  doğrulama mAP, ONNX + prototxt dışa aktarım, SHA256, indirme hücresi. Kişisel bilgi/anahtar yok.
- `training/egit.sh`: aynı adımlar yerel GPU için. Ortam ve sürümler sabitli.
- Not defterinin CPU'da tek küçük iterasyonla (ör. 2 görüntü, 1 adım) "kuru koşu"sunu
  oturumda dene; çalışmayan kısmı devir notuna yaz.
- SAHIP.md #5'i güncel talimatla güncelle; çıktı gelene kadar 04 bekler, 05'e geçilebilir mi bak.

**Bitti sayılır:** Not defteri ve egit.sh repoda, kuru koşu belgeli, sahibe talimat hazır.

**Kapsam dışı:** TIDL derleme (faz 2).
