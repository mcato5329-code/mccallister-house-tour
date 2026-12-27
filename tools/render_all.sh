#!/bin/bash
# ---------------------------------------------------------------------------------------------
# Full production render of one version (day or christmas), shot by shot, then the final assembly.
#
#   tools/render_all.sh christmas final --gpu
#   tools/render_all.sh day       final --gpu
#   tools/render_all.sh christmas draft            (1920x1080, 64 samples)
#
# Requirements: Blender 4.5 LTS on PATH (or set BLENDER=/path/to/blender), ffmpeg + python3.
# Each shot is rendered as a PNG sequence in renders/<mode>/frames/<SHOT>/ and can be resumed:
# frames that already exist are skipped, so an interrupted run continues where it stopped.
# A CUDA/OptiX GPU is strongly recommended for the 4K 'final' preset (see docs/PRODUCTION_GUIDE.md).
# ---------------------------------------------------------------------------------------------
set -e
MODE="${1:-christmas}"
QUALITY="${2:-final}"
GPU="${3:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$HERE"
BLENDER="${BLENDER:-blender}"

echo "== 1/3 build scene ($MODE) =="
"$BLENDER" -b --factory-startup -P build_scene.py -- --mode "$MODE" --save "scenes/scene_${MODE}.blend" --quality "$QUALITY" $GPU

SHOTS=$(python3 - <<'PY'
import sys
sys.path.insert(0, ".")
from mccallister import shots as S
out = []
for s in S.SHOTS:
    for gi in range(len(s["segments"])):
        out.append(s["id"] if len(s["segments"]) == 1 else s["id"] + "_%d" % (gi + 1))
print(",".join(out))
PY
)

echo "== 2/3 render shots: $SHOTS =="
for VID in $(echo "$SHOTS" | tr ',' ' '); do
  SID="${VID%%_*}"
  echo "-- $VID"
  "$BLENDER" -b "scenes/scene_${MODE}.blend" -P render_shots.py -- --mode "$MODE" --shots "$VID" --quality "$QUALITY" $GPU --anim
done

echo "== 3/3 assemble =="
python3 tools/make_docs.py > /dev/null   # regenerate storyboard, shot list and title overlays from shots.py
MUSIC=""
if [ "$MODE" = "christmas" ] && [ -f "misc/music_christmas.wav" ]; then MUSIC="--music misc/music_christmas.wav"; fi
if [ "$MODE" = "day" ] && [ -f "misc/music_day.wav" ]; then MUSIC="--music misc/music_day.wav"; fi
case "$QUALITY" in
  final) OUT="renders/final/mccallister_${MODE}_4k.mp4" ;;
  draft) OUT="renders/final/mccallister_${MODE}_1080p.mp4" ;;
  *)     OUT="renders/final/mccallister_${MODE}_${QUALITY}.mp4" ;;
esac
python3 tools/assemble_video.py --mode "$MODE" --fps 24 --dissolve 0.75 --crf 12 --grade film --titles $MUSIC --out "$OUT"
echo "All done: $OUT"
