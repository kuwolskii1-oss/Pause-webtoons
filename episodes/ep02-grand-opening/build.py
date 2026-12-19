#!/usr/bin/env python3
"""
Ep02 edit + mix: lays the Dia takes (voice/chunks.json) on a timeline with the beats from
shots.py, cuts shots on line starts, adds ambience and foley from sound.py, and writes
  timing.json   shots, lines, per-speaker mouth opening per frame (for kit2)
  voice/_mix.wav  the full mix (dialogue + ambience + foley), 48 kHz
  shotlist.md
"""
import json, math, os, sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shots import SHOTS, NAMES                          # noqa: E402
import sound                                            # noqa: E402

SR, FPS = sound.SR, 24
VOICE = os.path.join(HERE, "voice")
PRE = .12          # cut to a speaker slightly before they talk


def load_chunks():
    man = json.load(open(os.path.join(VOICE, "chunks.json")))
    plan = json.load(open(os.path.join(VOICE, "plan.json")))
    by_ev = {}
    for c in plan:
        m = man.get(c["key"])
        if m is None:
            continue
        a, sr = sf.read(os.path.join(VOICE, "chunks", c["key"] + ".wav"), dtype="float32")
        a = resample_poly(a, SR, sr).astype(np.float32)
        for i, (sid, ev) in enumerate(c["lines"]):
            by_ev[(sid, ev)] = (c["key"], i, m, a)
    return by_ev


def timeline():
    by_ev = load_chunks()
    t = 0.0
    shots, lines, sfx, dlg = [], [], [], []
    placed = {}                    # chunk key -> absolute start
    cut = {}                       # chunk key -> where the not-yet-placed audio starts (chunk time)
    for sid, scene, framing, desc, evs in SHOTS:
        s0 = None
        for ei, ev in enumerate(evs):
            if ev[0] == "sfx":
                sfx.append((t, ev[1], ev[2] if len(ev) > 2 else {}, scene))
                s0 = t if s0 is None else s0
                continue
            if ev[0] == "hold":
                s0 = t if s0 is None else s0
                t += ev[1]
                continue
            hit = by_ev.get((sid, ei))
            if hit is None:
                continue
            key, i, m, a = hit
            ln = m["lines"][i]
            mega = ev[0] == "D" and scene == "1996"
            if key not in placed:              # a new take starts here
                placed[key] = t - ln["start"]
                cut[key] = 0.0
            base = placed[key]
            st, en = base + ln["start"], base + ln["end"]
            nxt = m["lines"][i + 1]["start"] if i + 1 < len(m["lines"]) else m["dur"]
            if s0 is None:
                s0 = max(t if not shots else shots[-1]["end"], st - PRE)
            lines.append(dict(who=ev[0], text=ln["text"], start=round(st, 3), end=round(en, 3), shot=sid,
                              e=(ev[2] if len(ev) > 2 else {}).get("e")))
            gap = (ev[2] if len(ev) > 2 else {}).get("gap", 0.0)
            last_in_chunk = i == len(m["lines"]) - 1
            # audio for this line: from the last cut to halfway into the silence before the next line
            c1 = m["dur"] if last_in_chunk else (ln["end"] + nxt) / 2
            if gap > 0 and not last_in_chunk:
                dlg.append((base + cut[key], a[int(cut[key] * SR):int(c1 * SR)], mega, key))
                cut[key] = c1
                placed[key] = base + gap          # the rest of the take slides later by the gap
            elif last_in_chunk:
                dlg.append((base + cut[key], a[int(cut[key] * SR):int(c1 * SR)], mega, key))
            t = max(t, (base + m["dur"]) if last_in_chunk else en) + gap
        if s0 is None:
            s0 = t
        if shots:
            shots[-1]["end"] = round(s0, 3)
        shots.append(dict(id=sid, scene=scene, framing=framing, desc=desc, start=round(s0, 3), end=round(t, 3)))
    # each shot ends where the next starts
    for a, b in zip(shots, shots[1:]):
        a["end"] = b["start"]
    shots[-1]["end"] = round(t, 3)
    return shots, lines, sfx, dlg, t


