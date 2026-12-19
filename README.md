# Pause-webtoons
Animation skill: short vertical (1080x1920) marketing animations for Pause, starring Kolurin and Kuwolskii (see `series/characters.md`).

Direction: a grounded, sitcom-style series. Scenes are filmed or generated with stand-ins who are then replaced by the characters (see `series/characters.md`).

- `lib/characters.js` - SVG rigs for both characters (Kolurin: locs, button-up; Kuwolskii: cap, hoodie), with joints you can animate.
- `lib/timeline.js` - two-speed GSAP timeline: rig parts step at 20 fps, everything else is smooth.
- `refs/` - Kim's original sketch and the AI character-sheet candidates made from it (`refs/chars1-board.jpg`).
- `episodes/01-bean-there/` - Ep. 01: they rebuild a broken café website. Open `index.html` to watch it in the browser; `01-bean-there.mp4` is the rendered video.
- `tools/render.js` - renders an episode to MP4: `node tools/render.js episodes/01-bean-there` (needs Playwright + ffmpeg).
- `series/concept.md` - the series concept: YouTube 16:9, about 3 min, world-jumping premise, production approach.
- `series/production-method.md` - how an episode gets made: keyframes first, then short animated shots; model candidates and costs.
- `kit2/` - the 3D rough engine, built on Codex's kit: Kim's faces + graphite cloth (`codexlib.py`), a rigged actor (`actor.py`), a CPU deferred renderer with shadows, AO, bounce, reflections, ink and hatching (`render.py`), shared sets (`sets.py`). See `series/render-tech.md`.
- `episodes/ep01-good-chair/` - Episode 1 (draft 10): `shots.py` (script + shot list), `build.py` (Chatterbox voices + timing), `k2/` (kit2 staging + assembly), `rough3d.mp4` (3D rough), `rough.mp4` (2D cut-out rough), `shotlist.md`.
- `episodes/ep02-grand-opening/` - Episode 2: `shots.py`, `voices.py` (Dia dialogue takes, two speakers at a time, listened back with Whisper), `sound.py` (generated ambience, crowd walla and foley), `build.py` (edit + mix + timing), `k2/` (1996 mattress store set, staging, VHS look, assembly).
- `series/ep01-script.md` - Episode 1 script draft ("The Good Chair"), written to dial in the two personalities.
- `series/pilot-barcelona.md` - pilot script: Kolurin (locs) and Kuwolskii (cap) in real-life Barcelona, plus the footage shot list.
- `tools/composite.js` - draws an animated cartoon shot on a transparent layer and lays it over a real video plate: `node tools/composite.js <shot.html> <plate.mp4> <out.mp4>`.
- `episodes/pilot-barcelona/` - pilot shots; `shot-01-tiles` is the first cartoon-over-video test (Veo clip from Google Flow).
- `tools/pause-browser/` - Pause Browser, our own Browserbase: a real Chrome on a home computer with its own profile, reachable from any session through a tunnel and a secret key. See its README.
- `tools/rig-preview.html` - both rigs side by side, including the back-view pose from the sketch.
