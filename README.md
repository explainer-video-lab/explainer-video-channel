# Explainer Video Channel

A Claude skill for running an educational video channel end to end: planning a channel and its series, writing fact-checked scripts, producing narrated videos from code, writing SEO metadata, and publishing to YouTube (long videos and Shorts), TikTok and X.

It packages a workflow that a solo creator used with Claude to launch a science channel. Starting from nothing, the channel published long 3D-simulation episodes, an avatar-hosted "What if…" series, and a 5-part mystery Shorts series cross-posted to TikTok and X. The skill is not limited to science: history, geography, finance explainers and any other "visuals + narration" format work the same way.

## What it helps with

- **Channel setup:** concept, series lines and time slots, and channel art made from HTML at exact sizes. It also covers safe account creation, with the user doing every password, code and CAPTCHA, and cleaning up auto-generated names and handles.
- **Scripts:** self-contained Shorts and long episodes, plus a fact table with a source for every number.
- **Production:**
  - an HTML/canvas/three.js scene page rendered frame by frame to MP4;
  - edge-tts narration with word timings, which drive captions and visual events;
  - synthesized music, mixed with ducking at -14 LUFS;
  - burned-in captions inside 9:16 safe zones;
  - thumbnails, and compressed upload copies.
- **SEO metadata:**
  - YouTube titles, descriptions with chapters, tags and settings;
  - Shorts titles and TikTok captions;
  - X threads checked against X's weighted 280-character limit (Vietnamese and CJK letters count double).
- **Publishing:**
  - YouTube Studio upload and scheduling, playlists and custom playlist covers;
  - TikTok Studio scheduling with the AI-content label;
  - X threads;
  - verification and a publishing log, with known UI pitfalls and their fixes.

## Install

**Claude Code** (terminal, desktop app or IDE), type in a Claude Code session:

```
/plugin marketplace add explainer-video-lab/explainer-video-channel
/plugin install explainer-video-channel@explainer-video-lab
```

Or from a shell: `claude plugin marketplace add explainer-video-lab/explainer-video-channel`, then `claude plugin install explainer-video-channel@explainer-video-lab`. To update later: `claude plugin marketplace update explainer-video-lab`.

**Claude apps with custom skills** (claude.ai, Claude desktop): download this repository (Code → Download ZIP), zip the `skills/explainer-video-channel` folder on its own so that `SKILL.md` is at the top of that folder, and upload it where your app manages skills (usually Settings → Capabilities → Skills). The bundled scripts need a machine with Node.js, Python and ffmpeg, so production and browser publishing work best in Claude Code or the desktop app.

## How to use

Ask Claude things like:

- "Help me start a YouTube channel that explains space with 3D animations, in Spanish."
- "Turn this topic into a 5-part Shorts series and write the scripts with sources."
- "Render part 2, then write the YouTube, TikTok and X metadata."
- "Schedule these five Shorts at 21:30 each day on YouTube and TikTok."

Claude asks for your approval before anything is uploaded, scheduled, posted or changed in an account.

## Requirements

- For production: Node.js 18+, Python 3.10+, Chrome or Edge, and ffmpeg. The scripts use `puppeteer-core` and `ffmpeg-static` from npm, and `edge-tts`, `numpy` and `scipy` from pip, all installed into your own project folder.
- For publishing: a browser-control tool connected to your own signed-in browser (for example Claude in Chrome). Without one, Claude prepares the files and metadata and you upload them yourself.

## What the bundled scripts do, and what data leaves your machine

| Script | Runs | Network |
|---|---|---|
| `tts_words.py`, `build_timeline.py` | Python, edge-tts, ffmpeg | **Sends narration text to Microsoft's Edge text-to-speech service** to get audio. Use an offline TTS if your script is confidential. |
| `render_page.mjs`, `html_shot.mjs` | A local headless Chrome/Edge that opens your local HTML files | None, unless your own page loads web fonts or libraries |
| `mix_voice_music.sh`, `under_10mb.sh` | Local ffmpeg | None |
| `x_weighted_length.py` | Local Python | None |
| `yt_studio_helpers.js` | Pasted by Claude into your open YouTube Studio tab, to fill the upload form | Only what YouTube Studio itself sends when you save |

- The skill has no server and no telemetry, and it collects no credentials. It never stores passwords, tokens or cookies.
- Publishing happens only in your own browser session, on YouTube, TikTok and X, and only after you approve each batch.
- The skill tells Claude to:
  - leave passwords, verification codes, CAPTCHAs, passkeys and 2FA to you;
  - label synthetic media honestly;
  - avoid spam, bulk engagement and duplicate uploads.

## Repository layout

```
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   lets Claude Code install the plugin straight from this repo
skills/explainer-video-channel/
  SKILL.md                    workflow, ground rules, tool list
  references/                 channel-setup, production, seo-metadata, publishing
  scripts/                    rendering, TTS, mixing, compression, X length, YouTube Studio helpers
  assets/                     scene-template.html, episode.example.json
```

## License

MIT. See `LICENSE`.
