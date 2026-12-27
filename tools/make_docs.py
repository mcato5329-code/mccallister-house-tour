#!/usr/bin/env python3
"""Generates docs/STORYBOARD.md, docs/SHOT_LIST.csv, misc/titles.ass and misc/titles.srt from the shot data.
Run:  python3 tools/make_docs.py
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from mccallister import shots as S  # noqa: E402
from mccallister import config as C  # noqa: E402


def tc(t, fps=24):
    f = int(round(t * fps))
    h = f // (3600 * fps)
    m = (f // (60 * fps)) % 60
    s = (f // fps) % 60
    ff = f % fps
    return "%d:%02d:%02d:%02d" % (h, m, s, ff)


def tc_short(t):
    m = int(t) // 60
    s = t - 60 * m
    return "%d:%04.1f" % (m, s)


def rel(t, fps=24):
    return int(round(t * fps)) + 1


def beat_of(sid):
    """Storyboard beat number 1..19 (step 13 is split into parts A-E)."""
    if sid.startswith("S13"):
        return 13
    return int(sid[1:3])


def segments_flat():
    out = []
    for si, s in enumerate(S.SHOTS):
        for gi, keys in enumerate(s["segments"]):
            sid = s["id"] if len(s["segments"]) == 1 else s["id"] + "_%d" % (gi + 1)
            out.append((s, gi, sid, keys[0][0], keys[-1][0], keys))
    return out


def make_csv():
    path = os.path.join(ROOT, "docs", "SHOT_LIST.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order", "shot_id", "title", "room", "start_s", "end_s", "duration_s", "start_tc", "end_tc",
                    "frame_start", "frame_end", "frames", "lens_mm", "fstop", "camera_motion", "transition_in",
                    "description"])
        for i, (s, gi, sid, t0, t1, keys) in enumerate(segments_flat()):
            prev = segments_flat()[i - 1][0]["transition"] if i > 0 else ""
            w.writerow([i + 1, sid, s["title"], s["room"], "%.1f" % t0, "%.1f" % t1, "%.1f" % (t1 - t0), tc(t0), tc(t1),
                        rel(t0), int(round(t1 * 24)), int(round(t1 * 24)) - rel(t0) + 1, s["lens"], s["fstop"],
                        s.get("motion", ""), prev, s["description"]])
    return path


def make_storyboard():
    path = os.path.join(ROOT, "docs", "STORYBOARD.md")
    L = []
    L.append("# Camera storyboard - The McCallister House")
    L.append("")
    L.append("Total runtime: **%s** (%d seconds, %d frames at 24 fps). 16:9, 3840x2160 target." % (
        tc_short(S.TOTAL), int(S.TOTAL), int(round(S.TOTAL * 24))))
    L.append("")
    L.append("Two versions use the **same camera work**: a daytime architectural tour and a Christmas evening tour.")
    L.append("")
    L.append("The 19 camera beats of the brief are covered by **23 camera setups** (beat 13, bedrooms and bathrooms, is split into five short setups A-E).")
    L.append("")
    L.append("## Master shot list")
    L.append("")
    L.append("| # | Beat | Shot | Room / area | Start | End | Dur | Frames | Lens | Move | Transition in |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    flat = segments_flat()
    for i, (s, gi, sid, t0, t1, keys) in enumerate(flat):
        prev = flat[i - 1][0]["transition"] if i > 0 else "-"
        L.append("| %d | %d | **%s** %s | %s | %s | %s | %.0f s | %d-%d | %d mm | %s | %s |" % (
            i + 1, beat_of(sid), sid, s["title"], s["room"], tc_short(t0), tc_short(t1), t1 - t0, rel(t0), int(round(t1 * 24)),
            s["lens"], s.get("motion", ""), prev))
    L.append("")
    L.append("## Shot details")
    L.append("")
    for i, (s, gi, sid, t0, t1, keys) in enumerate(flat):
        L.append("### %d. %s - %s  (beat %d)" % (i + 1, sid, s["title"], beat_of(sid)))
        L.append("")
        L.append("- **Room / area:** %s" % s["room"])
        L.append("- **Timecode:** %s -> %s (%.1f s, frames %d-%d at 24 fps)" % (tc(t0), tc(t1), t1 - t0, rel(t0), int(round(t1 * 24))))
        L.append("- **Lens:** %d mm on a 36 mm sensor (full-frame equivalent), aperture target f/%.1f" % (s["lens"], s["fstop"]))
        L.append("- **Camera move:** %s" % s.get("motion", ""))
        L.append("- **Framing / content:** %s" % s["description"])
        L.append("- **Version:** daytime and Christmas evening (same path; lighting differs)")
        L.append("- **Transition out:** %s" % s["transition"])
        L.append("- **Keyframes (time, camera XYZ, look-at XYZ, metres):**")
        L.append("")
        L.append("  | t (s) | frame | camera (x, y, z) | look-at (x, y, z) |")
        L.append("  |---|---|---|---|")
        for (t, pos, look) in keys:
            L.append("  | %.1f | %d | (%.2f, %.2f, %.2f) | (%.2f, %.2f, %.2f) |" % (t, rel(t), pos[0], pos[1], pos[2], look[0], look[1], look[2]))
        L.append("")
    L.append("## Camera technique rules used in every shot")
    L.append("")
    L.append("- Eye height is 1.60-1.70 m on the ground floor, 5.15 m (floor + 1.55 m) upstairs, 8.30 m in the attic and -1.45 m in the basement.")
    L.append("- Camera speed stays between 0.25 and 0.9 m/s inside the house, so no shot feels rushed.")
    L.append("- All keyframes use Bezier interpolation with auto-clamped handles: every move starts and ends softly.")
    L.append("- The camera looks at an animated target empty (Track To constraint), which gives level, controlled pans and tilts.")
    L.append("- Paths were laid out on the floor plan: they pass through door openings and never cross a wall, stair or piece of furniture.")
    L.append("- Interior shots use 18-22 mm lenses for wide room reveals; exterior establishing shots use 24-30 mm for a natural perspective.")
    L.append("- At the start of each move the camera is never inside geometry: the first keyframe of each shot is at least 0.25 m from the nearest surface.")
    L.append("")
    L.append("## Transitions")
    L.append("")
    L.append("- Default transition between shots: 0.75 s cross-dissolve (see `tools/assemble_video.py`).")
    L.append("- Shot 3 -> Shot 4 is a straight cut on the doorstep: the approach ends in front of the open door, the next shot starts inside the doorway.")
    L.append("- First shot fades in from black over 1.5 s; last shot fades to black over 2.0 s.")
    L.append("")
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")
    return path


def ass_time(t):
    cs = int(round(t * 100))
    h = cs // 360000
    m = (cs // 6000) % 60
    s = (cs // 100) % 60
    c = cs % 100
    return "%d:%02d:%02d.%02d" % (h, m, s, c)


def make_titles():
    d = os.path.join(ROOT, "misc")
    os.makedirs(d, exist_ok=True)
    head = """[Script Info]
