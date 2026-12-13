---
name: city-arc-film
description: >-
  End-to-end production workflow for creating viral Claude-style "City Arc" match-cut
  promotional films (城市弧度宣传片 / 致敬Claude宣传片) for any city, region, or brand.
  Use whenever the user asks to make a city promotional video with an arc match-cut
  effect, recreate the Claude Opus arc commercial style, generate a 18-shot locked-arc
  storyboard, animate locked-camera clips with Google Flow / Veo / Omni / Kling / Jimeng,
  or assemble beat-synced 16:9 and 9:16 Douyin city films with serif/calligraphy titles
  and traditional red seal stamps.
---

# City Arc Film (`city-arc-film`)

Produce a complete 19–20 second **Arc Match-Cut City Film** (inspired by the Claude arc commercial trend) for **any city** with pixel-locked bottom-arc continuity, macro-to-aerial scale contrast, locked-camera AI micro-motion, beat-synced hard cuts, refined Chinese/English typography, and a traditional red seal finale.

## Core Principles

1. **Lock the geometry BEFORE generating images**: Generate a clean, text-free 16:9 convex dome blueprint (`arc_composition_template.png`) first and pass it as a strict composition reference to every single shot. Never try to align mismatched shots in post.
2. **Authentic local identity > generic AI scenery**: Always use authentic landmarks, local crafts, heritage architecture, and iconic hometown foods so locals instantly recognize their city.
3. **Human-in-the-loop checkpoints before spending video credits**: Complete all 18 high-res stills and get user approval on the visual board + ending font style **before** running any image-to-video (I2V) generation.
4. **Locked-off camera for I2V**: In every video generation prompt, explicitly enforce a static tripod camera (`static locked-off camera, zero zoom, zero pan`) and animate only ambient elements (water ripples, rising steam, swaying lanterns, light trails, net bloom, twinkling skyline) so the arc never drifts during hard cuts.

## Prerequisites & Environment

Create an isolated Python environment with Pillow, NumPy, and `imageio-ffmpeg` (which bundles `ffmpeg` with zero system install required):

```bash
uv venv .venv
uv pip install --python .venv/bin/python pillow numpy imageio-ffmpeg
```

## 5-Stage Production Workflow

### Stage 1: Project Setup & Master Arc Blueprint

1. Create a clean project workspace `<project_dir>` containing `guide/`, `keyframes/`, `videos/`, `audio/`, and `output/`.
2. Generate the 16:9 master arc blueprint and red QA overlay using [make_guides.py](./scripts/make_guides.py):
   ```bash
   .venv/bin/python skills/city-arc-film/scripts/make_guides.py --out-dir <project_dir>/guide
   ```
   - `guide/arc_composition_template.png`: Text-free dark-dome-over-light-sky silhouette (`cx=960, cy=1800, R=1280`, apex at `y=48.1%`, edges at `y=88.3%`). Feed this to the image model.
   - `guide/arc_overlay_red.png`: Transparent red master-arc curve + title safe-zone box for visual QA.
3. Plan **18 shots across 5 narrative chapters** and write `<project_dir>/storyboard.json` following [storyboard-formula.md](./references/storyboard-formula.md) and [ningbo-storyboard.json](./examples/ningbo-storyboard.json). Confirm the shot list and ending red seal name (e.g., `甬城`, `姑苏`, `钱塘`) with the user.

### Stage 2: Batch-Generate 18 Pixel-Locked 2K Keyframes (Review Checkpoint 1)

1. Generate all 18 widescreen 16:9 stills (`keyframes/shot_01.png` .. `shot_18.png`), always attaching `guide/arc_composition_template.png` as the strict composition blueprint and specifying `NO text, NO letters, NO watermarks, NO borders`.
   - For zero-cost 2K generation via Google AI Pro in **Google Flow (Nano Banana 3)**, follow [flow-automation.md](./references/flow-automation.md).
   - Alternative backends: Gemini API (`gemini-nano-banana-3`), Kling Image, Jimeng, or Flux/ControlNet.
2. Render the 3×6 visual review board, red-arc alignment QA board, and 4-style ending font comparison board using [make_review_board.py](./scripts/make_review_board.py):
   ```bash
   .venv/bin/python skills/city-arc-film/scripts/make_review_board.py \
     --project-dir <project_dir> --ending-style B
   ```
3. **Inspect both `output/review_board.jpg` and `output/review_board_arc_check.jpg` visually**. Regenerate any single shot whose arc deviates noticeably from the red curve or contains unwanted text artifacts.
4. Present the review boards and `output/ending_font_options.jpg` (Options A/B/C/D) to the user for approval before spending video generation credits.

### Stage 3: Locked-Camera Micro-Motion Video Generation (I2V)

1. Convert each approved keyframe (`shot_01` .. `shot_18`) into a short first-frame-locked video clip (`videos/shot_01.mp4` .. `shot_18.mp4`).
   - **Recommended credit-saving setup on Google Flow (`Omni 1.2 Flash`)**: Select `视频` → `帧` (Start Frame only) → `16:9` → `720p` → `x1` → **3 seconds** for Shots 01–17 (~9 credits each) and **5 seconds** for Shot 18 ending (~15 credits). Total ≈ 168 credits for all 18 real AI videos. See [flow-automation.md](./references/flow-automation.md).
   - Alternative backends: Gemini API (`gemini-omni-1.2-flash`), Veo, Kling, or Seedance.
2. Spot-check generated clips across early, middle, and ending shots to confirm zero camera drift and natural ambient motion.

### Stage 4: Beat-Grid Alignment & Soundtrack

1. Place your target BGM track in `<project_dir>/audio/` (original music via Flow Music / Lyria / Suno, or a reference rhythm track for Douyin challenge timing).
2. Snap all 18 cut durations onto exact musical downbeats using [snap_beats.py](./scripts/snap_beats.py):
   ```bash
   .venv/bin/python skills/city-arc-film/scripts/snap_beats.py \
     <project_dir>/audio/bgm.wav --out <project_dir>/audio/snapped_timings.json
   ```
   - See [typography-and-beats.md](./references/typography-and-beats.md) for the signature **19.2s acceleration + 16.0s breath + 17.2s finale drop** timing curve.

### Stage 5: Final Cinema Composition & Multi-Format Export

1. Assemble all 18 videos, unified subtle film grading, typography overlays, ending calligraphy + red seal fade-in, and mastered audio using [compose_film.py](./scripts/compose_film.py):
   ```bash
   .venv/bin/python skills/city-arc-film/scripts/compose_film.py \
     --project-dir <project_dir> \
     --ending-style B \
     --audio <project_dir>/audio/bgm.wav \
     --timings <project_dir>/audio/snapped_timings.json
   ```
2. This outputs three ready-to-publish files in `<project_dir>/output/`:
   - `master_1080p.mp4`: 1920×1080 16:9 master with mastered audio.
   - `douyin_9x16.mp4`: 1080×1920 cinema-framed vertical edition preserving the full uncropped 16:9 arc.
   - `master_1080p_nosound.mp4`: Silent 1080p master for syncing directly to trending Douyin challenge audio.
3. **Final Verification**: Watch the exported `master_1080p.mp4` and `douyin_9x16.mp4` end-to-end to verify audio sync, arc continuity, title readability, and ending seal timing, then deliver along with platform-ready copywriting & pinned-comment hooks (see [storyboard-formula.md](./references/storyboard-formula.md)).
