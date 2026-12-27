# The McCallister House - cinematic 3D house tour (Blender 4.5 LTS)

A complete, runnable production kit for a 13-minute, 16:9, 4K-target cinematic architectural tour of
the Home Alone house (671 Lincoln Ave, Winnetka): red-brick Georgian, four levels, grand staircase,
fully furnished and decorated, in two versions: **day** and **Christmas evening**.

This is a working 3D environment and film pipeline, not a description. Everything is built
procedurally with Python from this folder.

> Preview stills are not stored in git: they are rebuilt by the `stills` workflow job (artifact
> `preview-stills`) or locally with `render_shots.py` (see *Run it*).

## What you get

- **Scene builder** - `build_scene.py` + `mccallister/`: house, exterior, 14 rooms with furniture,
  procedural PBR materials (two detail layers), day and Christmas lighting rigs, compositor, render
  presets, volumetrics and reflection probes.
- **Look features** - procedural instancing (repeated meshes share one datablock: 2 638 of 4 061
  objects in the Christmas scene), PBR micro-detail (fine bump, roughness break-up, fabric sheen),
  polished floors + planar reflection probes (real ray-traced floor reflections in Cycles), double
  Glare bloom (Fog Glow + Bloom) on emissive bulbs, lights and flames, volumetric light (low-density
  scatter domains in foyer, living, dining, upper hall, attic and outdoor night haze), and colour
  grading (lift/gamma/gain in the compositor + filmic S-curve, split-tone, vignette in assembly).
- **Cloud rendering** - `.github/workflows/render.yml`: GitHub Actions builds the scenes, checks the
  cameras, renders preview stills, a low-res animatic or (on a self-hosted GPU runner) the full film.
- **Camera path** - `mccallister/shots.py` + `cameras.py`: 19 storyboard beats in 23 camera setups,
  798 s, 24 fps, 19 152 frames, smooth Bezier keyframes, all cameras already in the .blend.
- **Storyboard** - `docs/STORYBOARD.md` (every shot, timecode, lens, move, keyframes, framing
  notes) and `docs/SHOT_LIST.csv`; both are generated from `shots.py` by `python3 tools/make_docs.py`
  (the same script writes `misc/titles*.ass` and `misc/titles.srt`).
- **Render tools** - `render_shots.py` (preview stills or resumable PNG sequences per shot) and
  `tools/render_all.sh` (build, render every shot, assemble); `tools/check_cameras.py` (ray-cast
  clearance test of every camera path: clipping and blocked views).
- **Editing and assembly** - `tools/assemble_video.py`: per-shot clips, 0.75 s cross-dissolves,
  fades, room-title overlays (`misc/titles.ass`, `misc/titles_day.ass`, `misc/titles.srt`), music
  bed, final MP4.
- **Production guide** - [docs/PRODUCTION_GUIDE.md](docs/PRODUCTION_GUIDE.md): lighting setups,
  render settings, per-shot render instructions, GPU guidance, editing steps, music notes.
- **Preview renders** - `renders/preview_christmas/stills/` and `renders/preview_day/stills/`
  (640x360 Cycles CPU stills made while testing the kit).

## Run it

```bash
# 1) build the two scenes (a few seconds)
blender -b --factory-startup -P build_scene.py -- --mode christmas --save scenes/scene_christmas.blend --quality final --gpu
blender -b --factory-startup -P build_scene.py -- --mode day       --save scenes/scene_day.blend       --quality final --gpu

# 2) quick still of one shot
blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --time 60 --quality preview

# 3) full film of one version: render every shot, then assemble (GPU strongly recommended)
tools/render_all.sh christmas final --gpu
tools/render_all.sh day       final --gpu
```

Needs Blender 4.5 LTS, ffmpeg 6.1+ (libx264, aac, xfade, libass) and python3. The 4K `final` preset is
3840x2160, 192 samples, OIDN denoising, AgX. See the production guide for time and disk estimates.

## Cloud render on GitHub Actions

Open the **Actions** tab -> *Render McCallister house tour* -> *Run workflow*:

| Input | Meaning |
|---|---|
| `job` | `stills` (preview stills of both versions), `animatic` (whole film at low res, 1 of every N frames), `full` (4K production on a self-hosted GPU runner) |
| `mode` | `christmas`, `day` or `both` |
| `shots` | `all` or a list such as `S01,S07,S13A` |
| `every` | animatic frame step (default 12 -> 1 596 frames, about 1-2 h on a free runner) |
| `res`, `samples` | stills / animatic resolution and Cycles samples |
| `quality` | preset for `full`: `preview`, `draft` or `final` |
| `grade`, `titles` | film grade (on/off) and room-title burn-in for the animatic |

The workflow downloads Blender 4.5.9 LTS, installs ffmpeg and DejaVu fonts, builds the scene, runs
`tools/check_cameras.py`, renders and assembles, then uploads the MP4/PNG stills as a build
artifact. The `stills` job also runs on every push to `main`. `full` needs a self-hosted runner with
a CUDA/OptiX GPU and the labels `self-hosted` and `gpu` (GitHub-hosted runners have no GPU).

## Status of this kit

- Both scenes build headlessly and have been rendered to preview stills (640x360, 20 samples)
  across all 23 setups to check framing and lighting. Preview stills are lo-fi on purpose; the
  current stills include the instancing, PBR detail, reflections, bloom, volumetrics and grade.
- `tools/check_cameras.py` reports 207 samples checked, 0 flagged (no surface closer than 0.20 m,
  no view blocked within 0.45 m) for both scenes. Volume domains are ignored by the check.
- The assembly script was tested end-to-end on synthetic 2-clip frame sequences: per-shot clips,
  xfade dissolve, fades, film grade, silent audio track, correct duration and frame count; the
  animatic frame-step mode (`--every`) was tested the same way.
- **The full 13-minute 4K film was not rendered here.** The build machine has 2 CPU cores, 3.8 GB
  RAM and no GPU; one 640x360 preview still takes 64-85 s with the volumetrics on. Run steps 1-3
  above on a machine with a CUDA/OptiX GPU, or use the workflow's `full` job, to get the 4K master.
- Room-title burn-in needs a serif font and ffmpeg with libass. The build machine had no fonts, so
  titles were only verified to run, not to show glyphs. The `.srt` can also be imported in any NLE.
- Lighting, furniture placement and camera keys were tuned from low-resolution preview stills, not
  from full-resolution frames. Expect to nudge exposure or camera keys once on your GPU machine
  (edit `mccallister/shots.py` / `mccallister/lighting.py`, rebuild, re-render).

## Folder map

```
build_scene.py        build the scene -> scenes/scene_<mode>.blend
render_shots.py       stills / frame sequences per shot
mccallister/          the procedural house, lighting, cameras, shot data
mccallister/volumes.py  volumetric scatter domains + planar reflection probes
.github/              GitHub Actions workflow (cloud render + video assembly)
docs/                 storyboard, shot list, production guide
misc/                 titles (.ass, .srt)
tools/                render_all.sh, assemble_video.py, check_cameras.py, make_docs.py
renders/              preview stills (and, after your render, frames/clips/final)
scenes/               built .blend files
```

Furniture, decor and the exact room look are original designs inspired by the film; the plan,
facade and four-level layout follow the real house at 671 Lincoln Ave.