def mix(shots, lines, sfx, dlg, total):
    n = int((total + 2) * SR)
    D = np.zeros(n, np.float32); A = np.zeros(n, np.float32)
    for st, a, mega, key in dlg:
        if len(a) == 0:
            continue
        if mega:
            a = sound.megaphone(a, SR) * 1.6
        a = a / (np.abs(a).max() + 1e-9) * .5
        i = int(st * SR)
        D[max(0, i):i + len(a)] += a[max(0, -i):len(D) - i]
    # ambience by scene: studio room tone, the frozen tape hum, then the store once it unpauses
    for sh in shots:
        i0, i1 = int(sh["start"] * SR), int(sh["end"] * SR)
        if sh["scene"] == "studio":
            A[i0:i1] += sound.room(sh["end"] - sh["start"] + .1)[:i1 - i0]
        elif sh["scene"] == "1996":
            A[i0:i1] += sound.tape_hum(sh["end"] - sh["start"] + .1)[:i1 - i0]
    for st, name, o, scene in sfx:
        x = sound.cue(name, o)
        if name in ("room", "vhs_room"):
            continue
        if name in ("crowd", "jingle"):           # runs until we leave 1996
            end = next(s["start"] for s in shots if s["start"] > st and s["scene"] == "insert")
            x = x[:int((end - st) * SR)]
            f = int(.3 * SR); x[-f:] *= np.linspace(1, 0, f)
        i = int(st * SR)
        A[i:i + len(x)] += x[:n - i]
    # the commercial on the TV: Dale's "...covered." through the set's speaker
    tv = next((s for s in shots if s["id"] == "46"), None)
    dale = next((l for l in lines if l["who"] == "G" and "covered" in l["text"]), None)
    if tv and dale:
        a = D[int(dale["start"] * SR):int(dale["end"] * SR)].copy()
        a = sound.tv(a, SR) * .8
        i = int((tv["start"] + .9) * SR); A[i:i + len(a)] += a
    # duck ambience under dialogue
    env = np.convolve(np.abs(D), np.ones(int(.2 * SR)) / int(.2 * SR), "same")
    duck = 1 - .45 * np.clip(env * 20, 0, 1)
    out = D + A * duck
    out = out / max(1.0, np.abs(out).max() / .95)
    return out[:int(total * SR)]


def mouths(lines, total, dlg):
    nf = math.ceil(total * FPS)
    who_set = {l["who"] for l in lines}
    m = {w: np.zeros(nf) for w in who_set}
    full = np.zeros(int((total + 2) * SR), np.float32)
    for st, a, mega, key in dlg:
        i = int(st * SR); full[max(0, i):i + len(a)] += a[max(0, -i):len(full) - i]
    hop = SR // FPS
    for l in lines:
        for f in range(int(l["start"] * FPS), min(nf, int(l["end"] * FPS) + 1)):
            seg = full[f * hop:(f + 1) * hop]
            m[l["who"]][f] = max(m[l["who"]][f], float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0)
    out = {}
    for w, v in m.items():
        pk = np.percentile(v[v > 0], 95) if (v > 0).any() else 1
        v = np.clip((v - .01) / max(pk, 1e-6), 0, 1)
        out[w] = [round(float(x), 3) for x in np.convolve(v, [.25, .5, .25], "same")]
    return out


def main():
    shots, lines, sfx, dlg, total = timeline()
    audio = mix(shots, lines, sfx, dlg, total)
    sf.write(os.path.join(VOICE, "_mix.wav"), audio, SR)
    json.dump(dict(fps=FPS, total=round(total, 3), shots=shots, lines=lines, mouth=mouths(lines, total, dlg)),
              open(os.path.join(HERE, "timing.json"), "w"))
    rows = ["# Episode 2, \"Grand Opening\": shot list (draft 1)", "",
            "Dia voices (two speakers per take), generated ambience and foley.", "",
            "| Shot | Time | Framing | What we see | Lines |", "|---|---|---|---|---|"]
    for s in shots:
        ls = [f"**{NAMES[l['who']].title()}:** {l['text']}" for l in lines if l["shot"] == s["id"]]
        rows.append(f"| {s['id']} | {int(s['start'] // 60)}:{s['start'] % 60:04.1f} | {s['framing']} | {s['desc']} | {'<br>'.join(ls)} |")
    rows += ["", f"**Total: {int(total // 60)}:{total % 60:04.1f}**"]
    open(os.path.join(HERE, "shotlist.md"), "w").write("\n".join(rows) + "\n")
    print(f"total {total:.1f}s, {len(lines)} lines, {len(shots)} shots")


if __name__ == "__main__":
    main()
