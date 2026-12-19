#!/usr/bin/env python3
"""
Ep02 voices with Dia-1.6B (nari-labs, Apache-2.0): whole exchanges are generated together, two
speakers at a time, so turn-taking, pace and "uh"s sound like people talking, not lines read
one by one. Each character's timbre comes from a short synthetic reference clip (Kokoro voices,
no real person). Every chunk is listened back with Whisper; bad takes are re-rolled. Lines are
then cut out of the chunk by word timestamps, which drives subtitles, mouths and the edit.

    python voices.py            # writes voice/chunks/*.wav + voice/chunks.json
"""
import difflib, hashlib, json, os, re, sys
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shots import SHOTS, VOICE_REF                     # noqa: E402

VOICE = os.path.join(HERE, "voice")
REFS = os.path.join(VOICE, "ref")
CH = os.path.join(VOICE, "chunks")
EP1REF = os.path.join(HERE, "..", "ep01-good-chair", "voice", "ref")
KOKORO = os.environ.get("KOKORO_DIR", "")
NONVERBAL = {"laughs", "clears throat", "sighs", "gasps", "coughs", "mumbles", "groans", "sniffs", "inhales", "exhales",
             "chuckle", "chuckles", "whistles", "sneezes"}
REF_LINES = {
    "am_michael": "Okay. Listen to me. I have been selling mattresses on this street for a long, long time.",
    "af_sky": "I don't want to. I have a juice box. It's apple. I'm not sharing it with you.",
    "am_puck": "Alright people, from the top! Big energy! Somebody get me a coffee, please!",
    "am_onyx": "Yeah. Sound's rolling. Whenever you're ready. I've got all day.",
    "am_liam": "Hey, how's it going. Got a package here for you guys. Just need a signature.",
}


def spoken(text):
    s = text.split("|")[-1]
    s = re.sub(r"\(([^)]*)\)", lambda m: f"({m.group(1)})" if m.group(1).lower() in NONVERBAL else "", s)
    s = re.sub(r"^\s*\.\.\.\s*", "", s)                    # Dia reads a leading "..." as "dot"
    s = re.sub(r"\s*\.\.\.\s*$", ".", s)
    s = re.sub(r"\s*\.\.\.\s*", ", ", s)
    return re.sub(r"\s+", " ", s).strip()


def words(t):
    t = re.sub(r"\([^)]*\)", " ", t.lower())
    t = re.sub(r"[^a-z0-9' ]", " ", t)
    rep = {"u": "you", "ur": "your", "yah": "yeah", "gonna": "going", "nineteen": "1996"}
    return [rep.get(w, w) for w in t.split()]


