# Production guide - "The McCallister House" cinematic tour

A complete, runnable Blender 4.5 LTS production kit for a 13-minute architectural house-tour film
of the Home Alone McCallister house (671 Lincoln Ave, Winnetka): red-brick Georgian, 1920/21,
symmetrical front, central grand staircase, four levels (ground, second, attic, basement).

Everything in this folder is generated procedurally from Python. No external models, textures, HDRI
or fonts are needed to build the scenes.

* Film length: **13:18** (798 s, 24 fps, 19 152 frames), 16:9.
* 19 storyboard beats, covered by **23 camera setups** (beat 13 is split into S13A-S13E).
* Two versions with identical camera work: **day** (daylight architectural tour) and **christmas**
  (evening, warm interior lights, lit trees, exterior Christmas lights).
* Target master: 3840x2160, H.264 CRF 12-14, 24 fps, 48 kHz stereo AAC.

---

## 1. Deliverables in this folder

| Path | What it is |
|---|---|
| `build_scene.py` | Builds the whole house from scratch and saves a `.blend` scene. |
| `render_shots.py` | Renders preview stills or resumable PNG frame sequences for any shot. |
| `mccallister/kit.py` | Low-level mesh helpers (boxes, walls, cylinders, extrusions...). |
| `mccallister/mats.py` | ~130 procedural PBR materials (brick, wood, glass, fabrics, metals...). |
| `mccallister/config.py` | Dimensions, levels, window and door tables, colour temperature helper. |
| `mccallister/architecture.py` | Shell, openings, portico and stoop, dormers, chimneys, roof, all three stairs. |
| `mccallister/exterior.py` | Lawn, street, horseshoe driveway, walk, hedges, trees, treehouse, fence, lamps. |
| `mccallister/christmas.py` | Bulbs, light strings, garlands, wreaths, Christmas trees, exterior lights. |
| `mccallister/lighting.py` | Day and Christmas lighting rigs, world gradients, quality presets, render settings, compositor (Fog Glow + Bloom + colour balance). |
| `mccallister/volumes.py` | Volumetric light domains (volume scatter boxes) and EEVEE planar reflection probes on the floors. |
| `.github/workflows/render.yml` | GitHub Actions: build, camera check, preview stills, low-res animatic, or full GPU render. |
| `mccallister/furn_*.py` | Furniture and decoration for foyer, living, dining, kitchen, den, powder room, 3 bedrooms, 2 bathrooms, attic, basement. |
| `mccallister/shots.py` | Single source of truth for the camera path: 23 shots, keyframes, lenses, descriptions. |
| `mccallister/cameras.py` | Turns `shots.py` into Blender cameras, look-at targets, Bezier animation and timeline markers. |
| `docs/STORYBOARD.md` | Full camera storyboard: every shot, timecode, frame range, lens, move, keyframes, framing notes. |
| `docs/SHOT_LIST.csv` | The same shot list as a spreadsheet-friendly table. |
| `misc/titles.ass`, `misc/titles_day.ass`, `misc/titles.srt` | Elegant room-title overlays (burn-in via ffmpeg, or import the SRT in any NLE). |
| `tools/render_all.sh` | One-command production: build, render every shot of one version, assemble the MP4. |
| `tools/check_cameras.py` | Camera clearance check: ray-casts around and ahead of every camera along its whole path and flags clipping or blocked frames. |
| `tools/assemble_video.py` | Editing pipeline: PNG sequences -> clips -> cross-dissolves -> fades -> colour grade -> titles -> music -> final MP4. |
| `tools/make_docs.py` | Regenerates the storyboard, shot list and title files from `shots.py`. |
| `renders/preview_christmas/stills/`, `renders/preview_day/stills/` | Preview stills rendered on the build machine (640x360, 20 samples, Cycles CPU). |

---

## 2. Quick start

