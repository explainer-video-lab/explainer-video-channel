"""Narration with word timings via edge-tts (Microsoft Edge online voices).

Usage:
    python tts_words.py <voice> <rate> <pitch> <text|@file.txt> <out.mp3>
    python tts_words.py vi-VN-NamMinhNeural -12% -16Hz "Ngay lúc này..." beat-01.mp3

Writes out.mp3 and out.words.json: [{"a": start_s, "b": end_s, "w": "word"}, ...].
List voices with:  edge-tts --list-voices
Retries with backoff, because the online service fails intermittently. If one text keeps failing while
others succeed, a word in it is the problem (e.g. a hyphenated loanword): respell it and retry.
Note: the text is sent to Microsoft's TTS service.
Needs: pip install edge-tts
"""
import asyncio
import json
import sys
import time

import edge_tts


async def synth(text, voice, rate, pitch, out):
    try:
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    except TypeError:  # older edge-tts versions emit word boundaries by default
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    words = []
    with open(out, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                a = ch["offset"] / 1e7
                words.append({"a": round(a, 3), "b": round(a + ch["duration"] / 1e7, 3), "w": ch["text"]})
    if not words:
        raise RuntimeError("no word boundaries received")
    return words


def main():
    if len(sys.argv) < 6:
        print(__doc__)
        sys.exit(1)
    voice, rate, pitch, text, out = sys.argv[1:6]
    if text.startswith("@"):
        text = open(text[1:], encoding="utf-8").read().strip()
    for attempt in range(15):
        try:
            words = asyncio.run(synth(text, voice, rate, pitch, out))
            break
        except Exception as e:  # network hiccups, ConnectionClosed, empty audio
            wait = min(30, 4 * (attempt + 1))
            print(f"tts retry {attempt + 1}: {e!r}; waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    else:
        sys.exit("TTS failed 15 times; try respelling unusual words in the text")
    stem = out[:-4] if out.lower().endswith(".mp3") else out
    with open(stem + ".words.json", "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False)
    print(len(words), "words ->", out)


if __name__ == "__main__":
    main()
