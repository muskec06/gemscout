#!/usr/bin/env bash
# PC'de (x86_64, Ubuntu 22.04/24.04) TIDL 11.00 derleme + emülasyon araç zinciri (K-031).
#
# Kart: t3-gem-o1-edgeai 11.0 → TI PSDK ANALYTICS 11.00.00.06 (arm-tidl, t3gemstone/ti-am67-edgeai
# scripts/config.yaml). Eşleşen edgeai-tidl-tools etiketi 11_00_06_00 (TI sürüm uyum tablosu:
# AM67A için PSDK RTOS 11.00.00.06). Model derleme yalnız x86'da yapılır; kartta yalnız çıkarım.
#
# Kullanım: bash takimlar/gemscout/training/tidl_kur.sh
#   TIDL_DIZIN  araçların kurulacağı yer (varsayılan ~/.cache/gemscout-tidl; repoya girmez)
# Sonunda TIDL_DIZIN/ortam.sh yazılır: `source` edilince TIDL_TOOLS_PATH, LD_LIBRARY_PATH ve
# sanal ortam etkinleşir.
set -euo pipefail

SURUM=11_00_06_00
SOC=AM67A
TIDL_DIZIN=${TIDL_DIZIN:-$HOME/.cache/gemscout-tidl}
KAYNAK=https://software-dl.ti.com/jacinto7/esd/tidl-tools/$SURUM
OSRT=$KAYNAK/OSRT_TOOLS/X86_64_LINUX/UBUNTU_22_04
ORT_TEKER=onnxruntime_tidl-1.15.0-cp310-cp310-linux_x86_64.whl

[ "$(uname -m)" = x86_64 ] || { echo "tidl_kur: yalnız x86_64 (TI derleyicisi)"; exit 1; }
mkdir -p "$TIDL_DIZIN"
cd "$TIDL_DIZIN"

indir() {  # indir <url> <dosya>
    [ -s "$2" ] || curl -fsSL --retry 3 -o "$2.part" "$1" && { [ -s "$2" ] || mv "$2.part" "$2"; }
}

# 1) TIDL araçları (tidl_model_import, emülasyon kitaplıkları)
if [ ! -d tidl_tools ]; then
    indir "$KAYNAK/TIDL_TOOLS/$SOC/tidl_tools.tar.gz" tidl_tools.tar.gz
    tar -xzf tidl_tools.tar.gz
    rm -f tidl_tools.tar.gz
fi

# 2) TIDL sağlayıcılı onnxruntime ve Python 3.10 (TI tekerleği cp310)
indir "$OSRT/$ORT_TEKER" "$ORT_TEKER"
unset UV_SYSTEM_PYTHON UV_PYTHON UV_PROJECT_ENVIRONMENT UV_PYTHON_PREFERENCE
[ -x venv/bin/python ] || uv venv -q --python-preference only-managed -p 3.10 venv
PY=$TIDL_DIZIN/venv/bin/python
# Sürümler TI requirements_pc.txt (11_00_06_00) ile aynı; opencv gemscout requirements.txt'den.
uv pip install -q --python "$PY" "./$ORT_TEKER" numpy==1.23.0 protobuf==3.20.3 onnx==1.14.0 \
    pyyaml==6.0.2 opencv-python-headless==4.10.0.84

cat > ortam.sh <<EOF
export TIDL_TOOLS_PATH=$TIDL_DIZIN/tidl_tools
export LD_LIBRARY_PATH=$TIDL_DIZIN/tidl_tools\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}
export PATH=$TIDL_DIZIN/venv/bin:\$PATH
EOF
"$PY" -c "import onnxruntime as o; p=o.get_available_providers(); print('tidl_kur:', o.__version__, p); assert 'TIDLCompilationProvider' in p"
echo "tidl_kur: TAMAM ($SURUM, $SOC) → source $TIDL_DIZIN/ortam.sh"
