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
| [04-model-entegrasyonu](adimlar/faz-1/04-model-entegrasyonu.md) | bitti | b3aff0f |
| 04b parçalı tarama + parçalı eğitim (K-027) | kısmi (Kaggle sürüm 5 çalışıyor) | decdc6d |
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
- Ayrım denetimi yalnız aHash ile 39 bin parçada yanlış alarm verdi (K-028).
- Kaggle: doğrulanmamış hesapta internet yok; uv sistem Python'una (3.13) kurdu; Kaggle VisDrone kopyasında val yok, train iç içe (hepsi düzeltildi).

## Devir notları (son 3)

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

### faz-1/04b — kısmi (decdc6d)
- Ne var: tespit.parca_kutulari + Dedektor(parcalar), degerlendir --parcalar 2x1 (mAP@0.5 0.4895), visdrone_donustur --parca, yolox_tiny_lite_gemscout_parca.py, egit.sh PARCA + model.pth
- Sıradaki adım kullanacak: Kaggle gemscout-egitim sürüm 5 çıktısı (model.onnx, model.pth) → aynı test setinde 2×1 ile karşılaştır, iyiyse model/'e al
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: K-027
- Kalan: v5 sonucu; insan AP hâlâ düşükse Roboflow ek verisi (adaylar: msdp/search-and-rescue-qf8a5, search-and-rescue-drone; app.roboflow.com indirme ana makinesi gerekir)
