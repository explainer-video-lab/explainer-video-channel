# Production: from script to finished MP4

## Contents
1. Setup
2. Writing the script
3. The fact table
4. The episode plan (`episode.json`)
5. The scene page contract
6. Voice (TTS)
7. Music
8. Captions and safe zones
9. Rendering
10. Mixing
11. Thumbnails
12. Upload copies and QA

## 1. Setup

Create a `tools/` folder inside the user's project and install the toolchain there. A temporary folder can be wiped.

```
cd <project>/tools
npm init -y
npm i puppeteer-core ffmpeg-static
python -m venv venv
venv/Scripts/pip install edge-tts numpy scipy    # Windows; use venv/bin/pip on macOS/Linux
```

- The scripts look for Chrome/Edge in the standard install paths. Set `CHROME_PATH` to point at another browser.
- They use `ffmpeg-static` when it is installed and fall back to `ffmpeg` on PATH. Set `FFMPEG_PATH` to override.
- Copy the bundled `scripts/` into `tools/` so the project stays self-contained.

## 2. Writing the script

**Shorts (9:16, 45-90 s)**
- The first 1-2 seconds are the hook: a surprising claim or a question, shown as on-screen text at the same time it is spoken, for example "85% of all matter is something no one has ever seen."
- Body: 4-7 beats, one idea each, with each claim followed by its evidence.
- Payoff: answer what the hook promised, then tease the next part in one line.
- About 2.5-3 spoken words per second in most languages. A 60-second Short is about 150 words.

**Long episodes (16:9, 3-10 min)**
- Cold open with a striking fact about the viewer ("Right now, even sitting still, you are moving east at about 1,600 km/h…").
- Then the question, then 6-10 chapters, each one turn of the story.
- Close with "the real-world truth" and a one-line promise of the next episode.
- Chapters become the timestamps in the description, so give them clear names.

**Tone**
- Set the voice, music mood and pacing per series. A calm documentary uses a neutral voice and gentle pads. A mystery series uses a deep voice with slightly slower rate, lower pitch and light echo, plus drones, a heartbeat and dissonance.

**What to avoid**
- Bait clips. Most Shorts should carry their full idea on their own.
- Calls to action that do not work on the platform, such as "click the link below" on a Short. Shorts links are not clickable; use the Related-video feature instead.
- Copying another creator's script or look.

## 3. The fact table

Under the script, add one row per factual claim:

| Line in the script | Value used | Source |
|---|---|---|
| "About 85% of matter is dark" | Ordinary matter ≈4.9%, dark matter ≈26.5% of the energy budget, so about 84-85% of all matter | Planck 2018, A&A 641 A6 |

- Prefer review papers, agency pages (NASA/ESA) and the original discovery paper.
- Round sensibly, and hedge estimates and disputed points ("an estimated", "about", "may", "scientists think"). Simulations exaggerate scale for visibility; say so in the description.
- Show the table to the user together with the script.

## 4. The episode plan (`episode.json`)

One file per video. See `assets/episode.example.json`. Main fields:

- `w`, `h`, `fps`: 1920×1080 for long episodes, 1080×1920 for Shorts, 30 fps.
- `voice`, `rate`, `pitch`: edge-tts settings, for example `vi-VN-NamMinhNeural`, `-12%`, `-16Hz` for an eerie narrator. Use `edge-tts --list-voices` to see the options.
- `lead`, `tail`: silence before and after each beat's narration, in seconds.
- `beats[]`: one entry per beat, with:
  - `id`, `kind` (which scene to draw), `text` (narration);
  - `hl`: words to highlight in captions;
  - `subs`: caption text replacements, such as respellings the TTS needs but the viewer should not see;
  - `ev`: named visual events anchored to spoken words (`"boom": "explodes"`, or `"word#2+0.3"` for the second occurrence plus 0.3 s);
  - `music`: mood and hit hints for the music synthesizer.

Anchoring events to words keeps visuals in sync with narration even after a rewrite, because the timeline is rebuilt from the new audio.

## 5. The scene page contract

One HTML page per series draws every frame. Rendering is not screen recording: the renderer sets a time value and screenshots the result, so the page has to draw the same picture every time for the same `t`. Required:

```js
window.__ready = true;       // set once fonts, textures and models are loaded
window.__seek = (t) => {};   // draw the frame at t seconds, without relying on previous frames
window.__step = (dt) => {};  // optional: advance stateful simulations by a fixed dt
```

- **Determinism:** never use `Date.now()`, `performance.now()` or `requestAnimationFrame` timing for animation state. Use a seeded random generator.
- **Particles and physics:** step them with a fixed `dt` from `__step`, and make `__seek` either replay from 0 or tolerate jumps.
- **Data:** load the timeline (beat start times, word timings, events) from a JSON file passed as a query parameter (`?plan=run.json`).
- **Layout:** design at the output resolution in CSS pixels (`1080×1920`) and use `deviceScaleFactor: 1`.
- **Fonts:** load web fonts and `await document.fonts.ready` before setting `__ready`, or the first frames render in a fallback font.
- **three.js:** use `preserveDrawingBuffer: true` and render inside `__seek`.

`assets/scene-template.html` is a minimal working page that follows this contract (canvas 2D, captions, safe zones). Start new series from it.

