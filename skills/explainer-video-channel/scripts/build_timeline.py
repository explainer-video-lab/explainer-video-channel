"""Turn an episode plan into a timeline: narration per beat, caption chunks, word-anchored events, voice track.

Usage:
    python build_timeline.py <epDir>          # reads <epDir>/episode.json

Writes into <epDir>:
    voice/NN-<id>.mp3 (+ .words.json, .key)   one narration file per beat, cached by voice/rate/pitch/text
    voice/voice.wav                           all beats placed at their start times (input for mix_voice_music.sh)
    run.json                                  timeline for the scene page: beats, captions, events, total duration

episode.json fields used (see assets/episode.example.json):
    w, h, fps, voice, rate, pitch, lead, tail, capMax, meta
    beats[]: id, kind, text?, len? (for silent beats), lead?, tail?, subs? [[spoken, shown]], hl? [words], ev? {key: anchor}
Anchors: a number (seconds after the beat's voice starts), "start", "end", or spoken words with an optional
occurrence and offset: "explodes", "black hole#2", "explodes+0.3", "explodes#2-0.2".
Needs: tts_words.py next to this script (edge-tts), and ffmpeg (FFMPEG_PATH, ffmpeg-static via node, or PATH).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))


def ffmpeg():
    if os.environ.get("FFMPEG_PATH"):
        return os.environ["FFMPEG_PATH"]
    try:  # ffmpeg-static installed with npm in the project tools folder
        p = subprocess.run(["node", "-e", "console.log(require('ffmpeg-static'))"], capture_output=True, text=True, cwd=HERE)
        if p.returncode == 0 and os.path.exists(p.stdout.strip()):
            return p.stdout.strip()
    except OSError:
        pass
    return shutil.which("ffmpeg") or "ffmpeg"


FF = ffmpeg()


def duration(path):
    err = subprocess.run([FF, "-i", path], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    return re.sub(r"[^\w]", "", s)


def resolve(anchor, words, vstart, vdur):
    """Absolute time of an anchor inside a beat whose voice starts at vstart."""
    if isinstance(anchor, (int, float)):
        return vstart + anchor
    m = re.match(r"^(.*?)(?:#(\d+))?([+-]\d+(?:\.\d+)?)?$", anchor.strip())
    text, nth, off = m.group(1).strip(), int(m.group(2) or 1), float(m.group(3) or 0)
    if text == "start":
        return vstart + off
    if text == "end":
        return vstart + vdur + off
    target = [norm(t) for t in text.split() if norm(t)]
    toks = [norm(w["w"]) for w in words]
    seen = 0
    for i in range(len(toks) - len(target) + 1):
        if toks[i:i + len(target)] == target:
            seen += 1
            if seen == nth:
                return vstart + words[i]["a"] + off
    raise ValueError(f"anchor not found in narration: {anchor!r}")


def with_punctuation(words, text):
    """TTS word boundaries usually drop punctuation; copy it back from the original narration text."""
    out, pos = [], 0
    for w in words:
        i = text.find(w["w"], pos)
        if i < 0:
            out.append(dict(w))
            continue
        j = i + len(w["w"])
        m = re.match(r"[.,!?;:…\"'”’)]+", text[j:])
        out.append({**w, "w": w["w"] + (m.group(0) if m else "")})
        pos = j + (len(m.group(0)) if m else 0)
    return out


def captions(words, vstart, beat, cap_max):
    """Group words into short caption chunks, breaking at punctuation or cap_max words."""
    words = with_punctuation(words, beat["text"])
    subs = beat.get("subs", [])
    hl = {norm(h) for h in beat.get("hl", [])}
    ends = lambda w: re.search(r"[.,!?;:…]$", w["w"])
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        # break at punctuation or at cap_max words, but don't strand a single sentence-final word
        if ends(w) or (len(cur) >= cap_max and not (nxt and ends(nxt) and len(cur) == cap_max)):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    out = []
    for c in chunks:
        text = " ".join(w["w"] for w in c)
        for spoken, shown in subs:
            text = text.replace(spoken, shown)
        out.append({"a": round(vstart + c[0]["a"], 3), "b": round(vstart + c[-1]["b"], 3), "t": text,
                    "hl": [w["w"] for w in c if norm(w["w"]) in hl]})
    for i in range(len(out) - 1):  # hold each caption until the next one starts if the gap is short
        if out[i + 1]["a"] - out[i]["b"] < 0.6:
            out[i]["b"] = out[i + 1]["a"]
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    ep_dir = sys.argv[1]
    ep = json.load(open(os.path.join(ep_dir, "episode.json"), encoding="utf-8"))
    vdir = os.path.join(ep_dir, "voice")
    os.makedirs(vdir, exist_ok=True)
    voice, rate, pitch = ep.get("voice", "en-US-GuyNeural"), ep.get("rate", "+0%"), ep.get("pitch", "+0Hz")
    t, beats, caps, ev, placed = 0.0, [], [], {}, []
    for i, b in enumerate(ep["beats"]):
        B = {"id": b["id"], "kind": b.get("kind", "default"), "start": round(t, 3)}
        if b.get("text"):
            f = os.path.join(vdir, f"{i + 1:02d}-{b['id']}.mp3")
            key = f[:-4] + ".key"
            sig = json.dumps([voice, rate, pitch, b["text"]], ensure_ascii=False)
            if not (os.path.exists(f) and os.path.exists(key) and open(key, encoding="utf-8").read() == sig):
                subprocess.run([sys.executable, os.path.join(HERE, "tts_words.py"), voice, rate, pitch, b["text"], f], check=True)
                open(key, "w", encoding="utf-8").write(sig)
            words = json.load(open(f[:-4] + ".words.json", encoding="utf-8"))
            lead, tail = b.get("lead", ep.get("lead", 0.4)), b.get("tail", ep.get("tail", 0.6))
            vdur = duration(f)
            vstart = t + lead
            B.update(len=round(lead + vdur + tail, 3), voiceStart=round(vstart, 3), text=b["text"])
            caps += captions(words, vstart, b, ep.get("capMax", 5))
            for k, a in (b.get("ev") or {}).items():
                ev[f"{b['id']}.{k}"] = round(resolve(a, words, vstart, vdur), 3)
            placed.append((f, vstart))
        else:
            B["len"] = float(b.get("len", 2.0))
            for k, a in (b.get("ev") or {}).items():
                ev[f"{b['id']}.{k}"] = round(t + (a if isinstance(a, (int, float)) else 0), 3)
        B.update({k: v for k, v in b.items() if k not in B and k not in ("ev", "subs")})
        beats.append(B)
        t += B["len"]
    total = round(t, 3)
    run = {"w": ep.get("w", 1920), "h": ep.get("h", 1080), "fps": ep.get("fps", 30), "total": total,
           "meta": ep.get("meta", {}), "beats": beats, "caps": caps, "ev": ev}
    json.dump(run, open(os.path.join(ep_dir, "run.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # voice track: every beat at its start time, padded to the total length
    out = os.path.join(vdir, "voice.wav")
    if placed:
        cmd = [FF, "-y", "-loglevel", "error"]
        for f, _ in placed:
            cmd += ["-i", f]
        parts = [f"[{k}:a]aresample=44100,adelay={int(s * 1000)}|{int(s * 1000)}[v{k}]" for k, (_, s) in enumerate(placed)]
        mix = "".join(f"[v{k}]" for k in range(len(placed)))
        fc = ";".join(parts) + f";{mix}amix=inputs={len(placed)}:normalize=0:duration=longest,apad,atrim=0:{total}[o]"
        subprocess.run(cmd + ["-filter_complex", fc, "-map", "[o]", "-ac", "2", out], check=True)
    print(f"{len(beats)} beats, {len(caps)} captions, {len(ev)} events, total {total}s -> run.json, voice/voice.wav")


if __name__ == "__main__":
    main()