# ------------------------------------------------------------------ references
def make_refs():
    os.makedirs(REFS, exist_ok=True)
    meta_path = os.path.join(REFS, "refs.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    need = [v for v in set(VOICE_REF.values()) if v not in meta]
    if not need:
        return meta
    from faster_whisper import WhisperModel
    asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    tts = None
    for v in need:
        if v in ("K", "W"):
            a, sr = sf.read(os.path.join(EP1REF, v + ".wav"), dtype="float32")
        else:                                           # made by: KOKORO_DIR=... kokoro-venv python voices.py --raw
            a, sr = sf.read(os.path.join(REFS, "raw_" + v + ".wav"), dtype="float32")
        segs, _ = asr.transcribe(resample_poly(a, 16000, sr).astype(np.float32), word_timestamps=True)
        ws = [w for s in segs for w in s.words]
        end = None
        for i, w in enumerate(ws):                      # end on a full sentence, up to ~6 s
            if w.end <= 6.0 and w.word.strip()[-1:] in ".?!":
                end = i
        if end is None:
            end = max(i for i, w in enumerate(ws) if w.end <= 6.0)
        cut = ws[end].end + .06
        clip = resample_poly(a[:int(cut * sr)], 44100, sr).astype(np.float32)
        sf.write(os.path.join(REFS, v + ".wav"), clip, 44100)
        meta[v] = "".join(w.word for w in ws[:end + 1]).strip()
        print("ref", v, meta[v], flush=True)
    json.dump(meta, open(meta_path, "w"), indent=1)
    return meta


# ------------------------------------------------------------------ chunking
def chunks():
    """Consecutive lines become one take while: same scene block, <= 2 speakers, <= ~13 s,
    and no silent beat longer than 0.7 s in between (those stay as real pauses in the edit)."""
    out, cur, block = [], None, None
    def flush():
        nonlocal cur
        if cur and cur["lines"]:
            out.append(cur)
        cur = None
    for si, (sid, scene, framing, desc, evs) in enumerate(SHOTS):
        if scene == "insert":
            flush(); block = None
            continue
        b = scene
        for ei, ev in enumerate(evs):
            if ev[0] == "sfx":
                continue
            if ev[0] == "hold":
                if ev[1] > 0.7:
                    flush()
                continue
            who, text = ev[0], ev[1]
            opts = ev[2] if len(ev) > 2 else {}
            est = len(words(spoken(text))) / 2.7 + .4
            if cur is not None and (b != block or (who not in cur["who"] and len(cur["who"]) == 2) or cur["est"] + est > 13):
                flush()
            if cur is None:
                cur = dict(who=[], lines=[], est=0.0)
                block = b
            if who not in cur["who"]:
                cur["who"].append(who)
            cur["lines"].append(dict(shot=sid, ev=ei, who=who, text=text.split("|")[0], say=spoken(text)))
            cur["est"] += est
            if opts.get("gap", 0) > 0.7:
                flush()
    flush()
    return out


# ------------------------------------------------------------------ Dia
_model = _proc = _asr = None


def load():
    global _model, _proc, _asr
    if _model is None:
        import torch
        from transformers import AutoProcessor, DiaForConditionalGeneration
        torch.set_num_threads(int(os.environ.get("THREADS", os.cpu_count())))
        mid = "nari-labs/Dia-1.6B-0626"
        _proc = AutoProcessor.from_pretrained(mid)
        _model = DiaForConditionalGeneration.from_pretrained(mid, torch_dtype=torch.float32)
        from faster_whisper import WhisperModel
        _asr = WhisperModel("small.en", device="cpu", compute_type="int8")


def take(chunk, refs, seed):
    import torch
    load()
    tag = {w: f"[S{i + 1}]" for i, w in enumerate(chunk["who"])}
    prompt_audio, prompt_text = [], []
    for w in chunk["who"]:
        r = VOICE_REF[w]
        a, _ = sf.read(os.path.join(REFS, r + ".wav"), dtype="float32")
        prompt_audio += [a, np.zeros(int(.25 * 44100), np.float32)]
        prompt_text.append(f"{tag[w]} {refs[r]}")
    body, prev = [], None
    for l in chunk["lines"]:                          # Dia wants speakers to alternate: merge runs
        body.append(l["say"] if l["who"] == prev else f"{tag[l['who']]} {l['say']}")
        prev = l["who"]
    other = [w for w in tag if w != prev]
    close = f" {tag[other[0]]}" if other else ""      # ending on the next speaker's tag stops early cut-offs
    text = " ".join(prompt_text) + " " + " ".join(body) + close
    inputs = _proc(text=[text], audio=[np.concatenate(prompt_audio)], padding=True, return_tensors="pt", sampling_rate=44100)
    plen = _proc.get_audio_prompt_len(inputs["decoder_attention_mask"])
    torch.manual_seed(seed)
    n = int(chunk["est"] * 86 * 1.3 + 220)
    out = _model.generate(**inputs, max_new_tokens=n, guidance_scale=3.0, temperature=1.5, top_p=0.9, top_k=45)
    audio = _proc.batch_decode(out, audio_prompt_len=plen)[0]
    a = np.asarray(audio.cpu().numpy() if hasattr(audio, "cpu") else audio, np.float32).reshape(-1)
    a = resample_poly(a, 24000, 44100).astype(np.float32)
    loud = np.where(np.abs(a) > .015)[0]
    if len(loud):
        a = a[max(0, loud[0] - 600):loud[-1] + 2400]
    return a


def align(chunk, a):
    """Whisper the take, match its words to the script, return per-line (start, end) and a score."""
    segs, _ = _asr.transcribe(resample_poly(a, 2, 3).astype(np.float32), word_timestamps=True)
    hw = [(w.start, w.end, words(w.word)) for s in segs for w in s.words]
    heard = [(s, e, t) for s, e, ws in hw for t in ws]
    exp, owner = [], []
    for li, l in enumerate(chunk["lines"]):
        ws = words(l["say"])
        exp += ws; owner += [li] * len(ws)
    sm = difflib.SequenceMatcher(None, exp, [h[2] for h in heard], autojunk=False)
    score = sm.ratio()
    times = [[None, None] for _ in chunk["lines"]]
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            li = owner[blk.a + k]; s, e, _ = heard[blk.b + k]
            times[li][0] = s if times[li][0] is None else min(times[li][0], s)
            times[li][1] = e if times[li][1] is None else max(times[li][1], e)
    dur = len(a) / 24000
    # fill unmatched lines by interpolation between neighbours
    missing = [t[0] is None for t in times]
    for li, t in enumerate(times):
        if t[0] is None:
            prev_end = next((times[j][1] for j in range(li - 1, -1, -1) if times[j][1] is not None), 0.0)
            nxt = next((times[j][0] for j in range(li + 1, len(times)) if times[j][0] is not None), dur)
            t[0], t[1] = prev_end + .05, max(prev_end + .3, nxt - .05)
    for li, t in enumerate(times):
        t[0] = max(0.0, t[0] - .06); t[1] = min(dur, t[1] + .12)
    align.missing = missing
    return times, score, " ".join(h[2] for h in heard)


def ckey(c, refs):
    return hashlib.sha1(json.dumps([c["who"], [l["say"] for l in c["lines"]], [VOICE_REF[w] for w in c["who"]],
                                    [refs[VOICE_REF[w]] for w in c["who"]], 2]).encode()).hexdigest()[:12]


def load_asr():
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel("small.en", device="cpu", compute_type="int8")


def record(c, refs, label):
    """Record one take (or reuse it). If a line went missing, split the take around it and retry.
    Returns the list of takes that ended up covering these lines."""
    c["key"] = key = ckey(c, refs)
    path, jp = os.path.join(CH, key + ".wav"), os.path.join(CH, key + ".json")
    if os.path.exists(path) and os.path.exists(jp):
        entry = json.load(open(jp))
        if "missing" not in entry["lines"][0]:                    # older take: listen to it again
            load_asr()
            a, _ = sf.read(path, dtype="float32")
            times, score, heard = align(c, a)
            for l, m in zip(entry["lines"], align.missing):
                l["missing"] = m
            json.dump(entry, open(jp, "w"), indent=1)
    else:
        best = None
        for seed in range(3):
            a = take(c, refs, seed)
            times, score, heard = align(c, a)
            miss = list(align.missing)
            print(f"  {label} seed {seed} score {score:.2f} miss {sum(miss)} | {heard[:90]}", flush=True)
            if best is None or (sum(miss), -score) < (sum(best[4]), -best[1]):
                best = (a, score, times, heard, miss)
            if score >= .82 and not any(miss):
                break
        a, score, times, heard, miss = best
        a = a[:int(min(len(a) / 24000, times[-1][1] + .3) * 24000)]
        sf.write(path, a, 24000)
        entry = dict(who=c["who"], lines=[dict(l, start=round(t[0], 3), end=round(t[1], 3), missing=m)
                                          for l, t, m in zip(c["lines"], times, miss)],
                     score=round(score, 3), heard=heard, dur=round(len(a) / 24000, 3))
        json.dump(entry, open(jp, "w"), indent=1)
    miss = [l["missing"] for l in entry["lines"]]
    if not any(miss) or len(c["lines"]) == 1:
        return [c]
    i = miss.index(True)
    parts = [c["lines"][:i], c["lines"][i:i + 1], c["lines"][i + 1:]]
    out = []
    for k, ls in enumerate(parts):
        if ls:
            who = []
            for l in ls:
                if l["who"] not in who: who.append(l["who"])
            sub = dict(who=who, lines=ls, est=sum(len(words(l["say"])) / 2.7 + .4 for l in ls))
            out += record(sub, refs, f"{label}.{k}")
    return out


def main():
    refs = make_refs()
    os.makedirs(CH, exist_ok=True)
    cl = chunks()
    print(len(cl), "chunks", flush=True)
    final = []
    for ci, c in enumerate(cl):
        final += record(c, refs, f"chunk {ci}")
    manifest = {c["key"]: json.load(open(os.path.join(CH, c["key"] + ".json"))) for c in final}
    json.dump(manifest, open(os.path.join(VOICE, "chunks.json"), "w"), indent=1)
    json.dump([dict(key=c["key"], who=c["who"], lines=[(l["shot"], l["ev"]) for l in c["lines"]]) for c in final],
              open(os.path.join(VOICE, "plan.json"), "w"), indent=1)
    print("takes", len(final), "missing lines left",
          sum(l["missing"] for c in final for l in manifest[c["key"]]["lines"]), flush=True)


def raw():
    from kokoro_onnx import Kokoro
    tts = Kokoro(os.path.join(KOKORO, "kokoro-v1.0.onnx"), os.path.join(KOKORO, "voices-v1.0.bin"))
    os.makedirs(REFS, exist_ok=True)
    for v, line in REF_LINES.items():
        a, sr = tts.create(line, voice=v, speed=1.0, lang="en-us")
        sf.write(os.path.join(REFS, "raw_" + v + ".wav"), a, sr)


if __name__ == "__main__":
    raw() if "--raw" in sys.argv else main()
