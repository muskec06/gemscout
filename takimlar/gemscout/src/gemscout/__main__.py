"""`python -m gemscout`: sürüm/sağlayıcı bilgisi; `python -m gemscout calistir`: canlı çıkarım."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from . import __version__
from .cikarim import ARTIFACT_DEGISKENI, saglayici_sec, varsayilan_artifact_dizini
from .tespit import VARSAYILAN_MODEL


def bilgi() -> int:
    try:
        import onnxruntime as ort

        mevcut = ort.get_available_providers()
    except ImportError:
        mevcut = []
    dizin = os.environ.get(ARTIFACT_DEGISKENI) or varsayilan_artifact_dizini(str(VARSAYILAN_MODEL))
    secilen, neden = saglayici_sec(mevcut, dizin)
    print(f"gemscout {__version__}")
    print(f"mevcut sağlayıcılar: {', '.join(mevcut) or 'yok (onnxruntime kurulu değil)'}")
    print(f"seçilecek: {secilen[0]}" + (f" (neden: {neden})" if neden else ""))
    return 0


def calistir(a: argparse.Namespace) -> int:
    from .kaynak import tur_belirle
    from .tespit import Dedektor
    from .uygulama import calistir as dongu

    nx, ny = (int(v) for v in a.parcalar.lower().split("x"))
    # Ardışık karede (kamera, video) dönüşümlü tarama varsayılandır; klasördeki görüntüler
    # birbirinden bağımsız olabildiğinden tam taranır (K-044).
    if a.donusumlu is None:
        a.donusumlu = tur_belirle(a.kaynak) != "klasor"
    dedektor = Dedektor(a.model, parcalar=(nx, ny), donusumlu=a.donusumlu)
    ozet = dongu(a.kaynak, dedektor, a.kare_sayisi, a.sure, a.ozet, iz_yolu=a.izler,
                 video_yolu=a.video, web_portu=a.web, udp_hedefi=a.udp,
                 paralel=not a.sirali, ekran=a.ekran, ayrinti=a.ayrinti)
    print(json.dumps(ozet, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(prog="gemscout", description="İHA/İKA araç ve insan tespiti")
    alt = ayr.add_subparsers(dest="komut")
    c = alt.add_parser("calistir", help="kamera/video/klasörden canlı tespit")
    c.add_argument("--kaynak", required=True, help="0, /dev/video0, gst:<boru>, klasör ya da video")
    c.add_argument("--model", type=Path, default=VARSAYILAN_MODEL)
    c.add_argument("--parcalar", default="2x1", help="tarama: 1x1, 2x1, 2x2")
    c.add_argument("--kare-sayisi", type=int, help="bu kadar kareden sonra dur")
    c.add_argument("--sure", type=float, help="bu kadar saniyeden sonra dur")
    c.add_argument("--ozet", type=Path, help="süre/FPS özetinin yazılacağı JSON")
    c.add_argument("--izler", type=Path, help="iz satırları CSV (kare,iz_no,sinif,kutu,skor)")
    c.add_argument("--video", type=Path, help="kutu/iz/FPS bindirmeli MP4 çıktısı")
    c.add_argument("--web", type=int, metavar="PORT",
                   help="yerel ağda izleme sayfası (ör. 8080): çizimi tarayıcı yapar")
    c.add_argument("--donusumlu", action="store_true", default=None,
                   help="her karede tek parça tara (kamera ve videoda varsayılan)")
    c.add_argument("--tam-tarama", dest="donusumlu", action="store_false",
                   help="her karede tüm parçalar (daha yavaş; klasör kaynağında varsayılan)")
    c.add_argument("--ekran", action="store_true",
                   help="HDMI monitörde tam ekran pencere (Esc/q ile çıkılır)")
    c.add_argument("--ayrinti", action="store_true",
                   help="ekran/MP4'te geliştirme bilgileri (süre dağılımı, tarama çizgileri)")
    c.add_argument("--sirali", action="store_true",
                   help="okuma/model/çizim aynı iş parçacığında (karşılaştırma için)")
    c.add_argument("--udp", help="sonuçları UDP-JSON gönder: adres:port (ör. 192.168.1.10:14560)")
    a = ayr.parse_args(argv)
    if a.komut == "calistir":
        return calistir(a)
    return bilgi()


if __name__ == "__main__":
    raise SystemExit(main())
