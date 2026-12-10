# Faz 1 — Model (bitti, 2026-12-10)

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-asil-test-seti](../adimlar/faz-1/01-asil-test-seti.md) | bitti | 3011165 |
| [02-egitim-verisi](../adimlar/faz-1/02-egitim-verisi.md) | bitti | 5f7f6c1 |
| [03-egitim-not-defteri](../adimlar/faz-1/03-egitim-not-defteri.md) — 03a araştırma | bitti | d5ff00e |
| 03b kuru koşu + ipynb + egit.sh | bitti | 7cceb74 |
| [04-model-entegrasyonu](../adimlar/faz-1/04-model-entegrasyonu.md) | bitti | b3aff0f |
| 04b parçalı tarama + parçalı eğitim (K-027) | bitti | ef6b9ce |
| [05-faz1-kapisi](../adimlar/faz-1/05-faz1-kapisi.md) | bitti | 12f8f01 |

## Taşınan devir notları

### faz-1/01 ve 02 — 01 ertelendi, 02 bitti (5f7f6c1)
- Ne var: training/visdrone_donustur.py (VisDrone → YOLO + COCO JSON, maskeleme), training/ayrim_denetle.py (aHash yakın kopya denetimi), tests/test_egitim_verisi.py
- Sıradaki adım kullanacak: `visdrone_donustur.py --kaynak VisDrone2019-DET-train --hedef veri/train` → veri/train/{images,labels,coco.json}; `ayrim_denetle.py --test test-seti/goruntuler --egitim veri/train/images`
- Çalıştır: `python3 -m pytest -q takimlar/gemscout/tests`
- Karar: K-020 (01 ertelendi), K-021 (eşleme + maskeleme)
- Açık/sorun: 01 için SAHIP #8 çekimi ya da Mendeley adayının lisans doğrulaması gerekli

### faz-1/03a — bitti (araştırma; 03 bölündü)
- Ne var: gelistirme/egitim-arastirma.md (edgeai-mmdetection kurulum, yolox_tiny_lite yapılandırması, TI checkpoint, torch2onnx dışa aktarım, riskler)
- Sıradaki adım kullanacak: oradaki komutlar; visdrone_donustur.py COCO JSON çıktısı
- Çalıştır: —
- Karar: 03 → 03a/03b (03b kuru koşu ister; github.com bu oturumda kapalıydı)
- Açık/sorun: 03b için oturumda github.com ya da codeload.github.com erişimi; Colab Python 3.12 ↔ çerçeve 3.10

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

### faz-1/04 — bitti (b3aff0f)
- Ne var: model/yolox_tiny_lite_gemscout.{onnx,prototxt} (Kaggle T4, 30 epoch, 2 sa 23 dk), tespit.VARSAYILAN_MODEL / HAZIR_MODEL, kimlik eşlemesi
- Sıradaki adım kullanacak: 05 kapısı → faz 2: model/yolox_tiny_lite_gemscout.{onnx,prototxt} TIDL derlemesi
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh` (mAP@0.5 0.388)
- Karar: K-026
- Açık/sorun: insan AP 0.04 (küçük yayalar); Kaggle çıktısı www.kaggleusercontent.com'dan iner (ortama eklendi)

### faz-1/04b — bitti (ef6b9ce)
- Ne var: model v2 (parçalı eğitim, Kaggle sürüm 6, 8 epoch 2 sa 5 dk) varsayılan; 2×1 tarama (mAP@0.5 0.506, insan 0.077); ayrim_denetle iki aşamalı (K-028)
- Sıradaki adım kullanacak: 05 kapısı; faz 2'de model/yolox_tiny_lite_gemscout.{onnx,prototxt} TIDL derlemesi, 3×2 tarama hız/doğruluk dengesi
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: K-027, K-028, K-029
- Açık/sorun: insan AP düşük (yaya ~7 px); test seti 1280 px'e alındı (K-030): 2×1 mAP@0.5 0.520, 3×2 insan 0.163; Roboflow ek verisi denenmedi

### faz-1/05 — bitti (12f8f01)
- Ne var: kontrol.py uygun; README model/eğitim/test/lisans maddeleri dolu (faz 2–4 hariç); faz 2 adımları (adimlar/faz-2/); gecmis/faz-1.md
- Sıradaki adım kullanacak: model/yolox_tiny_lite_gemscout.{onnx,prototxt}, cikarim.GEMSCOUT_TIDL_ARTIFACTS, degerlendir --parcalar
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh` (mAP@0.5 0.5202, x86 CPU)
- Karar: yok
- Açık/sorun: SAHIP #2–#4 (kart, uzaktan erişim, forum) bekliyor; faz 2/04 bunlara bağlı
