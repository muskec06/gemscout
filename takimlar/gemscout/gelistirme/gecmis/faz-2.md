# Faz 2 — Hızlandırıcı (bitti, 2026-12-10; 04 ertelendi)

| Adım | Durum | Commit |
| --- | --- | --- |
| [01-tidl-arac-zinciri](../adimlar/faz-2/01-tidl-arac-zinciri.md) | bitti | 440369c |
| [02-tidl-derleme](../adimlar/faz-2/02-tidl-derleme.md) | bitti | e604261 |
| [03-katman-dokumu](../adimlar/faz-2/03-katman-dokumu.md) | bitti | 25b1202 |
| [04-kartta-olcum](../adimlar/faz-2/04-kartta-olcum.md) | ertelendi → faz 3 tablosunda | |
| [05-kurulum](../adimlar/faz-2/05-kurulum.md) | bitti | 8e89f76 |
| [06-faz2-kapisi](../adimlar/faz-2/06-faz2-kapisi.md) | bitti | 083f6fe |

## Taşınan devir notları

### faz-2/01 — bitti (440369c)
- Ne var: training/tidl_kur.sh (TIDL 11_00_06_00 AM67A, ~/.cache/gemscout-tidl), training/tidl_derle.py (INT8, YOLOX meta 6)
- Sıradaki adım kullanacak: `source ~/.cache/gemscout-tidl/ortam.sh`; `tidl_derle.py --model --kalibrasyon --cikti`; `GEMSCOUT_TIDL_ARTIFACTS=<cikti>` ile degerlendir.py (aynı venv)
- Çalıştır: `bash takimlar/gemscout/training/tidl_kur.sh` (~2 dk), derleme ~30 sn, emülasyon 193 kare 2×1 ~13 dk
- Karar: K-031
- Açık/sorun: hazır model INT8 emülasyon mAP@0.5 0.075 (CPU float 0.162) — 2 kalibrasyon karesi; 02'de hava görüntüsü kalibrasyonu + gerekirse 16 bit/karma hassasiyet

### faz-2/02 — bitti (e604261)
- Ne var: model/tidl/yolox_tiny_lite_gemscout/ (INT8, tek alt-graf, 6.9 MB); training/kalibrasyon_sec.py; cikarim varsayılan artefakt yolu + boş dizinde CPU'ya düşüş
- Sıradaki adım kullanacak: tidl_derle.py seçenekleri (--asimetrik --bit16 --on-k), emülasyon `source ~/.cache/gemscout-tidl/ortam.sh` + degerlendir.py
- Çalıştır: model/README.md'deki derleme komutu (~25 dk); emülasyon 2×1 ~13 dk, 3×2 ~45 dk
- Karar: K-032 (IR 8), K-033 (derleme ayarları)
- Açık/sorun: emülasyon 2×1 0.541 / 3×2 0.554 / tüm kare 0.418 (CPU tüm kare 0.352: ONNX grafiğindeki aday sınırı incelenmeli); kartta artefakt uyumu 04'te

### faz-2/03 — bitti (25b1202)
- Ne var: training/katman_dokumu.py (allowedNode + onnxrtMetaData + TIDL netLog → Markdown), gelistirme/katman-dokumu.md
- Sıradaki adım kullanacak: 269/269 düğüm TIDL'de; ARM'de yalnız ön işleme + parça birleştirme (kartta ölçülecek süre payı)
- Çalıştır: model/README.md derleme komutu, sonra katman_dokumu.py (netLog derlemenin tempDir'inde)
- Karar: yok (CPU'ya düşen düğüm yok; mimari değişikliği gerekmedi)
- Açık/sorun: PC'de hız tahmini (ti_cnnperfsim) metin rapor vermedi; kart FPS'i 04'te

### faz-2/05 — bitti (8e89f76)
- Ne var: kurulum.sh (model/SHA256SUMS denetimi, cv2/numpy/onnxruntime ve TIDL sağlayıcısı bildirimi), README kurulum bölümü
- Sıradaki adım kullanacak: calistir.py → requirements.txt → kurulum.sh → degerlendir.sh (internetsiz); indirme yok
- Çalıştır: `bash takimlar/gemscout/kurulum.sh` (calistir.py kendisi çağırır)
- Karar: yok (artefaktlar 6.9 MB, repoda; indir.txt gerekmedi)
- Açık/sorun: kartta opencv-python-headless tekerleğinin kurulumu ve TIDL sağlayıcısı 04'te doğrulanacak

### faz-2/06 — bitti (083f6fe)
- Ne var: faz 2 kontrol listesi tamam (CI x86+arm64 yeşil, emülasyon 2×1 0.541, katman dökümü, kurulum.sh); faz 3 adımları; gecmis/faz-2.md
- Sıradaki adım kullanacak: tespit.Dedektor(parcalar=(2,1)), cikarim (varsayılan model/tidl/, `GEMSCOUT_TIDL_ARTIFACTS=cpu` ile CPU), takip.py (boş iskelet)
- Çalıştır: `bash takimlar/gemscout/gelistirme/denetle.sh`
- Karar: yok
- Açık/sorun: kart sonucu yok (SAHIP #2–#4, #6/#7 bekliyor) → faz-2/04 faz 3 tablosunda ertelendi
