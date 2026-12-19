# Pause: production method (v1, November 2026)

How we make a 3-minute, 16:9 episode with Kolurin and Kuwolskii in any world. Built from our own tests plus a research pass. The research sources are mostly vendor blogs, so anything marked *unverified* gets tested before we rely on it.

## The principle
**Lock everything in still images, then animate short shots between locked stills.**

Our tests showed why:
- Image models (Nano Banana) keep Kim's drawn style, put the characters into a scene with the right pose and scale, and cost about 8 credits a try, so we can redo a frame until it's right (`plates/kf1`, `plates/kf2`).
- Video models drift. The video-swap tool turned Kolurin into a realistic stranger (`plates/replace1`). Research agrees: no model holds a character rigorously on-model for minutes, and Veo in particular pulls 2D characters toward realism unless the prompt locks the style.
- So video only ever has to get from one approved drawing to the next, a few seconds apart.

## The pipeline

### 0. Lock the assets (once)
- **Character pack**, all in Kim's style and teen proportions: front faces (done: `refs/kuwface1`, Kolurin in `plates/kf2/kf2-start-2`), a **colour sheet** (to do), 3/4 and back views, 6 expressions each. Research says 12–15 good images per character is the floor for any later training.
- **Home base set:** 3–4 fixed camera angles of the studio (wide, desk, door, device) as clean plates.
- Save both characters as reusable references in each video tool (Kling "Elements", Flow "Ingredients"/saved characters).

### 1. Script → shot list
Each beat or line is one shot of 3–8 seconds. A 3-minute episode is about 35–45 shots. Per shot: camera, who's in it, start pose, end pose, subtitle text.

### 2. Keyframes (the storyboard is the real work)
For every shot, make the **start frame**; for shots with action, also the **end frame**.
- World plate first (with stand-ins when the world is photoreal), then swap in the characters with the character pack as references.
- The prompt always carries the style lock: hand-drawn, Kim's pencil line, teen proportions, lit by the scene.
- **Approval gate:** the whole episode is reviewed as a board of stills before any video is generated. Stills are cheap; video isn't.
- The end frame of a shot is reused as the start frame of the next shot in the same setup, so the characters can't drift across a scene.

### 3. Animate
- **Default: start + end frame** (Kling keyframes, Veo "Frames to Video"), 4–8 s, with the action described and the style lock repeated.
- **For shots where the two frames are too far apart** (walking across a room, turning around): reference-to-video with the saved characters (Kling Elements, Veo Ingredients, Vidu Q3, Seedance 2), or add a middle keyframe.
- Budget two tries per shot.

### 4. Words and sound
- **Now:** subtitles, burned in by our own code, in each character's typing style.
- **Later:** cloned voices, then a lip-sync pass per speaking shot (dialogue recorded first, visuals timed to it).
- Music and sound effects added in the edit.

### 5. Edit
Assemble in code (ffmpeg, as already used for the tests): shots in order, subtitles, sound, then the Pause ending (`tools/append-endcard.sh`, to be made 16:9).

### 6. Check
Every shot is checked against the character pack before it goes in: faces, proportions, cap direction, goatee, no logos, style not gone realistic.

## Review gate: the animatic comes first
Before any keyframe or video is generated, every episode exists as an **animatic**: one card per shot, timed to temp voices, with subtitles (`episodes/ep01-good-chair/build.py`). The team watches it and signs off on the story, the jokes and the timing. Only then do keyframes get made, and the keyframe board gets a second sign-off before any video.

- **Audio first.** The voice track sets the length of every shot; pictures are cut to it, never the other way round.
- **Temp voices:** Kokoro (free, runs locally). Kuwolskii = `am_echo`, Kolurin = `am_fenrir`, same as Codex's temp cast. Placeholders only, until the team records or clones their own voices, and only with each speaker's consent.