Title: The McCallister House - room titles
ScriptType: v4.00+
PlayResX: 3840
PlayResY: 2160
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Room,Georgia,104,&H00F2EFE6,&H000000FF,&H50000000,&H80000000,0,-1,0,0,100,100,6,0,1,0,4,1,230,230,210,1
Style: Sub,Georgia,56,&H00D8C9A6,&H000000FF,&H60000000,&H90000000,0,0,0,0,100,100,8,0,1,0,3,1,236,230,140,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [head]
    lines_day = [head]
    srt = []
    n = 0
    for i, (s, gi, sid, t0, t1, keys) in enumerate(segments_flat()):
        a = min(t0 + 0.9, t1 - 3.0)
        b = min(a + 5.0, t1 - 0.4)
        if b - a < 1.5:
            continue
        title = s["title"]
        lines.append("Dialogue: 0,%s,%s,Room,,0,0,0,,{\\fad(700,700)\\blur1}%s" % (ass_time(a), ass_time(b), title))
        lines.append("Dialogue: 0,%s,%s,Sub,,0,0,0,,{\\fad(700,700)}%s" % (ass_time(a + 0.25), ass_time(b), "%s  |  Christmas evening" % s["room"]))
        lines_day.append("Dialogue: 0,%s,%s,Room,,0,0,0,,{\\fad(700,700)\\blur1}%s" % (ass_time(a), ass_time(b), title))
        lines_day.append("Dialogue: 0,%s,%s,Sub,,0,0,0,,{\\fad(700,700)}%s" % (ass_time(a + 0.25), ass_time(b), "%s  |  Daylight tour" % s["room"]))
        n += 1
        srt.append("%d\n%s --> %s\n%s\n%s\n" % (n, "%02d:%02d:%02d,%03d" % (int(a) // 3600, int(a) // 60 % 60, int(a) % 60, int((a % 1) * 1000)),
                                              "%02d:%02d:%02d,%03d" % (int(b) // 3600, int(b) // 60 % 60, int(b) % 60, int((b % 1) * 1000)), title, s["room"]))
    with open(os.path.join(d, "titles.ass"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(d, "titles_day.ass"), "w") as f:
        f.write("\n".join(lines_day) + "\n")
    with open(os.path.join(d, "titles.srt"), "w") as f:
        f.write("\n".join(srt))
    return d


if __name__ == "__main__":
    print(make_csv())
    print(make_storyboard())
    print(make_titles())
    print("segments:", len(segments_flat()), "shots:", len(S.SHOTS), "total:", tc(S.TOTAL))
