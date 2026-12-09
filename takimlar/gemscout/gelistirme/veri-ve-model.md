# Veri ve model kaynakları (faz-0/02, 2026-12-10)

## Test seti (ilk testler): Open Images V7
- Kaynak: storage.googleapis.com/openimages (meta veri), open-images-dataset.s3.amazonaws.com (görüntü).
- Lisans (resmî sayfa, factsfigures_v7): etiketler Google LLC, CC BY 4.0; görüntüler "CC BY 2.0
  olarak listelenir", görüntü başına doğrulama önerilir → betik meta verideki `License` alanını
  denetler (yalnız CC BY 2.0). Atıf: `test-seti/atif.md`.
- Bölümler: validation + test (eğitimde kullanılmaz). Betik: `training/test_seti_hazirla.py`.
- Sınıflar: insan = Person/Man/Woman; arac = Car/Bus/Truck/Van/Motorcycle.
- Otomatik eleme: lisans ≠ CC BY 2.0, döndürme ≠ 0, Boy/Girl kutu/etiket, plaka kutusu, yakın
  yüz (> %0,25 alan), grup/tasvir kutusu, belirsiz araç (Land vehicle/Taxi/...), insan kutusu
  > %3, araç kutusu > %10, yazar adı kişi adı olabilir (`takma_ad_mi`).
- Gözle eleme: `training/test_seti_elenen.txt` (çocuk/şüphe, yüz, plaka, filigranda ad, kolaj).
- Sonuç: 40 görüntü, 640 px, 201 insan + 34 araç kutusu (araç 21 görüntüde). Sokak seviyesi;
  hava görüşü değil → yalnız boru hattı doğrulaması; asıl test seti faz 1.

## Temel model: TI model zoo `yolox_tiny_lite_416x416_20220217` (edgeai-mmdet, COCO)
- Bağlantı: software-dl.ti.com/jacinto7/esd/modelzoo/11_02_00/models/vision/detection/coco/
  edgeai-mmdet/yolox_tiny_lite_416x416_20220217_model.onnx (+ `_model.prototxt`, TIDL meta-arch).
- SHA256 onnx: c9d2a3fdb21bed079a74029441d83235ddd910c82f1e7b9de5a2a5998bc3eeca (20,3 MB)
- SHA256 prototxt: bd8d5558af8c982da135579cd84851f9d95382aab6f089df7a49edacb846f142
- Yedek: yolox_nano_lite_416x416_20220214 (9,1 MB) SHA256
  319f9e447b63655fc089f25c2d0975d21d9b3b228f5961f95d191e8cb6002da1
- Lisans: edgeai-modelzoo LICENSE.md → TI'ın eğittiği modeller BSD-3-Clause (TI); YOLOX/MMDetection
  kodu Apache-2.0. Yeniden dağıtıma açık izin → `model/`'de tutulabilir (K-010).
- Arayüz: girdi `input` 1×3×416×416 float32, BGR, 0–255 (normalizasyon yok), sol-üst letterbox,
  dolgu 114. Çıktı `dets` N×5 (x1,y1,x2,y2,skor; 416 girdi pikselinde), `labels` N (COCO 0-79).
  NMS grafikte; opset 11. CPU duman testinde doğru araç tespitleri (BGR doğru, RGB zayıf).
- COCO → gemscout: 0 person → insan(0); 2 car, 3 motorcycle, 5 bus, 7 truck → arac(1).

## VisDrone (yalnız eğitim, faz 1)
- github.com/VisDrone/VisDrone-Dataset README'de lisans ifadesi yok, LICENSE dosyası yok
  (2026-12-10 kontrol). K-007 değişmedi: repoya ve test-seti/'ne girmez.

## Asıl test seti adayı: Mendeley "Drone Imagery Object Detection - YOLO"
- Bu oturumda doğrulanamadı (Mendeley API sorgusuna izin verilmedi). Faz 1 test seti adımında
  yeniden; doğrulanamazsa sahibin çekimi (SAHIP #8) ya da Open Images yüksek açılı alt kümesi.