## What Codex's "Over the Counter" taught us (branch `codex/over-the-counter`)
A 78-second rough short made with ChatGPT Codex: 3D blocking (CMU motion capture, a Python renderer), Kokoro temp voices with phoneme timings driving simple mouth shapes, and UI inserts.
- **Keep:** the script. It nails the formula: they solve the client's website by accident while failing to order lunch, and the lesson (show the burger, say where, let me order) lands as a joke. Also keep audio-first timing, phoneme timings for later lip sync, phone and website **UI inserts as punchlines**, and a POV shot.
- **Don't keep:** the look. Projected textures on 3D mannequins read as toys again (the "Roblox" problem), not as Kim's drawings. Use 3D only as invisible blocking for camera and staging, if at all.
- **Format:** it's 3:4 vertical, a good fit for Shorts and Reels. Episodes stay 16:9; shorts like this can be the vertical companion format.

## Temp voices: expressive, and always listened back
- Kokoro sounded like "Siri from 2010": the speed was fine (180-220 wpm), but every line had the same flat, read-out shape. The roughs now use **Chatterbox** (free, local, runs on CPU at about 2x realtime). It has `exaggeration` for energy and `cfg` for looseness, set per character in `TAKES` in shots.py.
- Each character's timbre comes from a short reference clip in `voice/ref/`. These clips are made from the old Kokoro takes, so they are all synthetic: no real person's voice.
- **Every take is listened back** with Whisper before it's used. If a take doesn't say the line, it is re-rolled (up to 4 seeds). What was heard, the words per minute and any long pauses go to `voice/takes.json`. Lines that still don't match are printed as CHECK at the end of the build.
- Interruptions and swallowed words are done for real: `Who the fuck~ // Fiddlesticks...` records the first chunk, then cuts it about 0.17 s into the bitten word, so you hear "fu—" and not a spelled-out letter.
- Still temporary. The next step is the team's own voices, with explicit consent, cloned or re-recorded.

## Which video model: decide by test, not by blogs
Candidates, from the research:

| Model | Why it's a candidate | To verify |
|---|---|---|
| **Kling 3.0 / 4.0** | Most-cited for character consistency; start/end frames; reusable "Elements" for a cast | In 4.0, keyframes and Elements may be separate modes |
| **Veo 3.1 in Flow** | Start/end frames, "Ingredients", cheap on a Google plan | Drifts 2D toward realism without a style lock; reports say Fast/Quality retire from Flow on 5 Dec 2026, leaving Lite (*unverified*) |
| **Vidu Q3** | Reference-to-video, 1–4 references, repeatedly described as strong for anime/2D | Faces reported "similar, not identical" |
| **Seedance 2.0** | Up to 9 reference images, multi-shot | Prices vary widely between providers |

**Bake-off:** the cold open of Episode 1 (4 shots, same keyframes) through Kling, Veo and one reference-to-video model. Pick the one that keeps the drawn style and the faces. Nobody has published a test of drawn characters inside a photoreal scene, so ours is the evidence.

## Is a LoRA needed?
Not yet. References plus approved keyframes are holding the characters in stills. Train one only if the bake-off shows the faces drifting inside video: an image LoRA costs roughly $2–8 a run and needs the 12–15 image character pack, which step 0 produces anyway.

## Rough cost of one episode
About 40 shots × 6 s = 240 s of video; with two tries each, about 480 s.
- **Kling via the Kie relay:** 18 credits per second measured, so about 8,600 credits for video plus about 1,000 for stills.
- **Flow on a Google AI Pro plan:** reportedly 1,000 credits a month; Veo 3.1 Lite cost us 10 credits a clip, so 80 clips ≈ 800 credits: about one episode a month per Pro account. Ultra plans carry 10–25× more.
- Stills in Flow are far cheaper than video and may be free on a plan.

## Open decisions
1. Drawn characters in photoreal worlds, or the whole world drawn (as `plates/kf2` did by accident)? Per world, possibly both.
2. The home-base world and the jump mechanism.
3. Colour palette for both characters.
4. Where generation runs: raise the relay allowance, or Pause Browser + Flow.
