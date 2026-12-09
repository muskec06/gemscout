"""test-seti/ üzerinde değerlendirme yapıp sonuc.json yazar (03. adımda uygulanır)."""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    ayr = argparse.ArgumentParser(description="gemscout değerlendirme")
    ayr.add_argument("--test-seti", required=True, help="test-seti/ klasörü")
    ayr.add_argument("--sonuc", required=True, help="yazılacak sonuc.json yolu")
    ayr.parse_args(argv)
    print("degerlendir: henüz uygulanmadı (faz-0/03)", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
