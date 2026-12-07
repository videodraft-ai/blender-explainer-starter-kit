#!/bin/sh
# Opaque 8-bit, baked-sRGB PNGs to a limited-range BT.709 SDR editing clip.
set -eu

if [ "${1:-}" = "--help" ]; then
    printf '%s\n' "Usage: $0 'frames/shot_%04d.png' START_FRAME FRAME_COUNT OUTPUT.mp4"
    exit 0
fi
if [ "$#" -ne 4 ]; then
    printf '%s\n' "Usage: $0 'frames/shot_%04d.png' START_FRAME FRAME_COUNT OUTPUT.mp4" >&2
    exit 2
fi
for value in "$2" "$3"; do
    case "$value" in
        ''|*[!0-9]*) printf '%s\n' 'Frame arguments must be integers.' >&2; exit 2 ;;
    esac
done
[ "$3" -gt 0 ]

ffmpeg -nostdin -hide_banner -loglevel error -n \
    -framerate 30 -start_number "$2" -start_number_range 1 -i "$1" -frames:v "$3" -an \
    -vf 'format=gbrp,zscale=matrixin=gbr:primariesin=709:transferin=iec61966-2-1:rangein=full:matrix=709:primaries=709:transfer=709:range=limited,format=yuv420p' \
    -c:v libx264 -preset fast -crf 16 -g 30 -movflags +faststart \
    -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_trc bt709 -color_primaries bt709 "$4"