```bash
# 0) Requirements: Blender 4.5 LTS, ffmpeg 6.1+ (libx264, aac, xfade, libass), python3

# 1) Build the scene (creates scenes/scene_christmas.blend and scenes/scene_day.blend)
blender -b --factory-startup -P build_scene.py -- --mode christmas --save scenes/scene_christmas.blend --quality final --gpu
blender -b --factory-startup -P build_scene.py -- --mode day       --save scenes/scene_day.blend       --quality final --gpu

# 2) Optional: open the file and look around
blender scenes/scene_christmas.blend        # cameras are named Cam_S01 ... Cam_S19, Cam_S13A ... Cam_S13E

# 3) Preview stills of every shot (fast, low resolution)
blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --shots all --quality preview --stills --res 960x540

# 4) Camera check: every setup, 9 samples along its path (no GPU needed, seconds)
blender -b scenes/scene_christmas.blend -P tools/check_cameras.py

# 5) Full production of one version, shot by shot, then assembly (recommended: GPU machine)
tools/render_all.sh christmas final --gpu
tools/render_all.sh day       final --gpu
```

`tools/check_cameras.py` prints one line per sample (camera position, nearest-surface clearance,
distance to the first thing in the view direction) and exits non-zero if a camera comes closer than
0.20 m to any surface or the view is blocked within 0.45 m. On this kit it reports
`cameras checked: 207 samples, 0 flagged`. Re-run it after you edit `shots.py`.

`render_all.sh` is resumable: each shot is written as `renders/<mode>/frames/<SHOT>/f_#####.png`
and existing frames are skipped, so an interrupted run continues where it stopped.

---

## 3. Scene content

* **Exterior:** red-brick facade with white trim, side-gabled slate roof, two dormers, three brick
  chimneys, arched columned portico, stoop with steps, open front-door leaves, sash windows with
  muntins and shutters, horseshoe driveway, front walk, hedges, lawn, street, bare deciduous trees and
  pines, treehouse, iron fence with brick pillars, lamp posts.
* **Ground floor:** grand two-storey foyer with chandelier, grandfather clock, console and mirror;
  living room with fireplace, stockings, sofa, coffee table, grand piano, Christmas tree; dining room
  with long table, eight chairs, sideboard, another tree; kitchen with island, range, fridge, sink,
  breakfast nook; den/library with desk, bookshelves, armchairs; powder room; rear hall with bench.
* **Second floor:** master bedroom, master bathroom (tub, vanity, glass shower), bedroom 2,
  bedroom 3, hall bathroom, L-shaped corridor around the stairwell void with balustrade.
* **Attic:** Kevin's room under the rafters with bed, nightstand, toys, boxes, hanging lights,
  small Christmas tree, dormer windows.
* **Basement:** furnace, water heater, pipes, washer, dryer, laundry basket, storage shelves.

Rooms use floor-height aware furniture builders (`furn_kit.set_z`), so a room is furnished by one
call: `furn_upper.bedroom2("christmas")`.

---

## 4. Lighting setups

Selected with `--mode` in `build_scene.py` and left in the saved `.blend` files; nothing has to be
set up by hand.

| | Day (`--mode day`) | Christmas (`--mode christmas`) |
|---|---|---|
| World | Blue-sky gradient, strength 1.05, sun 4.2 W/m2 at ~35 deg elevation, warm-white 5600 K | Night gradient (deep blue), moon 0.10 W/m2, strength 1.05 |
| Interior | Room area lights at window positions, daylight 5200-5600 K, power x1.0 | Same fixtures at 3100 K, power x0.42, plus warm point lights inside pendant/chandelier shades |
| Decorative | - | ~50 m of exterior light strings (roof eaves, ridge, dormers, portico, wreaths, fence, trees), facade wash area lights 240 W each at 2900 K, lit Christmas trees (living, dining, foyer, attic), lamp posts |
| Exposure | AgX, +0.25 EV | AgX, +0.22 EV |
| Compositor | Fog Glow glare (subtle bloom) | Fog Glow glare (stronger, for the lights) |

Both rigs are defined in `mccallister/lighting.py` (`build_lights`, `setup_world`, `setup_render`)
and can be changed from one place.

---

## 5. Render settings

Presets in `mccallister/lighting.py` (`QUALITY`):

