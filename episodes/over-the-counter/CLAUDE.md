# Pause • Over the Counter

Start with preview.mp4 and Counter-script.txt. This is a 77.75 second, 24 fps vertical social rough. Preserve the original branch and work here. Read ../../series/characters.md and ../../series/ep01-script.md. This is an alternate original short, not The Good Chair. The pair accidentally solve the client's problem while trying to order lunch. The warm pencil studio wall comes from the existing studio plate. Garage Grill is fictional.

## Direction
Keep Kim's silhouettes, one forward visor, goatee, brows and fade. Maintain the 52-walker setup, grounded turns, incidental sleeve brushes without taps, Kolurin POV, contrasting performances and the order payoff. The 3D pass is for planning. Owners want cinematic stylization later with coherent faces and real motion. Avoid painted frame grids, stiff cutouts, targeting strangers with hands or a narrator sound. No publication of private recordings or speaker embeddings. Echo and Fenrir are temporary US voices. Prior Puck/George and Eric/Michael casts were rejected. Confirm each speaker's explicit consent before any voice matching. No personal recordings were used.

## Build
Extract production.zip and textures.zip here. Use Windows Python 3.12 x64 and FFmpeg on PATH. In the portable local bundle both archives are already unpacked and the studio plate is included, so skip Copy-Item. On GitHub restore the studio asset from the repository. Work from this directory.

    python -m venv env
    env\Scripts\python.exe -m pip install numpy scipy numba pillow opencv-python
    Copy-Item ../../plates/studio/studio-wide-push.mp4 . -ErrorAction Stop
    env\Scripts\python.exe stageprep.py
    env\Scripts\python.exe cut.py
    env\Scripts\python.exe counter.py
    ffmpeg -v error -xerror -i Counter.mp4 -f null -

The local bundle includes Turn.mp4, Turn.wav and compact head tracks. For this bundle run python turnbake.py before editing the physical performance. For GitHub run the following FIRST if Turn.mp4 is absent. Allow several GB of working space.

    New-Item -ItemType Directory reverse,reversepasses -Force
    env\Scripts\python.exe reverse.py batch 0 336
    env\Scripts\python.exe turnsound.py
    env\Scripts\python.exe turnfinish.py
    env\Scripts\python.exe turnbake.py
    env\Scripts\python.exe turncheck.py
    env\Scripts\python.exe turnreview.py
    & 'C:\Program Files\Blender Foundation\Blender 3.2\blender.exe' -b --factory-startup -t 2 -P turnblend.py
    & 'C:\Program Files\Blender Foundation\Blender 3.2\blender.exe' -b Turn.blend -P turnblendcheck.py

Turn-guide.txt covers footage, motion credits, depth and masks and the 14 second Blender blocking file. The studio is in counter.py only. history/ holds selected original earlier scripts and notes, grouped per pass. They are archival, not prerequisites. Many rely on external plates or superseded scratch files. Turn supersedes these. No Blender caches, repo duplicates of large old renders, voice models or private data should be committed.

## Recast
Each line has a zero-based cast/NN.wav (24 kHz mono) and cast/NN.json with [IPA token, start seconds, end seconds] relative to its take. Replace both together. episode.txt controls character, earliest start and words. cut.py makes a time sheet, timing.json, separate actors, effects and music and Counter.wav. Rerun cut.py then counter.py. Preserve 14 seconds for the station. Later cuts key off line indices. Keep line count or update studio() and sound cues. To regenerate synthetic takes optionally use the locked environment and download only kokoro-v1.0.onnx and voices-v1.0.bin from https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0

    python -m venv voice
    voice\Scripts\python.exe -m pip install --require-hashes --only-binary=:all: -r tts-lock.txt
    voice\Scripts\python.exe timedmodel.py
    voice\Scripts\python.exe speak.py

timedmodel.py exposes the duration tensor of this specific ONNX export. It does not change weights. Timing drives simplified viseme shapes, lip closure, rounding, teeth and partial jaw movement. No eye tracking or facial capture. The station uses projected mouth drawings anchored to head geometry. Studio performances blend hand-keyed upper body states over 3D meshes, with held poses, desk matte, shallow background and graphic inserts. Wrist contact, facial texture, transitions and mouth placement still need hand cleanup. Start with the POV, then the laptop handoff. Add real keyboard interaction, stronger listener reactions and full body staging before expensive stylization. Re-record before final timing. No video generation included.

