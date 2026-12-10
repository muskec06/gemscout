# Faz 2 — Hızlandırıcı

## Taşınan devir notları

### faz-2/01 — bitti 440369c
- Ne var: training/tidl_kur.sh (TIDL 11_00_06_00 AM67A, ~/.cache/gemscout-tidl), training/tidl_derle.py (INT8, YOLOX meta 6)
- Sıradaki adım kullanacak: `source ~/.cache/gemscout-tidl/ortam.sh`; `tidl_derle.py --model --kalibrasyon --cikti`; `GEMSCOUT_TIDL_ARTIFACTS=<cikti>` ile degerlendir.py (aynı venv)
- Çalıştır: `bash takimlar/gemscout/training/tidl_kur.sh` (~2 dk), derleme ~30 sn, emülasyon 193 kare 2×1 ~13 dk
- Karar: K-031
- Açık/sorun: hazır model INT8 emülasyon mAP@0.5 0.075 (CPU float 0.162) — 2 kalibrasyon karesi; 02'de hava görüntüsü kalibrasyonu + gerekirse 16 bit/karma hassasiyet