| Preset | Resolution | Samples | Adaptive threshold | Where |
|---|---|---|---|---|
| `tiny` | 640x360 | 16 | 0.04 | quick exposure check |
| `preview` | 960x540 | 32 | 0.03 | look development, animatics |
| `draft` | 1920x1080 | 64 | 0.02 | fast full-film pass, editing check |
| `final` | 3840x2160 | 192 | 0.01 | 4K master |

Common settings: Cycles, path tracing, OpenImageDenoise (albedo + normal passes), AgX view
transform, persistent data on, 24 fps, PNG RGBA output for frames. `render_shots.py --res WxH`
and `--samples N` override the preset for test renders.

`--gpu` enables CUDA or OptiX if available (`enable_gpu` in `lighting.py`); on a machine without a
supported GPU it is ignored and Cycles runs on CPU.

### Look features added on top of the base scene

| Feature | Where | What it does |
|---|---|---|
| Procedural instancing | `kit.mesh_obj()` | Every mesh is built at a local origin; identical geometry (same material, same shape) reuses one mesh datablock. Christmas scene: 4 061 objects on 1 318 meshes, 2 638 instanced objects. |
| PBR micro-detail | `mats.add_pbr_detail()` | Second shader layer on the plaster, wallpaper, timber, metal, fabric and leather materials (fine noise bump + roughness break-up; weave bump and sheen on fabrics; grain on leather) and a polish pass on 11 floor/counter materials. |
| Polished floors + planar reflections | `mats._POLISH`, `volumes._plane_probe()` | Marble checker, tiles, granite and wood floors get low roughness plus a clear coat, so Cycles ray-traces mirror-like reflections of the tree, windows and lights. Four EEVEE planar reflection probes sit on the foyer, living, dining and upper-hall floors. |
| Emissive bloom | `lighting._compositor()` | Two Glare nodes: wide Fog Glow (threshold 0.85-1.0, size 0.55-0.62) then tight Bloom (threshold 1.1-1.6, size 0.35-0.42). Emissive bulbs, strings, candles, windows and the furnace flame glow and bleed. |
| Volumetric light | `volumes.build_volumes()` | Low-density Volume Scatter boxes in foyer (two storeys), living, dining, upper hall, attic and a thin night haze outside (Christmas only). Anisotropy 0.55-0.6 for forward scattering; `cy.volume_step_rate = 2.0`. Disable with `build_scene.py --no-volumes`. |
| Colour grading | `lighting._compositor()`, `assemble_video.py --grade` | Compositor: lift/gamma/gain colour balance per version (Christmas warm highlights, cool shadows; day neutral). Assembly: filmic S-curve, split-tone, contrast/saturation and vignette (`--grade film`, default; `--grade off` disables). |

Volumetrics are the most expensive feature: a 640x360 / 20-sample preview still went from about
40-60 s to 64-85 s on the 2-core build machine. For fast look tests use `--no-volumes` at build
time, and keep volumes on for the final render.

### What the 4K render costs

Measured on the build machine (2 CPU cores, 3.8 GB RAM, no GPU): a 640x360 preview still with
20 samples takes **24-58 seconds**. A 3840x2160 frame with 192 samples has ~36x more pixels and ~10x
more samples and no GPU, so it is far beyond that machine (days per shot, and 3.8 GB RAM is near the
limit for a 4K path-traced frame).

Rough guide for the full 4K master (19 152 frames): on a desktop with an RTX 4070/4080 or better,
expect roughly 20-90 s per frame depending on room complexity and denoising, i.e. **4-15 hours per
version** with a single GPU. A 1080p `draft` pass is roughly 4-8x cheaper per frame (use it to check
timing, transitions and music before committing to 4K).

Frame storage: 19 152 4K PNGs at ~8-15 MB each is **150-290 GB** per version. Keep
`renders/<mode>/frames/` on a large disk and delete the clips folder after assembly if space is tight.

Recommended workflow on a GPU machine:

1. `--quality preview --shots all --stills` -> check all 23 framings in a few minutes.
2. `--quality draft` full animatic at 1080p -> assemble with `--fps 24` (no titles) -> watch the
   film for pacing, camera collisions and music length.
3. `--quality final --gpu` shot by shot (or `tools/render_all.sh christmas final --gpu`) -> assemble 4K.

