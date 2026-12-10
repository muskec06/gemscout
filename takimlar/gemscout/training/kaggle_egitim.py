"""Kaggle Notebooks (GPU T4) üzerinde egit.sh'i çalıştıran çekirdek betiği.

Girdi: VisDrone2019-DET kopyası Kaggle veri kümesi olarak eklenir (dataset_sources).
Çıktı: /kaggle/working/cikti/{model.onnx, model.prototxt, SHA256SUMS, dogrulama.txt, egit.log}.
Kullanım (oturumdan): kaggle kernels push -p <bu betik + kernel-metadata.json> --accelerator
NvidiaTeslaT4. Kullanıcı adı ve anahtar repoya yazılmaz.
"""

import os
import shutil
import subprocess
from pathlib import Path

REPO = "https://github.com/muskec06/gemscout.git"
EPOCH = os.environ.get("EPOCH", "30")


def visdrone_dizini_bul(kok: Path = Path("/kaggle/input")) -> Path:
    for yol in sorted(kok.rglob("VisDrone2019-DET-train")):
        if (yol / "annotations").is_dir():
            return yol.parent
    raise SystemExit("VisDrone2019-DET-train bulunamadı (dataset_sources eksik)")


def main() -> None:
    is_dizini = Path("/tmp/egitim")
    cikti = Path("/kaggle/working/cikti")
    cikti.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "-q", "--depth", "1", REPO, "/tmp/gemscout"], check=True)
    ortam = dict(
        os.environ,
        IS=str(is_dizini),
        EPOCH=EPOCH,
        CIHAZ="cu121",
        VISDRONE_DIZIN=str(visdrone_dizini_bul()),
    )
    log = cikti / "egit.log"
    with log.open("w") as f:
        kod = subprocess.run(
            ["bash", "/tmp/gemscout/takimlar/gemscout/training/egit.sh"],
            env=ortam, stdout=f, stderr=subprocess.STDOUT,
        ).returncode
    for ad in ("model.onnx", "model.prototxt", "SHA256SUMS", "dogrulama.txt"):
        if (is_dizini / "cikti" / ad).exists():
            shutil.copy(is_dizini / "cikti" / ad, cikti / ad)
    print(log.read_text()[-3000:])
    if kod:
        raise SystemExit(f"egit.sh hata kodu {kod}")


if __name__ == "__main__":
    main()
