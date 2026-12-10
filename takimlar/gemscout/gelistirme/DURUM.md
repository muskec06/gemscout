# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-1/03-egitim-not-defteri](adimlar/faz-1/03-egitim-not-defteri.md) → 03b (kuru koşu + not defteri)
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
| [01-asil-test-seti](adimlar/faz-1/01-asil-test-seti.md) | bitti | 3011165 |
| [02-egitim-verisi](adimlar/faz-1/02-egitim-verisi.md) | bitti | 5f7f6c1 |
| [03-egitim-not-defteri](adimlar/faz-1/03-egitim-not-defteri.md) — 03a araştırma | bitti | d5ff00e |
| 03b kuru koşu + ipynb + egit.sh | bitti | 7cceb74 |
| [04-model-entegrasyonu](adimlar/faz-1/04-model-entegrasyonu.md) | bitti | (bu commit) |
| [05-faz1-kapisi](adimlar/faz-1/05-faz1-kapisi.md) | bekliyor | |

Faz 0: [gecmis/faz-0.md](gecmis/faz-0.md).

## Açık konular

- Sahibin işleri: [SAHIP.md](SAHIP.md). Actions etkin (#1 bitti); kart, kamera, uzaktan erişim, forum (#2–#4) bekliyor.
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?
- PC'de TIDL derleme/emülasyonun 11.0 ile uyumu doğrulanmadı (faz 2'nin ilk adımı).

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)
- Test seti: yalnız yazar takma adı + küçük kutu filtresiyle araç görüntüsü çok az (2); araç kutusu sınırı %10'a, en az kutu 1'e çekildi.
- Open Images 'Aerial photography'/'Bird's-eye view' etiketli + hedefli 23 görüntü; kurallardan 0'ı geçiyor (K-020).
- Kaggle: doğrulanmamış hesapta internet yok; uv sistem Python'una (3.13) kurdu; Kaggle VisDrone kopyasında val yok, train iç içe (hepsi düzeltildi).

## Devir notları (son 3)

### faz-1/03b — bitti (7cceb74)
- Ne var: training/egit.sh (kurulum + VisDrone + eğitim + ONNX/prototxt + SHA256), training/gemscout_egitim.ipynb (Colab T4, egit.sh'i çağırır), training/yolox_tiny_lite_gemscout.py (mmdet yapılandırması)
- Sıradaki adım kullanacak: sahibin verdiği gemscout_model.zip → model.onnx (dets [1,N,5], labels [1,N], 2 sınıf) → 04'te COCO_ESLEME yerine birim eşleme
- Çalıştır: `IS=/tmp/e CIHAZ=cpu KURU=1 bash takimlar/gemscout/training/egit.sh` (VisDrone indirir; drive.google.com gerekir)
- Karar: K-022 (ortam/sürümler, protobuf geçici çözümü), K-023 (eğitim yapılandırması)
- Açık/sorun: egit.sh sıfırdan CPU kuru koşusu geçti, sentetik 4 görüntüyle (oturumda Drive kapalı); gdown indirmesi ve GPU tekerlekleri (cu121) Colab'da ilk kez denenecek. Mendeley adayı CC BY 4.0 (atıf ad soyad ister ↔ md. 8; sahibe soruldu)

### faz-1/01 — bitti (3011165)
- Ne var: training/test_seti_mendeley.py (SHA256 denetimli zip → 193 kare, 640×360, insan/arac), test-seti/ (yeni), atif.md, tests/test_test_seti_mendeley.py; training/kaggle_egitim.py (Kaggle GPU çekirdeği)
- Sıradaki adım kullanacak: Kaggle çıktısı model.onnx (`/api/v1/kernels/output`), test-seti/ (kutular 491 insan / 6019 araç)
- Çalıştır: `python3 takimlar/gemscout/training/test_seti_mendeley.py --zip frames_for_label.zip --hedef takimlar/gemscout/test-seti`
- Karar: K-024 (Mendeley + atıfta ad), K-025 (Kaggle eğitimi)
- Açık/sorun: COCO modeli yeni sette mAP@0.5 0.052 (insan AP≈0; yayalar ~7 px); 04'te girdi boyutu/döşeme düşünülmeli. Kaggle çekirdeği internetsiz → SAHIP #5

### faz-1/04 — bitti (ince ayarlı model varsayılan)
- Ne var: model/yolox_tiny_lite_gemscout.{onnx,prototxt} (Kaggle T4, 30 epoch, 2 sa 23 dk), tespit.VARSAYILAN_MODEL / HAZIR_MODEL, kimlik eşlemesi
- Sıradaki adım kullanacak: 05 kapısı → faz 2: model/yolox_tiny_lite_gemscout.{onnx,prototxt} TIDL derlemesi
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh` (mAP@0.5 0.388)
- Karar: K-026
- Açık/sorun: insan AP 0.04 (küçük yayalar); Kaggle çıktısı www.kaggleusercontent.com'dan iner (ortama eklendi)