---

## 6. Scene-by-scene rendering instructions

Every shot is one Blender camera driven by keyframes in `mccallister/shots.py`; `render_shots.py`
picks the right camera and frame range automatically. The shot IDs and frame ranges are in
`docs/STORYBOARD.md` and `docs/SHOT_LIST.csv`. A single shot can be rendered alone:

```bash
# one shot, full sequence, 4K final on GPU
blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --shots S07 --quality final --gpu --anim

# several shots in one process
blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --shots S01,S02,S03 --quality final --gpu --anim

# single still at an exact time, for checking light or framing (seconds on the film timeline)
blender -b scenes/scene_day.blend -P render_shots.py -- --mode day --time 326 --quality preview

# render a fraction of frames (animatic / test), every 2nd frame
blender -b scenes/scene_christmas.blend -P render_shots.py -- --mode christmas --shots all --quality draft --anim --every 2
```

| Beat | Shot | Area | Frames | Notes for the render |
|---|---|---|---|---|
| 1 | S01 | Aerial approach | 1-1008 | 28 mm, descending crane from over the street. Day: sun behind camera right; Christmas: moon + facade wash + lit roofline. |
| 2 | S02 | Front exterior reveal | 1009-1872 | 30 mm lateral dolly right to left, symmetric framing at t=60. |
| 3 | S03 | Approach to front door | 1873-2592 | 24 mm forward dolly along the walk and up the stoop. |
| 4 | S04 | Entering the house | 2593-3024 | 20 mm, pass between the open door leaves (doorway x -1.3..1.3, y -4.8). Do not widen the lens below 18 mm here. |
| 5 | S05 | Grand foyer reveal | 3025-4032 | 18 mm crane up and slow pan across console, mirror, clock and chandelier. |
| 6 | S06 | Staircase showcase | 4033-4896 | 22 mm tilt up the 17-riser staircase with garlands; strongest Christmas shot. |
| 7 | S07 | Living room | 4897-6192 | 18 mm dolly in, three pans: tree, fireplace with stockings, sofa and piano. |
| 8 | S08 | Dining room | 6193-7344 | 18 mm arc around the table; Christmas tree at the corner. |
| 9 | S09 | Kitchen | 7345-8496 | 18 mm dolly and pan; breakfast nook and basement-stair door. |
| 10 | S10 | Den, powder room, rear hall | 8497-9504 | 18 mm, three sub-moves inside one shot. |
| 11 | S11 | Ascending the staircase | 9505-10368 | 20 mm steady climb to the upper landing. |
| 12 | S12 | Second-floor hallway | 10369-11232 | 18 mm drift along the corridor and over the stairwell balustrade. |
| 13 | S13A | Master bedroom | 11233-11856 | 20 mm dolly in, pan to bed and window. |
| 13 | S13B | Master bathroom | 11857-12384 | 18 mm pan across tub, vanity and shower. |
| 13 | S13C | Bedroom 2 | 12385-13008 | 20 mm dolly in, pan to desk. |
| 13 | S13D | Bedroom 3 | 13009-13584 | 20 mm dolly in, slow pan. |
| 13 | S13E | Hall bathroom | 13585-14112 | 18 mm slow pan. Small room: sensor 18 mm, keep camera inside the door. |
| 14 | S14 | Kevin's attic bedroom | 14113-15120 | 18 mm glide and pan under the 8.1-10.8 m rafters. |
| 15 | S15 | Descending to the basement | 15121-15840 | 18 mm: through the kitchen to the stair top, down the 3 m stair shaft and out of the side gap at the bottom (y 4.0-4.8) past the furnace. |
| 16 | S16 | Furnace and laundry | 15841-16704 | 18 mm slow pan: furnace, water heater, washer, dryer, sink, paint-can shelves, clothesline with laundry. |
| 17 | S17 | Back up to the kitchen | 16705-17280 | 18 mm: back through the stair gap, up the stair, turn left into the kitchen at the stair top. |
| 18 | S18 | Exit through the front entrance | 17281-17856 | 20 mm exit walk from foyer out through the portico, pan to the front yard. |
| 19 | S19 | Final aerial - whole property | 17857-19152 | 24 mm crane up, pull back and arc; slow fade to black in the edit. |

