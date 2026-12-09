"""`python -m gemscout`: sürüm ve kullanılabilir çıkarım sağlayıcılarını basar."""

from __future__ import annotations

import os

from . import __version__
from .cikarim import ARTIFACT_DEGISKENI, saglayici_sec


def main() -> int:
    try:
        import onnxruntime as ort

        mevcut = ort.get_available_providers()
    except ImportError:
        mevcut = []
    secilen, neden = saglayici_sec(mevcut, os.environ.get(ARTIFACT_DEGISKENI))
    print(f"gemscout {__version__}")
    print(f"mevcut sağlayıcılar: {', '.join(mevcut) or 'yok (onnxruntime kurulu değil)'}")
    print(f"seçilecek: {secilen[0]}" + (f" (neden: {neden})" if neden else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
