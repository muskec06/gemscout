#!/usr/bin/env bash
# Temel modeli (TI edgeai-modelzoo, COCO ön-eğitimli YOLOX-tiny-lite) indirip SHA256'yı doğrular
# ve model/ altına koyar. Repoda zaten var; bu betik kaynağı belgelemek ve yeniden üretmek içindir.
# Kullanım (takım klasöründen): bash training/model_indir.sh
set -euo pipefail
cd "$(dirname "$0")/.."
URL=https://software-dl.ti.com/jacinto7/esd/modelzoo/11_02_00/models/vision/detection/coco/edgeai-mmdet
AD=yolox_tiny_lite_416x416_20220217
indir() {  # indir <kaynak> <hedef> <sha256>
  curl -sfL -o "$2.tmp" "$URL/$1"
  echo "$3  $2.tmp" | sha256sum -c --quiet
  mv "$2.tmp" "$2"
  echo "model: $2 tamam"
}
indir "${AD}_model.onnx" "model/$AD.onnx" c9d2a3fdb21bed079a74029441d83235ddd910c82f1e7b9de5a2a5998bc3eeca
indir "${AD}_model.prototxt" "model/$AD.prototxt" bd8d5558af8c982da135579cd84851f9d95382aab6f089df7a49edacb846f142