Edit the camera path: open `mccallister/shots.py`, change keyframes `(time_s, cam_xyz, look_xyz)`
or the lens, then re-run `build_scene.py` (cameras are rebuilt) and `python3 tools/make_docs.py`
(docs, shot list and titles are regenerated).

---

## 7. Editing instructions

### Automatic assembly (ffmpeg)

```bash
python3 tools/assemble_video.py --mode christmas --fps 24 --dissolve 0.75 --crf 12 \
        --music misc/music_christmas.wav --out renders/final/mccallister_christmas_4k.mp4
```

The script:

1. encodes each `renders/christmas/frames/<SHOT>/f_#####.png` sequence to
   `renders/christmas/clips/<SHOT>.mp4` (H.264, CRF 14). Existing clips are reused unless
   `--reencode` is given;
2. joins the clips in storyboard order with 0.75 s cross-dissolves (`xfade`), which shortens the film
   from 798 s to about 781 s;
3. fades in from black (1.5 s) and out to black (2 s);
4. applies the film colour grade (`--grade film`, default): filmic S-curve, split-tone colour
   balance, contrast/saturation trim and vignette - warm highlights and cool shadows for Christmas,
   neutral and crisp for day (`--grade off` disables it);
5. with `--titles`, burns `misc/titles.ass` (Christmas) or `misc/titles_day.ass` (day): room name
   fades in 0.9 s after each cut and stays 5 s, lower left / lower third, letter-spaced serif;
6. adds the music bed: looped or trimmed to the film length, 2.5 s fade in and 4.5 s fade out,
   AAC 256 kb/s; with no `--music` it writes a silent 48 kHz stereo track.

Options: `--renders DIR` (frame root), `--allow-missing` (skip shots without frames, for partial
tests), `--fontdir DIR` (folder with a TTF for the titles when system fonts are missing),
`--grade film|off`, `--every N` (the shots were rendered every N-th frame, as in the animatic
job; the clip is then encoded at 24/N fps with a globbed frame pattern).
`--titles` needs ffmpeg built with libass and at least one serif font installed (Georgia, DejaVu
Serif, Liberation Serif, Times). Without a font the titles are silently empty; check one frame or
import `misc/titles.srt` in the NLE instead.

The test build of this kit had no fonts and used ffmpeg 6.1/7.x without fontconfig data, so the
title burn-in was only verified to run, not to show glyphs. On a normal desktop it works as is.

### Manual edit in DaVinci Resolve / Premiere / Final Cut

1. Import the PNG sequences (`renders/<mode>/frames/<SHOT>/`) as image sequences at 24 fps, or the
   per-shot clips from `renders/<mode>/clips/`.
2. Put them on the timeline in S01 ... S13A-E ... S19 order; shot durations are in
   `docs/SHOT_LIST.csv`.
3. Trim every cut by half the dissolve length (0.375 s) and add 0.75 s cross-dissolves, or simply
   butt-cut where the storyboard says "cut" (S04 -> S05) and dissolve elsewhere.
4. Add the exported music track; fade in 2.5 s, fade out over the last 5 s.
5. Titles: import `misc/titles.ass`/`.srt` (text and timing are aligned to the 798 s timeline, so
   apply them before tightening cuts) or rebuild the overlays by hand with the room names from the
   storyboard.
6. Grade: the frames are already AgX tone-mapped. If you grade in DaVinci, set the timeline to Rec.709
   and keep it light: a gentle contrast curve and a slight warm lift for Christmas.
7. Export: H.264 or H.265, 3840x2160, 24 fps, 35-60 Mb/s, AAC 320 kb/s, or ProRes 422 HQ for a master.

### Music

Use properly licensed or original music. Good sources: YouTube Audio Library (free, some need
credit), Epidemic Sound, Artlist, Musicbed, or generate an original bed. For a 13-minute film pick a
continuous ambient/cinematic piano-and-strings bed at 70-90 BPM; two or three cues cross-faded work
better than one 13-minute loop. Save it as `misc/music_christmas.wav` and/or `misc/music_day.wav`
(48 kHz stereo) and `assemble_video.py` (or `render_all.sh`) picks it up automatically.

