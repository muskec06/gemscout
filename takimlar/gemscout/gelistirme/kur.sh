#!/usr/bin/env bash
# Geliştirme ortamını kurar (idempotent). Repo kök dizininden: bash takimlar/gemscout/gelistirme/kur.sh
# Ayrıntılı çıktı /tmp/kur.log'a yazılır.
set -euo pipefail
LOG=/tmp/kur.log
PAKETLER=(ruff==0.8.4 pytest==8.3.4 onnxruntime onnx numpy opencv-python-headless==4.10.0.84)
: > "$LOG"
# calistir.py internetsiz koşu için unshare + ip ister; geliştirme konteynerinde ip eksik olabilir.
if ! command -v ip >/dev/null && [ "$(id -u)" = 0 ]; then
  { apt-get install -y -q iproute2 || { apt-get update -q && apt-get install -y -q iproute2; }; } >>"$LOG" 2>&1 \
    && echo "kur: iproute2 kuruldu" || echo "kur: iproute2 kurulamadı (calistir.py internetsiz koşamaz)"
fi
if python3 -m pip install -q "${PAKETLER[@]}" >>"$LOG" 2>&1; then
  echo "kur: pip paketleri tamam"
else
  echo "kur: pip HATA (ayrıntı $LOG)"; tail -3 "$LOG"; exit 1
fi
python3 -c "import onnxruntime as o, numpy as n, cv2; print('kur: onnxruntime', o.__version__, '| numpy', n.__version__, '| cv2', cv2.__version__)"
python3 -m ruff --version | sed 's/^/kur: /'
echo "kur: TAMAM"
