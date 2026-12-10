"""TIDL derleme çıktısından "hangi katman nerede çalışıyor" dökümü üretir (faz-2/03).

Girdiler:
  --model     ONNX modeli (özgün düğüm sayıları için)
  --artifact  TIDL artefakt dizini (allowedNode.txt, onnxrtMetaData.txt): onnxruntime grafiğinin
              hangi düğümlerinin TIDL alt-grafiklerine (C7x/MMA) gittiği
  --netlog    derlemenin tempDir/subgraph_*_tidl_net.bin_netLog.txt dosyaları: TIDL katmanları,
              boyutları ve MAC sayıları (tempDir repoya alınmaz; döküm onu özetler)
  --bit16     16 bit derlenen katman çıktı adları (virgülle; tidl_derle.py --bit16 ile aynı)
Çıktı: Markdown (gelistirme/katman-dokumu.md).

Örnek:
  python training/katman_dokumu.py --model model/yolox_tiny_lite_gemscout.onnx \
      --artifact model/tidl/yolox_tiny_lite_gemscout \
      --netlog /tmp/tidl-art/e6/tempDir/subgraph_0_tidl_net.bin_netLog.txt \
      --bit16 1,164,165,166,178,179,180,191,192,193 --cikti gelistirme/katman-dokumu.md
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

ARM_ACIKLAMA = """
## ARM CPU'da (Cortex-A53) çalışan kısım

Modelin tamamı (omurga, boyun, baş ve YOLOX kutu çözme + NMS = `DetectionOutput`) tek TIDL
alt-grafiğinde C7x/MMA'da çalışır. ARM'de yalnız model dışı adımlar kalır (`src/gemscout/`):

| Adım | Nerede | Not |
|---|---|---|
| Görüntü okuma / kamera karesi | ARM (OpenCV) | |
| Parçalara bölme (2×1, %20 örtüşme) | ARM (`tespit.parca_kutulari`) | yalnız dilimleme |
| Letterbox 416×416, BGR float | ARM (`veri.letterbox`) | TIDL girişte INT8'e çevirir |
| Model (121 TIDL katmanı) | **C7x/MMA** | parça başına bir çağrı |
| Parça kutularını kareye taşıma + NMS | ARM (`Dedektor._birlestir`) | en çok 2×200 kutu |
"""


def allowed_oku(yol: Path) -> tuple[int, list[list[int]]]:
    """allowedNode.txt: alt-grafik sayısı, sonra her biri için düğüm sayısı + düğüm sıraları."""
    sayilar = [int(s) for s in yol.read_text().split()]
    n, i, altlar = sayilar[0], 1, []
    for _ in range(n):
        k = sayilar[i]
        altlar.append(sayilar[i + 1 : i + 1 + k])
        i += 1 + k
    return n, altlar


def metadata_oku(yol: Path) -> dict[str, str]:
    d = {}
    for satir in yol.read_text().splitlines():
        if "=" in satir:
            a, b = satir.split("=", 1)
            d[a.strip()] = b.strip()
    return d


def netlog_oku(yol: Path) -> list[dict]:
    """TIDL katman tablosu: sıra, tür, çıktı adı, giriş/çıkış NCHW, MAC."""
    katmanlar = []
    for satir in yol.read_text().splitlines():
        p = [s.strip() for s in satir.split("|")]
        if len(p) < 11 or not p[0].isdigit():
            continue
        katmanlar.append({
            "sira": int(p[0]),
            "tur": p[1].removeprefix("TIDL_").removesuffix("Layer"),
            "cikti": p[2],
            "giris": "×".join(p[8].split()[-3:]),
            "cikis": "×".join(p[9].split()[-3:]),
            "mac": int(p[10] or 0),
        })
    return katmanlar


def ozet(onnx_turleri: Counter, n_graf: int, altlar: list[list[int]], katmanlar: list[dict],
         bit16: set[str]) -> str:
    tidl_dugum = sum(len(a) for a in altlar)
    toplam_mac = sum(k["mac"] for k in katmanlar)
    tur_say = Counter(k["tur"] for k in katmanlar)
    tur_mac = Counter()
    for k in katmanlar:
        tur_mac[k["tur"]] += k["mac"]
    s = ["# Katman dökümü — hangi katman nerede çalışıyor", "",
         "`training/katman_dokumu.py` ile derleme çıktısından üretildi; elle düzenlemeyin.", "",
         "## Özet", "",
         "| | Değer |", "|---|---|",
         f"| ONNX düğümü (özgün model) | {sum(onnx_turleri.values())} |",
         f"| onnxruntime grafiği düğümü (optimizasyon sonrası) | {n_graf} |",
         f"| TIDL alt-grafiği (C7x/MMA) | {len(altlar)} |",
         f"| C7x/MMA'da çalışan düğüm | {tidl_dugum} (%{100 * tidl_dugum / max(n_graf, 1):.1f}) |",
         f"| ARM CPU'da kalan düğüm | {n_graf - tidl_dugum} |",
         f"| TIDL katmanı | {len(katmanlar)} |",
         f"| 16 bit katman (geri kalanı INT8) | {sum(k['cikti'] in bit16 for k in katmanlar)} |",
         f"| Çıkarım başına işlem | {toplam_mac / 1e9:.3f} GMAC |", "",
         "## TIDL katman türleri", "",
         "| Tür | Sayı | GMAC | Pay |", "|---|---|---|---|"]
    for tur, n in tur_say.most_common():
        pay = 100 * tur_mac[tur] / max(toplam_mac, 1)
        s.append(f"| {tur} | {n} | {tur_mac[tur] / 1e9:.3f} | %{pay:.1f} |")
    s += ["", "## Özgün ONNX düğüm türleri", "",
          "| ONNX op | Sayı |", "|---|---|"]
    s += [f"| {op} | {n} |" for op, n in onnx_turleri.most_common()]
    s += ["", "## TIDL katmanları (sırayla)", "",
          "| # | Tür | Çıktı | Giriş C×H×W | Çıkış C×H×W | MMAC | Bit |",
          "|---|---|---|---|---|---|---|"]
    for k in katmanlar:
        bit = 16 if k["cikti"] in bit16 else 8
        s.append(f"| {k['sira']} | {k['tur']} | {k['cikti']} | {k['giris']} | {k['cikis']} | "
                 f"{k['mac'] / 1e6:.1f} | {bit} |")
    return "\n".join(s) + "\n" + ARM_ACIKLAMA


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--model", required=True, type=Path)
    a.add_argument("--artifact", required=True, type=Path)
    a.add_argument("--netlog", required=True, type=Path, nargs="+")
    a.add_argument("--bit16", default="")
    a.add_argument("--cikti", required=True, type=Path)
    g = a.parse_args()

    import onnx

    m = onnx.load(str(g.model), load_external_data=False)
    onnx_turleri = Counter(n.op_type for n in m.graph.node)
    _, altlar = allowed_oku(g.artifact / "allowedNode.txt")
    n_graf = int(metadata_oku(g.artifact / "onnxrtMetaData.txt").get("numGraphNodes", 0))
    katmanlar = [k for yol in g.netlog for k in netlog_oku(yol)]
    metin = ozet(onnx_turleri, n_graf, altlar, katmanlar, set(filter(None, g.bit16.split(","))))
    g.cikti.write_text(metin)
    print(f"katman_dokumu: {len(katmanlar)} TIDL katmanı, {len(altlar)} alt-grafik → {g.cikti}")


if __name__ == "__main__":
    main()
