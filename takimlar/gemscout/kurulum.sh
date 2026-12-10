#!/usr/bin/env bash
# Kurulum adımı (olcum/calistir.py requirements.txt'den sonra, internet açıkken çalıştırır).
# İndirme gerekmez: model ve TIDL artefaktları repoda (model/, 6.9 MB). Bu betik yalnız
# denetler; böylece eksik/bozuk dosya değerlendirmeden önce kurulum_hatasi olarak görünür.
set -euo pipefail
cd "$(dirname "$0")"

# 1) Model ve TIDL artefaktlarının bütünlüğü (git LFS işaretçisi ya da yarım kopya yakalanır)
(cd model && sha256sum --quiet -c SHA256SUMS)

# 2) Gerekli Python modülleri (onnxruntime referans ortamda TIDL'li sürümüyle hazır gelir, K-017)
python3 - <<'PY'
import cv2, numpy, onnxruntime as ort
p = ort.get_available_providers()
print(f"kurulum: onnxruntime {ort.__version__}, numpy {numpy.__version__}, opencv {cv2.__version__}")
print("kurulum: sağlayıcılar", p)
if "TIDLExecutionProvider" not in p:
    print("kurulum: UYARI TIDL sağlayıcısı yok; değerlendirme CPU'da çalışır (K-004)")
PY
echo "kurulum: TAMAM"