## 6. Voice (TTS)

`python scripts/tts_words.py <voice> <rate> <pitch> "<text>" <out.mp3>` writes `out.mp3` plus `out.words.json` with per-word timings.

- Generate one file per beat, and cache it by a signature of voice, rate, pitch and text, so a rewrite only redoes the changed beats.
- edge-tts is a free online service, and it fails intermittently. The script retries with backoff.
  - If one beat keeps failing (15 or more retries) while others work, a word in it is probably the problem. Hyphenated loanwords did this in Vietnamese: "ác-xi-ôn" failed, "ác xi ôn" worked. Respell the word in the narration and keep the proper spelling in the captions through `subs`.
- Good starting values:
  - documentary: rate `+0%` to `+4%`;
  - host character: a bright voice at `+4%`;
  - mystery: rate `-10%` to `-12%`, pitch `-12Hz` to `-16Hz`, plus an echo added in the mix.
- edge-tts sends the narration text to Microsoft's online TTS service. Tell the user this if the script is private. An offline TTS engine can replace it, and the rest of the pipeline only needs an audio file and word timings.

## 7. Music

Generate the score yourself with numpy/scipy. It has no copyright risk and can follow the beat timeline exactly. Write it as a Python script that reads the timeline (beat starts, lengths, events) and writes a 44.1 kHz WAV.

| Mood | Layers |
|---|---|
| Calm documentary | Slow pads on a major or lydian scale, soft bell arpeggios, gentle swells at chapter changes |
| Mystery or eerie | Sub drone with slow beating, dissonant low pads (phrygian, tritones), breathy filtered noise "wind", a heartbeat under tense beats, a detuned music box, reverse swells into low booms on `hit` events, a short sting at the end |

- Seed the random generator so a re-render sounds the same.
- If the user supplies a track, confirm the license (YouTube Audio Library, a paid license, or their own music) and record it in `publish.md`.

## 8. Captions and safe zones

Burn captions into the video. Most Shorts and TikTok views are muted at first, and burned-in captions survive re-uploads.

- 1-2 lines, large type (about 56-72 px on 1080 wide), with a dark stroke or shadow. Highlight the key word in the accent color.
- Show each caption chunk while its words are spoken; the word timings give exact times.
- **9:16 safe zones (1080×1920):**
  - Keep the top ~120 px clear (platform UI). A small series tag fits at about y=120 and a hook title at about y=220.
  - Keep the bottom ~350 px clear (caption text, buttons, music ticker). Captions fit at about y=1250.
  - Keep the right ~140 px clear (like, comment and share buttons).
- **Long videos:** keep captions in the lower third and keep the bottom-right clear in the last 20 seconds for end-screen elements.

## 9. Rendering

```
node scripts/render_page.mjs <page.html> <out.mp4> --dur 83.4 --w 1080 --h 1920 --fps 30 --query "plan=run.json"
node scripts/render_page.mjs <page.html> part.mp4 --from 40 --dur 10 ...        # re-render one section
```

- **Stills before full renders:** add `--stills 1,12,28,45,60` to write JPEGs instead of a video. Join them into a contact sheet with ffmpeg `hstack` and look at it. Fix overlapping text, empty frames and unreadable labels here.
- **Speed:** expect about 2-6 frames per second, depending on the scene. Run long renders in the background and do metadata work meanwhile.
- **Settings:** the renderer encodes H.264 at CRF 18 with yuv420p, which is a good master. Mux the audio afterwards (`--audio mix.m4a`) or with ffmpeg.

## 10. Mixing

```
bash scripts/mix_voice_music.sh voice.wav music.wav out.m4a [music_volume=0.6] ["voice_filter"]
```

- Build `voice.wav` by placing each beat's MP3 at its start time: ffmpeg `adelay` per input, then `amix` with `normalize=0`.
- The script ducks the music under the voice (sidechain compressor) and normalizes the mix to -14 LUFS integrated with a -1.5 dBTP peak, which suits YouTube and TikTok.
- An optional voice filter adds character, for example a light echo for mystery narration: `aecho=0.8:0.6:55|130:0.18|0.10,highpass=f=60`.
- Measure the result with `ffmpeg -i out.m4a -af ebur128 -f null -`. Report the integrated loudness, and say plainly that you have not listened to it.

## 11. Thumbnails

- Build them as HTML at 1280×720 with `scripts/html_shot.mjs`. Reuse a striking frame from the video as the background, add a 3-6 word title in the series font, and optionally a small series badge.
- Check readability with a 320×180 downscale.
- Keep one template per series so viewers recognize it.
- Shorts thumbnails are picked from frames in the app, so make the first frame and the hook frame strong.

## 12. Upload copies and QA

- If the browser upload tool limits file size (for example 10 MB), run `bash scripts/under_10mb.sh in.mp4 out.mp4` for a two-pass copy that keeps the resolution. Shorts of 60-90 s fit well at 1080×1920.
- For long episodes, the user picks the full-size file in the upload dialog.
- Check before handing over:
  - duration;
  - resolution and fps (`ffprobe`);
  - file size;
  - loudness;
  - a contact sheet of 6-8 frames.
- List what you checked and what you could not check, which is how it sounds.
