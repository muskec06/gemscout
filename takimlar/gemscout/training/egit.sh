#!/usr/bin/env bash
# gemscout eğitim betiği: YOLOX-tiny-lite (TI edgeai-mmdetection) insan/araç ince ayarı
# ve TIDL uyumlu ONNX + prototxt dışa aktarımı. Colab not defteri de bu betiği çağırır.
#
# Kullanım (repo kök dizininden):
#   bash takimlar/gemscout/training/egit.sh                 # GPU (CUDA 12.1 tekerlekleri)
#   CIHAZ=cpu KURU=1 bash takimlar/gemscout/training/egit.sh # CPU kuru koşu: VisDrone'un ilk 4
#                                                           #   görüntüsü, 1 epoch, batch 2
# Değişkenler: IS (çalışma dizini, varsayılan ~/gemscout-egitim), EPOCH (yapılandırmadan), BATCH (16),
#   PARCA (0 | 640: parçalı eğitim), GIRDI (416 | 640: model girişi; 640 yalnız parçalı, K-035),
#   CIHAZ (cu121 | cpu), KURU (1 → 4 görüntü, 1 epoch, batch 2), VISDRONE_TRAIN/VISDRONE_VAL (indirme yerine),
#   AGIRLIK (.pth yolu → veri/eğitim atlanır, yalnız dışa aktarım; ör. v3 ağırlığı GIRDI=512 ile, K-039).
# Gereken: git, curl, uv (yoksa pip ile kurulur), ~10 GB disk. İnternet gerekir (yalnız eğitimde;
# çıkarım ve degerlendir.sh internetsizdir).
set -euo pipefail

BURASI="$(cd "$(dirname "$0")" && pwd)"
IS="${IS:-$HOME/gemscout-egitim}"
EPOCH="${EPOCH:-}"  # boşsa yapılandırmadaki değer
PARCA="${PARCA:-0}"  # >0: VisDrone parçalı (piksel) ve parçalı yapılandırma (K-027)
GIRDI="${GIRDI:-416}"
AGIRLIK="${AGIRLIK:-}"
if [ "$PARCA" -gt 0 ] && [ "$GIRDI" = 640 ]; then YAPI=yolox_tiny_lite_gemscout_640
elif [ "$PARCA" -gt 0 ] && [ "$GIRDI" = 512 ]; then YAPI=yolox_tiny_lite_gemscout_512
elif [ "$PARCA" -gt 0 ]; then YAPI=yolox_tiny_lite_gemscout_parca
else YAPI=yolox_tiny_lite_gemscout; fi
BATCH="${BATCH:-16}"
CIHAZ="${CIHAZ:-cu121}"
KURU="${KURU:-0}"
# Kuru koşuda doğrulanan TI edgeai-tensorlab sürümü (2026-12-10)
TENSORLAB_COMMIT="f272548ef0fe96046f1bf2c3833e040a1ecf8e44"
# VisDrone2019-DET (Google Drive; README: github.com/VisDrone/VisDrone-Dataset)
VD_TRAIN_ID="1a2oHjcEcwXP8oUF95qiwrqzACb2YlUhn"
VD_VAL_ID="1bxK5zgLn0_L8x276eKkuYA_FzwCIjb59"

mkdir -p "$IS"
cd "$IS"
echo "== 1/6 uv ve Python 3.10 sanal ortamı"
command -v uv >/dev/null || python3 -m pip install -q uv==0.11.32
export PATH="$HOME/.local/bin:$PATH"
# Barındırıcının uv ayarları (ör. Kaggle'da sistem Python'u) sanal ortamı geçersiz kılmasın
unset UV_SYSTEM_PYTHON UV_PYTHON UV_PROJECT_ENVIRONMENT UV_PYTHON_PREFERENCE
[ -d venv ] || uv venv -q --python-preference only-managed -p 3.10 venv
export VIRTUAL_ENV="$IS/venv"
PY="$IS/venv/bin/python"
"$PY" -c 'import sys; assert sys.version_info[:2] == (3, 10), sys.version'
upi() { uv pip install -q --python "$PY" "$@"; }

echo "== 2/6 edgeai-tensorlab ($TENSORLAB_COMMIT)"
if [ ! -d edgeai-tensorlab ]; then
  git clone -q --filter=blob:none --sparse https://github.com/TexasInstruments/edgeai-tensorlab.git
  git -C edgeai-tensorlab sparse-checkout set edgeai-mmdetection edgeai-mmdeploy \
    edgeai-modeloptimization/torchmodelopt
fi
git -C edgeai-tensorlab -c advice.detachedHead=false checkout -q "$TENSORLAB_COMMIT"

echo "== 3/6 paketler (torch 2.4.0/$CIHAZ, mmcv 2.2.0, mmdet, torchmodelopt, mmdeploy)"
if ! "$PY" -c "import mmdeploy, mmdet, edgeai_torchmodelopt" 2>/dev/null; then
  upi torch==2.4.0 torchvision==0.19.0 \
    --index-url "https://download.pytorch.org/whl/$CIHAZ"
  upi numpy==1.23.5 setuptools==73.0.0 wheel ninja cython mmengine==0.10.7
  upi mmcv==2.2.0 \
    -f "https://download.openmmlab.com/mmcv/dist/$CIHAZ/torch2.4.0/index.html"
  upi --no-build-isolation -e edgeai-tensorlab/edgeai-mmdetection
  upi --no-build-isolation -e edgeai-tensorlab/edgeai-modeloptimization/torchmodelopt
  upi onnx==1.17.0 onnxsim==0.7.3 onnxruntime==1.23.2 onnxscript==0.7.2 gdown==5.2.0
  upi --no-build-isolation -e edgeai-tensorlab/edgeai-mmdeploy
  upi numpy==1.23.5 protobuf==3.20.2
