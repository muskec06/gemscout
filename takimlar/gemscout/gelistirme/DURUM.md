# Durum

Her oturum aşağıdaki tabloda ilk "bekliyor" ya da "kısmi" adımı yapar.
Kurallar: ../CLAUDE.md → "Oturum düzeni".

**Sıradaki adım:** [faz-2/05-kurulum](adimlar/faz-2/05-kurulum.md) (04 kart bekliyor)
**Son teslim:** 20 Aralık 2026 23.59 TSİ (değişmez)

## Fazlar

| Faz | Ad | Hedef tarih | Durum |
| --- | --- | --- | --- |
| 0 | Temel | 10 Ara | bitti |
| 1 | Model | 13 Ara | bitti |
| 2 | Hızlandırıcı | 16 Ara | etkin |
| 3 | Uygulama | 18 Ara | bekliyor |
| 4 | Teslim | 20 Ara | bekliyor |

## Faz 2 — Hızlandırıcı

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-tidl-arac-zinciri](adimlar/faz-2/01-tidl-arac-zinciri.md) | bitti | 440369c |
| [02-tidl-derleme](adimlar/faz-2/02-tidl-derleme.md) | bitti | e604261 |
| [03-katman-dokumu](adimlar/faz-2/03-katman-dokumu.md) | bitti | (bu commit) |
| [04-kartta-olcum](adimlar/faz-2/04-kartta-olcum.md) | bekliyor (SAHIP #3/#6 ya da #7) | |
| [05-kurulum](adimlar/faz-2/05-kurulum.md) | bekliyor | |
| [06-faz2-kapisi](adimlar/faz-2/06-faz2-kapisi.md) | bekliyor | |

Faz 0: [gecmis/faz-0.md](gecmis/faz-0.md) · Faz 1: [gecmis/faz-1.md](gecmis/faz-1.md).

## Açık konular

- Sahibin işleri: [SAHIP.md](SAHIP.md). Actions etkin (#1 bitti); kart, kamera, uzaktan erişim, forum (#2–#4) bekliyor.
- Forumda sor: takım klasörü dışındaki CI iş akışı dosyası kabul edilir mi (K-003)?
- TIDL araç sürümü (11_00_06_00) kartın paket kaynağından çıkarıldı; kartta ilk çalıştırmada artefakt uyumu doğrulanmalı (faz-2/04).

Durumlar: bekliyor · kısmi · bitti · atlandı · ertelendi

## Denendi, olmadı (en çok 5 satır)
- Test seti: yalnız yazar takma adı + küçük kutu filtresiyle araç görüntüsü çok az (2); araç kutusu sınırı %10'a, en az kutu 1'e çekildi.
- Open Images 'Aerial photography'/'Bird's-eye view' etiketli + hedefli 23 görüntü; kurallardan 0'ı geçiyor (K-020).
- Ayrım denetimi yalnız aHash ile 39 bin parçada yanlış alarm verdi (K-028).
- Kaggle: doğrulanmamış hesapta internet yok; uv sistem Python'una (3.13) kurdu; Kaggle VisDrone kopyasında val yok, train iç içe (hepsi düzeltildi).

## Devir notları (son 3)

### faz-2/01 — bitti 440369c
- Ne var: training/tidl_kur.sh (TIDL 11_00_06_00 AM67A, ~/.cache/gemscout-tidl), training/tidl_derle.py (INT8, YOLOX meta 6)
- Sıradaki adım kullanacak: `source ~/.cache/gemscout-tidl/ortam.sh`; `tidl_derle.py --model --kalibrasyon --cikti`; `GEMSCOUT_TIDL_ARTIFACTS=<cikti>` ile degerlendir.py (aynı venv)
- Çalıştır: `bash takimlar/gemscout/training/tidl_kur.sh` (~2 dk), derleme ~30 sn, emülasyon 193 kare 2×1 ~13 dk
- Karar: K-031
- Açık/sorun: hazır model INT8 emülasyon mAP@0.5 0.075 (CPU float 0.162) — 2 kalibrasyon karesi; 02'de hava görüntüsü kalibrasyonu + gerekirse 16 bit/karma hassasiyet

### faz-2/02 — bitti e604261
- Ne var: model/tidl/yolox_tiny_lite_gemscout/ (INT8, tek alt-graf, 6.9 MB); training/kalibrasyon_sec.py; cikarim varsayılan artefakt yolu + boş dizinde CPU'ya düşüş
- Sıradaki adım kullanacak: tidl_derle.py seçenekleri (--asimetrik --bit16 --on-k), emülasyon `source ~/.cache/gemscout-tidl/ortam.sh` + degerlendir.py
- Çalıştır: model/README.md'deki derleme komutu (~25 dk); emülasyon 2×1 ~13 dk, 3×2 ~45 dk
- Karar: K-032 (IR 8), K-033 (derleme ayarları)
- Açık/sorun: emülasyon 2×1 0.541 / 3×2 0.554 / tüm kare 0.418 (CPU tüm kare 0.352: ONNX grafiğindeki aday sınırı incelenmeli); kartta artefakt uyumu 04'te

### faz-2/03 — bitti (bu commit)
- Ne var: training/katman_dokumu.py (allowedNode + onnxrtMetaData + TIDL netLog → Markdown), gelistirme/katman-dokumu.md
- Sıradaki adım kullanacak: 269/269 düğüm TIDL'de; ARM'de yalnız ön işleme + parça birleştirme (kartta ölçülecek süre payı)
- Çalıştır: model/README.md derleme komutu, sonra katman_dokumu.py (netLog derlemenin tempDir'inde)
- Karar: yok (CPU'ya düşen düğüm yok; mimari değişikliği gerekmedi)
- Açık/sorun: PC'de hız tahmini (ti_cnnperfsim) metin rapor vermedi; kart FPS'i 04'te