If you synthesize a bed with Python, keep it 48 kHz stereo 16-bit WAV, length >= film length.

---

## 8. Looks, limits and polish notes

* **Photorealism:** this is a fully procedural scene. Geometry, furniture, lighting and materials are
  modelled in detail (bevels, muntins, balusters, garlands, books, cushions), and surfaces carry two
  procedural PBR layers (procedural noise/ramp colour, bump, roughness variation, coat, sheen), but
  they are still shaders, not scanned texture maps. For a photoreal finish, add image maps (brick,
  wood, fabric) to the materials in `mats.py` and an HDRI to the day world; the geometry, volumetrics,
  bloom, grade and this pipeline do not change.
* **Camera path:** keyframes were tuned against preview stills and verified with
  `tools/check_cameras.py` (0 flagged samples out of 207: 23 setups x 9 samples). It is a smooth
  Bezier path with auto-clamped handles, so fast pans are impossible by construction. The checker
  is a straight-line approximation between keyframes, so it is slightly stricter than the real
  Bezier path.
* **Room fidelity:** the plan (room positions, stair, four levels, symmetric facade) follows the real
  house. Furniture and decor are inspired by the film (grand staircase, lit tree in the living room,
  attic bedroom, furnace room) and are original designs, not screen-accurate props.
* **Titles** need fonts (see above).
* **Window glass** lets shadow rays through (transparent shadows) so daylight looks right and
  Christmas light strings stay bright.

---

## 9. Cloud render with GitHub Actions (`.github/workflows/render.yml`)

Trigger: **Actions -> Render McCallister house tour -> Run workflow** (or `git push` to `main`,
which runs the `stills` job only). Inputs: `mode` (christmas/day/both), `job` (stills/animatic/full),
`shots` (all or e.g. `S01,S07,S13A`), `every` (animatic frame step), `res`, `samples`, `quality`,
`grade`, `titles`.

| Job | Runner | What it does | Output |
|---|---|---|---|
| `stills` | `ubuntu-latest` (free) | download + cache Blender 4.5.9 LTS, `apt-get install ffmpeg fonts-dejavu-core`, build both scenes, `tools/check_cameras.py` on both, render preview stills of every setup | artifact `preview-stills` (PNG) |
| `animatic` | `ubuntu-latest` (free) | build, `render_shots.py --anim --every N --res 640x360 --samples 12` (default), then `assemble_video.py --every N --grade film --titles` with DejaVu fonts and music from `misc/music_<mode>.wav` if present | artifact `animatic` (MP4, `mccallister_<mode>_animatic.mp4`) |
| `full` | `[self-hosted, gpu]` | `tools/render_all.sh <mode> <quality> --gpu` shot by shot, then assemble 4K with titles, grade and music | artifact `film-<mode>-<quality>` (MP4) |

Notes:

* Free GitHub-hosted runners have 2 CPU cores, 7 GB RAM, 14 GB SSD and no GPU. A 4K `final` render
  cannot run there (size and time). Use `animatic` to see the whole film move at low resolution
  (default `every: 12` = 1 596 frames; expect roughly 1-2 hours plus assembly), and `full` on your
  own GPU machine registered as a self-hosted runner with labels `self-hosted` and `gpu` (install
  Blender 4.5 LTS, ffmpeg and fonts on that machine first; `BLENDER=blender` is passed by the job).
* Animatic clip timing: with `--every N` the assembly script encodes each shot at `24/N` fps from
  the existing frames, so shot lengths and dissolves stay correct without rendering every frame.
* Blender is cached between runs (`~/blender`, key `blender-4.5.9-linux-x64`); the first run
  downloads about 350 MB.
* Job timeouts are set to 350-355 minutes (GitHub's maximum is 360). If an animatic run is cut off,
  re-run with a larger `every`, fewer `shots`, or a GPU runner.
* Music: put a licensed track at `misc/music_christmas.wav` / `misc/music_day.wav` (or add a
  workflow step that downloads it from your own storage) - the scripts pick it up automatically.
