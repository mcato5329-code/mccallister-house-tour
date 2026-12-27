#!/usr/bin/env python3
"""Assemble the final film from rendered frame sequences.

    python3 tools/assemble_video.py --mode christmas --fps 24 --dissolve 0.75 \
            --music misc/music_christmas.mp3 --out renders/final/mccallister_christmas_4k.mp4

What it does
  1. Encodes every renders/<mode>/frames/<SHOT>/f_#####.png sequence to renders/<mode>/clips/<SHOT>.mp4 (H.264, CRF 14).
  2. Joins the clips in storyboard order with cross-dissolves (ffmpeg xfade).
  3. Fades in from black and out to black.
  4. Applies the film colour grade (--grade film, default): filmic S-curve, split-tone colour balance, contrast/saturation trim and vignette.
  5. Adds the room-title overlay (misc/titles.ass for the Christmas version, misc/titles_day.ass for the day version, if a font is available).
  6. Adds the music bed (looped or trimmed to the film length, fade in / fade out) or a silent track when no music is given.

Tested with ffmpeg 7.x (libx264, aac, xfade, subtitles). Uses the ffmpeg found on PATH or FFMPEG env var.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from mccallister import shots as S  # noqa: E402

FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "/opt/freebuff/ffmpeg/bin/ffmpeg"
FFPROBE = os.environ.get("FFPROBE") or shutil.which("ffprobe") or "/opt/freebuff/ffmpeg/bin/ffprobe"


def run(cmd, quiet=False):
    if not quiet:
        print(">", " ".join(cmd[:14]), "..." if len(cmd) > 14 else "")
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if p.returncode != 0:
        print(p.stdout[-3000:])
        raise SystemExit("command failed: " + " ".join(cmd[:6]))
    return p.stdout


def probe_duration(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                         stdout=subprocess.PIPE, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def segments():
    out = []
    for s in S.SHOTS:
        for gi, keys in enumerate(s["segments"]):
            sid = s["id"] if len(s["segments"]) == 1 else s["id"] + "_%d" % (gi + 1)
            out.append((sid, keys[0][0], keys[-1][0], s))
    return out


def encode_clip(frames_dir, out_mp4, fps, crf, audio=None, every=1):
    files = sorted(f for f in os.listdir(frames_dir) if f.startswith("f_") and f.endswith(".png"))
    if not files:
        raise SystemExit("no frames in " + frames_dir)
    first = int(files[0][2:7])
    if every > 1:
        # animatic mode: the frames were rendered every N-th frame (gaps in the numbering)
        cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-framerate", "%.6f" % (fps / float(every)),
               "-pattern_type", "glob", "-i", os.path.join(frames_dir, "f_*.png")]
    else:
        cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(first),
               "-i", os.path.join(frames_dir, "f_%05d.png")]
    if audio:
        cmd += ["-i", audio]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-r", str(fps)]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-movflags", "+faststart", out_mp4]
    run(cmd)
    return out_mp4


# final colour-grade presets (ffmpeg): filmic S-curve + split-tone balance + vignette.
# christmas = warm highlights, cool shadows, richer saturation; day = clean, neutral, crisp.
GRADES = {
    "christmas": ("curves=all='0/0 0.22/0.195 0.5/0.5 0.78/0.815 1/1',"
                  "colorbalance=rs=-0.04:gs=-0.01:bs=0.06:rm=0.02:bm=-0.02:rh=0.05:gh=0.01:bh=-0.06,"
                  "eq=contrast=1.06:brightness=0.01:saturation=1.08:gamma=0.98,"
                  "vignette=angle=PI/4.6"),
    "day": ("curves=all='0/0 0.25/0.24 0.5/0.5 0.75/0.77 1/1',"
            "colorbalance=rs=-0.02:bs=0.03:rh=0.02:bh=-0.02,"
            "eq=contrast=1.05:brightness=0.0:saturation=1.04:gamma=1.0,"
            "vignette=angle=PI/5.0"),
}


def grade_chain(mode, strength="film"):
    """Return the ffmpeg grade filter chain for the mode, or '' for 'off'."""
    if strength == "off":
        return ""
    return GRADES.get(mode, GRADES["day"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="christmas", choices=["day", "christmas"])
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--renders", default=None, help="renders folder for the mode (default renders/<mode>)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--music", default=None)
    ap.add_argument("--dissolve", type=float, default=0.75)
    ap.add_argument("--crf", type=int, default=14)
    ap.add_argument("--titles", action="store_true", help="burn room titles (needs a font and ffmpeg libass)")
    ap.add_argument("--fontdir", default=None, help="folder with a .ttf font for the titles")
    ap.add_argument("--grade", default="film", choices=["film", "off"], help="final colour grade: film (default) or off")
    ap.add_argument("--every", type=int, default=1, help="frame step used when the shots were rendered (animatic)")
    ap.add_argument("--reencode", action="store_true")
    ap.add_argument("--allow-missing", action="store_true", help="assemble even if some shots have no frames yet")
    a = ap.parse_args()

    rdir = a.renders or os.path.join(ROOT, "renders", a.mode)
    clips_dir = os.path.join(rdir, "clips")
    os.makedirs(clips_dir, exist_ok=True)
    out = a.out or os.path.join(ROOT, "renders", "final", "mccallister_%s_4k.mp4" % a.mode)
    os.makedirs(os.path.dirname(out), exist_ok=True)

    clips = []
    for sid, t0, t1, shot in segments():
        fdir = os.path.join(rdir, "frames", sid)
        mp4 = os.path.join(clips_dir, sid + ".mp4")
        if not os.path.isdir(fdir):
            if a.allow_missing:
                print("[skip] no frames for", sid)
                continue
            raise SystemExit("missing frames for %s (%s)" % (sid, fdir))
        if a.reencode or not os.path.exists(mp4) or os.path.getmtime(mp4) < max(
                os.path.getmtime(os.path.join(fdir, f)) for f in os.listdir(fdir) if f.endswith(".png")):
            encode_clip(fdir, mp4, a.fps, a.crf, every=max(1, a.every))
        clips.append(mp4)
    if len(clips) < 2:
        raise SystemExit("need at least two clips")

    durs = [probe_duration(c) for c in clips]
    a.dissolve = max(0.0, min(a.dissolve, min(durs) * 0.45))
    total = sum(durs) - a.dissolve * (len(clips) - 1)
    fin = min(1.5, total * 0.08)
    fout = min(2.0, total * 0.08)
    ain = min(2.5, total * 0.08)
    aout = min(4.5, total * 0.12)
    # ---------------- filter graph ----------------
    ins = []
    for c in clips:
        ins += ["-i", c]
    fc = []
    # optional music input index
    n_in = len(clips)
    has_music = bool(a.music and os.path.exists(a.music))
    if has_music:
        ins += ["-stream_loop", "-1", "-i", a.music]
    else:
        ins += ["-f", "lavfi", "-t", "%.3f" % total, "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
    music_idx = n_in

    # normalise the first clip then chain xfades
    fc.append("[0:v]fps=%d,format=yuv420p[v0]" % a.fps)
    cur = "v0"
    acc = durs[0]
    for k in range(1, len(clips)):
        off = acc - a.dissolve
        nxt = "vx%d" % k
        fc.append("[%d:v]fps=%d,format=yuv420p[x%d];[%s][x%d]xfade=transition=fade:duration=%.3f:offset=%.3f[%s]" % (
            k, a.fps, k, cur, k, a.dissolve, off, nxt))
        cur = nxt
        acc = acc + durs[k] - a.dissolve
    tail = "fade=t=in:st=0:d=%.3f,fade=t=out:st=%.3f:d=%.3f" % (fin, max(0.0, total - fout), fout)
    gc = grade_chain(a.mode, a.grade)
    if gc:
        tail += "," + gc          # colour grade goes after the fades and before the titles
    if a.titles:
        ass = os.path.join(ROOT, "misc", "titles.ass" if a.mode == "christmas" else "titles_day.ass")
        if os.path.exists(ass):
            opt = "fontsdir='%s':" % a.fontdir if a.fontdir else ""
            tail += ",subtitles=filename='%s':%s" % (ass.replace(":", "\\:"), opt) if opt else ",subtitles=filename='%s'" % ass.replace(":", "\\:")
        else:
            print("[warn] titles file missing:", ass)
    fc.append("[%s]%s,format=yuv420p[vout]" % (cur, tail))
    fc.append("[%d:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:%.3f,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=%.3f,afade=t=out:st=%.3f:d=%.3f[aout]" % (
        music_idx, total, ain, max(0.0, total - aout), aout))

    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-stats"] + ins + [
        "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-r", str(a.fps),
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", "%.3f" % total, out]
    print("[assemble] clips=%d expected_duration=%.1fs -> %s" % (len(clips), total, out))
    run(cmd)
    print("[assemble] done:", out)


if __name__ == "__main__":
    main()
