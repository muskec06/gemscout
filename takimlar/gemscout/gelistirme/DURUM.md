# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-1/01-asil-test-seti](adimlar/faz-1/01-asil-test-seti.md)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | bitti |
| 1 | Model | 13 Ara | etkin |
| 2 | Hızlandırıcı | 16 Ara | bekliyor |
| 3 | Uygulama | 18 Ara | bekliyor |
| 4 | Teslim | 20 Ara | bekliyor |

## Faz 1 — Model

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-asil-test-seti](adimlar/faz-1/01-asil-test-seti.md) | bekliyor | |
| [02-egitim-verisi](adimlar/faz-1/02-egitim-verisi.md) | bekliyor | |
| [03-egitim-not-defteri](adimlar/faz-1/03-egitim-not-defteri.md) | bekliyor | |
| [04-model-entegrasyonu](adimlar/faz-1/04-model-entegrasyonu.md) | bekliyor (SAHIP #5) | |
| [05-faz1-kapisi](adimlar/faz-1/05-faz1-kapisi.md) | bekliyor | |

Faz 0: [gecmis/faz-0.md](gecmis/faz-0.md).

## Açık konular

- Sahibin işleri: [SAHIP.md](SAHIP.md). Actions etkin (#1 bitti); kart, kamera, uzaktan erişim, forum (#2–#4) bekliyor.
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?
- PC'de TIDL derleme/emülasyonun 11.0 ile uyumu doğrulanmadı (faz 2'nin ilk adımı).

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)
- Test seti: yalnız yazar takma adı + küçük kutu filtresiyle araç görüntüsü çok az (2); araç kutusu sınırı %10'a, en az kutu 1'e çekildi.
- Mendeley Data API sorgusu oturumda izin almadı; aday faz 1'e.

## Devir notları (son 3)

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
