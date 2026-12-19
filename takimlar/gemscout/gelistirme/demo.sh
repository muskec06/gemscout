#!/usr/bin/env bash
# Canlı demo (kartta, TIDL): kamerayı bulur, ortamı yükler, uygulamayı başlatır.
#   sudo bash takimlar/gemscout/gelistirme/demo.sh ekran [süre_sn] [ek seçenekler]   HDMI tam ekran (Esc/q: çıkış)
#   sudo bash takimlar/gemscout/gelistirme/demo.sh web   [süre_sn] [ek seçenekler]   http://<kart>:8080/ (Ctrl-C: çıkış)
# Kamera yerine dosya: KAYNAK=/yol/video.mp4 (sudo'dan sonra yazılır: sudo KAYNAK=... bash ...)
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "demo: TIDL root ister; komutu sudo ile çalıştırın"; exit 1; }
TAKIM="$(cd "$(dirname "$0")/.." && pwd)"
tur=${1:-ekran}; sure=${2:-90}; shift $(( $# < 2 ? $# : 2 ))
case $tur in
  ekran) cikis=(--ekran)
         export DISPLAY="${DISPLAY:-:0}"
         export XAUTHORITY="${XAUTHORITY:-$(getent passwd "${SUDO_USER:-root}" | cut -d: -f6)/.Xauthority}" ;;
  web)   cikis=(--web 8080); echo "demo: tarayıcıda açın: http://$(hostname).local:8080/" ;;
  *)     echo "demo: ilk seçenek 'ekran' ya da 'web' olmalı"; exit 1 ;;
esac
if [ -z "${KAYNAK:-}" ]; then
  modprobe uvcvideo 2>/dev/null || true
  for v in /sys/class/video4linux/video*; do
    # Karttaki Wave5 (VPU) aygıtları kamera değildir; UVC'nin ikinci düğümü yalnız üst veridir.
    if [ -e "$v" ] && ! grep -q Wave5 "$v/name" && [ "$(cat "$v/index")" = 0 ]; then
      KAYNAK=/dev/$(basename "$v"); break
    fi
  done
  [ -n "${KAYNAK:-}" ] || { echo "demo: USB kamera bulunamadı (README: Kurulum, USB kamera)"; exit 1; }
  # Loş ışıkta kamera hızı düşmesin; desteklemeyen kamerada atlanır.
  v4l2-ctl -d "$KAYNAK" -c exposure_dynamic_framerate=0 2>/dev/null || true
fi
# shellcheck disable=SC1091
set +u; source /opt/t3-edgeai-env; set -u
export PYTHONPATH="$TAKIM/src${PYTHONPATH:+:$PYTHONPATH}" PYTHONDONTWRITEBYTECODE=1
cd "$TAKIM"
echo "demo: kaynak $KAYNAK, $sure sn"
# C270 JPEG sonlarına birkaç fazla bayt ekler; zararsız uyarısı konsolu doldurmasın.
python3 -m gemscout calistir --kaynak "$KAYNAK" --sure "$sure" "${cikis[@]}" "$@" 2> >(grep --line-buffered -v "Corrupt JPEG data" >&2)