fi
# TI'nin tidl_meta_arch pb2 dosyası eski protobuf ister; saf Python uygulaması iki tarafı da çalıştırır
export PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python

if [ -n "$AGIRLIK" ]; then
  CKPT="$(realpath "$AGIRLIK")"
  M="$IS/edgeai-tensorlab/edgeai-mmdetection"
  mkdir -p "$M/configs_edgeailite/gemscout"
  cp "$BURASI"/yolox_tiny_lite_gemscout*.py "$M/configs_edgeailite/gemscout/"
  echo "== 4-5/6 atlandı: hazır ağırlık $CKPT"
else
echo "== 4/6 VisDrone indirme + dönüştürme + test seti ayrım denetimi"
mkdir -p indir
# VISDRONE_TRAIN / VISDRONE_VAL: hazır VisDrone bölüm klasörleri (images/ + annotations/; ör. Kaggle girdisi)
for ad in train val; do
  degisken="VISDRONE_${ad^^}"
  if [ -n "${!degisken:-}" ]; then
    [ -d "${!degisken}/annotations" ] || { echo "geçersiz $degisken"; exit 1; }
    ln -sfn "${!degisken}" "indir/VisDrone2019-DET-$ad"
  fi
done
for parca in train:$VD_TRAIN_ID val:$VD_VAL_ID; do
  ad="${parca%%:*}"; kimlik="${parca#*:}"
  [ -d "indir/VisDrone2019-DET-$ad" ] && continue
  "$PY" -m gdown -q "$kimlik" -O "indir/VisDrone2019-DET-$ad.zip"
  (cd indir && unzip -q "VisDrone2019-DET-$ad.zip" && rm "VisDrone2019-DET-$ad.zip")
done
if [ "$KURU" = 1 ]; then
  for ad in train val; do
    k="indir/VisDrone2019-DET-$ad"; h="indir/kuru-$ad"; rm -rf "$h"; mkdir -p "$h/images" "$h/annotations"
    for f in $(ls "$k/images" | sort | head -4); do
      cp "$k/images/$f" "$h/images/"; cp "$k/annotations/${f%.*}.txt" "$h/annotations/"
    done
  done
  KAYNAK=indir/kuru
  EPOCH=1; BATCH=2
else
  KAYNAK=indir/VisDrone2019-DET
fi
rm -rf data/gemscout
for ad in train val; do
  "$PY" "$BURASI/visdrone_donustur.py" --kaynak "$KAYNAK-$ad" --hedef "data/gemscout/$ad" --parca "$PARCA"
done
"$PY" "$BURASI/ayrim_denetle.py" --test "$BURASI/../test-seti/goruntuler" \
  --egitim data/gemscout/train/images data/gemscout/val/images

echo "== 5/6 eğitim ($YAPI, epoch ${EPOCH:-yapılandırma}, batch $BATCH)"
M="$IS/edgeai-tensorlab/edgeai-mmdetection"
mkdir -p "$M/configs_edgeailite/gemscout"
cp "$BURASI"/yolox_tiny_lite_gemscout*.py "$M/configs_edgeailite/gemscout/"
ln -sfn "$IS/data" "$M/data"
rm -rf "$IS/work"
SECENEK=("train_dataloader.batch_size=$BATCH")
[ -n "$EPOCH" ] && SECENEK+=("train_cfg.max_epochs=$EPOCH")
(cd "$M" && "$PY" tools/train.py "configs_edgeailite/gemscout/$YAPI.py" \
  --work-dir "$IS/work" --cfg-options "${SECENEK[@]}")
CKPT="$(ls "$IS"/work/best_coco_bbox_mAP_epoch_*.pth 2>/dev/null | tail -1)"
[ -n "$CKPT" ] || CKPT="$(cat "$IS/work/last_checkpoint")"
fi

echo "== 6/6 ONNX + prototxt dışa aktarım ($CKPT)"
rm -rf "$IS/cikti"
(cd "$M" && "$PY" tools/torch2onnx.py \
  ../edgeai-mmdeploy/configs/mmdet/detection/detection_onnxruntime_static.py \
  "configs_edgeailite/gemscout/$YAPI.py" "$CKPT" demo/demo.jpg \
  --work-dir "$IS/cikti" --simplify)
cd "$IS/cikti"
mv "$YAPI.onnx" model.onnx
mv "$YAPI.prototxt" model.prototxt
# Kartın onnxruntime'ı (TIDL, 1.15) en çok IR 9 okur; opset 17 için IR 8 yeter (K-032).
"$PY" -c "import onnx; m = onnx.load('model.onnx'); m.ir_version = 8; onnx.checker.check_model(m); onnx.save(m, 'model.onnx')"
[ "$CKPT" -ef model.pth ] || cp "$CKPT" model.pth  # sonraki ince ayarlar için başlangıç ağırlığı
grep -h "coco/bbox_mAP_50:" "$IS"/work/*/*.log 2>/dev/null | tail -1 > dogrulama.txt || true
sha256sum model.onnx model.prototxt | tee SHA256SUMS
echo "Bitti: $IS/cikti/{model.onnx,model.prototxt,SHA256SUMS,dogrulama.txt}"
