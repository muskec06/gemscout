#!/usr/bin/env bash
# ruff + pytest + olcum/kontrol.py + olcum/calistir.py; yalnız özet basar, loglar /tmp/denetle-*.log.
# Repo kök dizininden: bash takimlar/gemscout/gelistirme/denetle.sh
# Son satır: "denetle: TAMAM" ya da "denetle: HATA".
set -uo pipefail
KOK="$(cd "$(dirname "$0")/../../.." && pwd)"
TAKIM="$KOK/takimlar/gemscout"
cd "$KOK"
# Model ve test seti 03. adıma kadar yok; o zamana dek bu iki denetimin hatası beklenir.
# 03. adımda BEKLENEN_HATA=0 yapılır.
BEKLENEN_HATA=1
hata=0

adim() {  # adim <ad> <beklenen_hata_olabilir 0|1> <komut...>
  local ad=$1 bekl=$2; shift 2
  local log=/tmp/denetle-$ad.log
  if "$@" >"$log" 2>&1; then
    echo "  $ad: tamam"
  elif [ "$bekl" = 1 ] && [ "$BEKLENEN_HATA" = 1 ]; then
    echo "  $ad: hata (beklenen; model/test seti yok) — $(grep -m1 -iE 'hata|error|başarısız' "$log" | cut -c1-90)"
  else
    echo "  $ad: HATA ($log)"; tail -5 "$log" | sed 's/^/    /'; hata=1
  fi
}

adim ruff 0 python3 -m ruff check "$TAKIM"
adim pytest 0 python3 -m pytest -q "$TAKIM/tests"
adim kontrol 1 python3 olcum/kontrol.py --takim gemscout
adim calistir 1 python3 olcum/calistir.py --takim gemscout --cikti /tmp/denetle-sonuclar
if [ "$hata" = 0 ]; then echo "denetle: TAMAM"; exit 0; else echo "denetle: HATA"; exit 1; fi
