"""ONNX modeli TIDL 11.00 (AM67A) için PC'de derler (K-031).

Önce `bash training/tidl_kur.sh`, sonra `source ~/.cache/gemscout-tidl/ortam.sh`.
Kalibrasyon görüntüleri gemscout ön işlemesiyle (letterbox 416, BGR 0–255) verilir; böylece
derlenen model `cikarim.oturum_ac` ile aynı girdiyi görür. Test seti kalibrasyonda kullanılmaz.

Örnek:
  python takimlar/gemscout/training/tidl_derle.py \
      --model takimlar/gemscout/model/yolox_tiny_lite_416x416_20220217.onnx \
      --kalibrasyon /yol/goruntuler --cikti /tmp/tidl-artifacts/hazir
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from gemscout.veri import goruntu_oku, letterbox  # noqa: E402

UZANTILAR = {".jpg", ".jpeg", ".png", ".bmp"}
YOLOX_META_ARCH = 6  # TI: 6 = YOLOX/YOLOv5 baş yapısı (prototxt ile)


def prototxt_esitle(metin: str, skor: float, nms: float, on_k: int = 1000) -> str:
    """TIDL sonrası işleme eşiklerini ONNX grafiğindekilerle aynı yapar.

    mmdeploy dışa aktarımı prototxt'e skor 0.3 / NMS 0.45 yazar; ONNX grafiği 0.01 / 0.65
    kullanır. Eşitlenmezse TIDL düşük skorlu tespitleri keser (mAP düşer) ve CPU ile TIDL
    sonuçları karşılaştırılamaz. NMS öncesi aday sınırı (top_k) da 200'den on_k'ya çıkar:
    kalabalık sahnede (karede 150 araç) her nesneye birkaç aday düştüğünden 200 adayda recall
    kesiliyor; ONNX grafiği 3549 çapanın hepsini NMS'e verir. NMS sonrası sınır (keep_top_k)
    ONNX'teki gibi 200 kalır.
    """
    metin = re.sub(r"confidence_threshold:\s*[0-9.eE+-]+", f"confidence_threshold: {skor}", metin)
    metin = re.sub(r"nms_threshold:\s*[0-9.eE+-]+", f"nms_threshold: {nms}", metin)
    return re.sub(r"(?<!keep_)top_k:\s*\d+", f"top_k: {on_k}", metin)


def secenekler(
    cikti: Path,
    prototxt: Path | None,
    kare: int,
    yineleme: int,
    bit: int,
    asimetrik: bool = False,
    bit16: str = "",
) -> dict:
    s = {
        "tidl_tools_path": os.environ["TIDL_TOOLS_PATH"],
        "artifacts_folder": str(cikti),
        "tensor_bits": bit,
        "accuracy_level": 1,
        "debug_level": 0,
        "advanced_options:calibration_frames": kare,
        "advanced_options:calibration_iterations": yineleme,
    }
    if asimetrik:  # TI önerisi: AM67A asimetrik, kanal başına nicemlemeyi destekler
        s["advanced_options:quantization_scale_type"] = 4
    if bit16:  # ilk/son konvolüsyonlar 16 bit (TI: algılama modellerinde önerilir)
        s["advanced_options:output_feature_16bit_names_list"] = bit16
    if prototxt is not None:
        s["object_detection:meta_arch_type"] = YOLOX_META_ARCH
        s["object_detection:meta_layers_names_list"] = str(prototxt)
    return s


def kalibrasyon_listesi(dizin: Path, kare: int) -> list[Path]:
    yollar = sorted(p for p in dizin.rglob("*") if p.suffix.lower() in UZANTILAR)
    if not yollar:
        raise SystemExit(f"tidl_derle: kalibrasyon görüntüsü yok: {dizin}")
    adim = max(1, len(yollar) // kare)
    return yollar[::adim][:kare]


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--model", required=True, type=Path)
    a.add_argument("--prototxt", type=Path, help="varsayılan: modelin yanındaki .prototxt")
    a.add_argument("--kalibrasyon", required=True, type=Path)
    a.add_argument("--cikti", required=True, type=Path)
    a.add_argument("--kare", type=int, default=20)
    a.add_argument("--yineleme", type=int, default=5)
    a.add_argument("--bit", type=int, default=8, choices=(8, 16))
    a.add_argument("--girdi-boyutu", type=int, default=416)
    a.add_argument("--asimetrik", action="store_true", help="quantization_scale_type 4")
    a.add_argument("--bit16", default="", help="16 bit çıktılı katmanlar (virgülle)")
    a.add_argument("--skor-esigi", type=float, default=0.01, help="ONNX grafiğiyle aynı")
    a.add_argument("--nms-esigi", type=float, default=0.65, help="ONNX grafiğiyle aynı")
    a.add_argument("--on-k", type=int, default=1000, help="NMS öncesi aday sınırı (top_k)")
    g = a.parse_args()

    import onnxruntime as ort

    prototxt = g.prototxt or g.model.with_suffix(".prototxt")
    if g.cikti.exists():
        shutil.rmtree(g.cikti)
    g.cikti.mkdir(parents=True)
    if prototxt.exists():  # TIDL artefakt dizininin boş olmasını ister; prototxt geçici dizine
        esit = Path(tempfile.mkdtemp(prefix="gemscout-tidl-")) / "meta.prototxt"
        esit.write_text(prototxt_esitle(prototxt.read_text(), g.skor_esigi, g.nms_esigi, g.on_k))
        prototxt = esit
    else:
        prototxt = None

    yollar = kalibrasyon_listesi(g.kalibrasyon, g.kare)
    s = secenekler(g.cikti, prototxt, len(yollar), g.yineleme, g.bit, g.asimetrik, g.bit16)
    so = ort.SessionOptions()
    oturum = ort.InferenceSession(
        str(g.model),
        sess_options=so,
        providers=["TIDLCompilationProvider", "CPUExecutionProvider"],
        provider_options=[s, {}],
    )
    girdi = oturum.get_inputs()[0].name
    for yol in yollar:
        tensor, _ = letterbox(goruntu_oku(yol), g.girdi_boyutu)
        oturum.run(None, {girdi: tensor})
    dosyalar = sorted(p.name for p in g.cikti.iterdir())
    print(f"tidl_derle: {len(yollar)} kalibrasyon karesi, {len(dosyalar)} dosya → {g.cikti}")
    if not any(n.endswith("_tidl_net.bin") for n in dosyalar):
        raise SystemExit("tidl_derle: HATA — *_tidl_net.bin üretilmedi")


if __name__ == "__main__":
    main()
