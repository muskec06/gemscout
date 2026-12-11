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
PARCA = "640"  # parçalı eğitim (K-027); "0" = tüm kare
GIRDI = "640"  # model girişi (K-035); "416" = v2


def bolum_bul(adlar: tuple[str, ...], kok: Path = Path("/kaggle/input")) -> Path:
    """Verilen bölüm adlarından ilk bulunanın (images/ + annotations/ içeren) klasörü."""
    for ad in adlar:
        for yol in sorted(kok.rglob(ad)):
            if (yol / "annotations").is_dir() and (yol / "images").is_dir():
                return yol
    raise SystemExit(f"{adlar} bulunamadı (dataset_sources eksik)")


def main() -> None:
    is_dizini = Path("/tmp/egitim")
    cikti = Path("/kaggle/working/cikti")
    cikti.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "-q", "--depth", "1", REPO, "/tmp/gemscout"], check=True)
    ortam = dict(
        os.environ,
        IS=str(is_dizini),
        PARCA=PARCA,
        GIRDI=GIRDI,
        CIHAZ="cu121",
        VISDRONE_TRAIN=str(bolum_bul(("VisDrone2019-DET-train",))),
        # Kaggle kopyasında val yoksa test-dev (etiketli) doğrulama için kullanılır
        VISDRONE_VAL=str(bolum_bul(("VisDrone2019-DET-val", "VisDrone2019-DET-test-dev"))),
    )
    log = cikti / "egit.log"
    with log.open("w") as f:
        kod = subprocess.run(
            ["bash", "/tmp/gemscout/takimlar/gemscout/training/egit.sh"],
            env=ortam, stdout=f, stderr=subprocess.STDOUT,
        ).returncode
    for ad in ("model.onnx", "model.prototxt", "model.pth", "SHA256SUMS", "dogrulama.txt"):
        if (is_dizini / "cikti" / ad).exists():
            shutil.copy(is_dizini / "cikti" / ad, cikti / ad)
    print(log.read_text()[-3000:])
    if kod:
        raise SystemExit(f"egit.sh hata kodu {kod}")


if __name__ == "__main__":
    main()
