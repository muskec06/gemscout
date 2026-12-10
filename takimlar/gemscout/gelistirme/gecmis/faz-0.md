# Faz 0 — Temel (bitti, 2026-12-10)

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-iskelet](../adimlar/faz-0/01-iskelet.md) | bitti | e575168 |
| [02-veri-ve-lisans](../adimlar/faz-0/02-veri-ve-lisans.md) | bitti | 093d4c4 |
| [03-cpu-referans-hatti](../adimlar/faz-0/03-cpu-referans-hatti.md) | bitti | c55665b |
| [04-faz0-kapisi](../adimlar/faz-0/04-faz0-kapisi.md) | bitti | (kapı commit'i) |

## Taşınan devir notları

### 01-iskelet — bitti (e575168)
- Ne var: src/gemscout/ (cikarim: oturum_ac/saglayici_sec, metrik: sonuc_dogrula/sonuc_yaz/gecikme_ozeti; veri, takip iskelet), src/degerlendir.py (henüz 1 döner), tests/, kur.sh, denetle.sh, CI (gemscout-test.yml), README
- Sıradaki adım kullanacak: `gemscout.cikarim.oturum_ac(model)`, `gemscout.metrik.sonuc_yaz(yol, sonuc)`, `veri.SINIFLAR`
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: K-011, K-012; denetle.sh'deki BEKLENEN_HATA=1 03'te 0 yapılacak
- Açık/sorun: kur.sh konteynerde eksikse iproute2 kurar (calistir.py internetsiz koşu için); CI ilk koşusu Actions etkinleşince görülecek (SAHIP #1)

### 02-veri-ve-lisans — bitti (093d4c4)
- Ne var: training/test_seti_hazirla.py (Open Images → test-seti/ YOLO, belirlenimci), training/test_seti_elenen.txt (gözle eleme), test-seti/ (40 görüntü, atif.md), gelistirme/veri-ve-model.md, veri.COCO_ESLEME
- Sıradaki adım kullanacak: model URL+SHA256 ve ön işleme (BGR, 0–255, sol-üst letterbox 114, 416) veri-ve-model.md'de; ham ONNX ~/.cache/gemscout/model/ (konteyner geçici, yeniden indir)
- Çalıştır: `python3 training/test_seti_hazirla.py --sayi 40` (takım klasöründen)
- Karar: K-013…K-016
- Açık/sorun: test seti araç açısından zayıf (34 kutu); ağ izni eklendi: open-images-dataset.s3.amazonaws.com, software-dl.ti.com, downloads.ti.com, data.mendeley.com

### 03-cpu-referans-hatti — bitti (c55665b)
- Ne var: model/ (yolox_tiny_lite onnx+prototxt, lisans), veri.py (test seti okuma, letterbox), tespit.py (Dedektor, nms, iou_matrisi), metrik.tespit_metrikleri (mAP@0.5, @0.5:0.95, AP/sınıf, P/R), degerlendir.py (sonuc.json + tahminler.json)
- Sıradaki adım kullanacak: `Dedektor(model).tespit_et(bgr) → (n,6), ms`; README "Sonuçlar" x86 CPU değerleri
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh` (calistir.py basarili; mAP@0.5 0.4145 x86 CPU)
- Karar: K-017…K-019; denetle.sh BEKLENEN_HATA=0, CI'da continue-on-error kaldırıldı
- Açık/sorun: Python 3.10 + numpy 1.x yerelde doğrulandı (aynı sonuc); x86/arm64 CI koşusu Actions etkinleşince (SAHIP #1)

### 04-faz0-kapisi — bitti
- Ne var: kontrol listesi tamam — CI x86+arm64 yeşil (c55665b, calistir.py basarili), kontrol.py 0 hata/0 uyarı, degerlendir.sh internetsiz (unshare) basarili, kişisel veri taraması temiz; faz 1 adımları (adimlar/faz-1/), gecmis/faz-0.md
- Sıradaki adım kullanacak: training/test_seti_hazirla.py, test-seti/ biçimi, Dedektor
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: yok; CI sonuc.json'u ::notice olarak basar (artefakt indirme oturumdan kapalı; check-run annotations API'sinden okunur)
- Açık/sorun: SAHIP #2–#4 (10 Ara) bekliyor; arm64 sayıları sonraki CI koşusunun notunda
