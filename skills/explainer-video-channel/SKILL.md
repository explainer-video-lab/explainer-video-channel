---
name: explainer-video-channel
description: End-to-end workflow for running a faceless (or avatar-hosted) educational video channel with Claude - planning a channel and series, writing fact-checked scripts, producing narrated videos from code (HTML/three.js scenes rendered frame by frame, text-to-speech, synthesized music, burned-in captions), writing SEO titles/descriptions/tags/hashtags, and uploading, scheduling and cross-posting to YouTube (long videos and Shorts), TikTok and X through the user's own signed-in browser. Use this skill whenever the user wants to start or grow a YouTube/TikTok/X channel, make explainer or science/history/"what if" videos or Shorts series, write video metadata for SEO, schedule or publish videos, set up playlists, thumbnails, channel art or social accounts for a channel, even if they only mention one piece of it (e.g. "make a Short about black holes", "write a YouTube description", "schedule these clips on TikTok").
---

# Explainer video channel

This skill captures a workflow that took a solo creator from an empty channel to long episodes, several Shorts series and cross-posting on three platforms, with Claude doing the scripting, production, metadata and browser work. Use the parts the user needs; most requests touch only one or two phases.

The reference files hold the detail. Read the one for the phase you are in:

| Phase | Read |
|---|---|
| Channel concept, branding, creating accounts, handles, avatar hosts | `references/channel-setup.md` |
| Scripts, fact tables, scene pages, voice, music, captions, rendering, thumbnails | `references/production.md` |
| Titles, descriptions, chapters, tags, hashtags, captions per platform | `references/seo-metadata.md` |
| Uploading, scheduling, playlists, cross-posting, verification | `references/publishing.md` |

Bundled scripts are in `scripts/` (see "Tools" below). A starter scene page and episode plan are in `assets/`.

## Ground rules

These exist because the work touches the user's public identity and accounts. Breaking them is costly and hard to undo, so explain them to the user once, early.

1. **The user approves every public action.** Uploading, scheduling, publishing, posting, commenting, creating playlists or accounts, and changing account settings each need a clear yes for that specific batch ("schedule parts 1-5 on YouTube and TikTok at 21:30" covers exactly that). An approval for YouTube is not an approval for X. If the user said "post everything now" but the plan had a schedule, confirm which one they mean.
2. **The user handles secrets and human checks.** Never type passwords, verification codes, 2FA codes, or payment details, and never solve CAPTCHAs. Prefer "Continue with Google"-style sign-up, where the user approves in the provider's own window. Leave passkeys, 2FA, birthday visibility and other security settings to the user, and remind them to do these.
3. **Facts must hold up.** Every number in a script goes in a fact table with a source. Use current scientific values, and hedge disputed or estimated ones ("about", "an estimated", "may"). Simulations and "what if" scenarios carry a short disclaimer in the description.
4. **Disclose synthetic media honestly.** Turn on the platform's AI-generated label where voices or visuals are synthetic (TikTok asks for this). Answer YouTube's "altered or synthetic content" question truthfully: stylized animation is usually "No", and realistic synthetic people or events are "Yes". Say in the description that the voice is text-to-speech.
5. **No spam or fake engagement.** Do not mass-produce near-identical clips, delete and re-upload the same video, follow or like in bulk, or buy or automate engagement. Platforms demonetize or restrict this, and it is against their rules.
6. **Say what you could not check.** Claude cannot listen to audio. Say so after every render, and ask the user to listen for pronunciation and the music/voice balance. You can still measure loudness and duration numerically.
7. **Keep work out of temporary folders.** Scripts, plans and renders belong in the user's project folder. A session scratchpad can be wiped, and that has lost a whole pipeline before.

## Phase 0: intake (do this first, briefly)

Ask only what you cannot infer. Use one round of questions with sensible defaults:

- Niche and language, target audience, and the tone the user wants (calm documentary, eerie mystery, playful).
- Formats: long episodes (16:9, 3-10 min), Shorts/TikTok (9:16, 30-90 s), or both. Also ask whether there is an on-screen host (an avatar) or a faceless, visuals-led channel with narration.
- Platforms and accounts: which exist already, which browser is signed in, and whether a browser-control tool is available (Claude in Chrome or similar). If none is, prepare files and metadata for the user to upload by hand.
- Machine: check for Node 18+, Python 3.10+, ffmpeg and Chrome/Edge (`node -v`, `python --version`, `ffmpeg -version`). Install the npm/pip packages listed in `references/production.md` into a `tools/` folder inside the project.

## Phase 1: channel and accounts

Read `references/channel-setup.md`. In short:

- Pick a channel name, a series structure (each series has a name, a format and its own time slot), and a visual identity.
- Make channel art from HTML with `scripts/html_shot.mjs`. This gives exact sizes and a consistent style, and text stays crisp.
- For a new account: the user signs up, then Claude fills in the profile. After sign-up, check the auto-filled display name and handle. Google sign-ups copy the real name, and auto-generated handles can contain initials and a birth date. Offer to change both.

## Phase 2: plan the series and write scripts

Read the scripting part of `references/production.md`.

- A series is 3-8 parts. Every part is complete on its own, with a hook, a body and a payoff, and it also points to the next part. Do not make "bait" clips that only tease a long video: viewers and the user both dislike them, and they retain poorly.
- Write `script.md` as a table of parts, then add a **fact table** (claim → value used → source).
- Turn each part into an `episode.json` plan: beats with narration text, caption hints, highlighted words, and visual events anchored to spoken words. See `assets/episode.example.json`.
- Show the user the script and fact table before producing anything long. Rewrites are cheap at this stage and expensive after rendering.

## Phase 3: produce

Read `references/production.md`. The pipeline:

1. **Voice and timeline:** run `scripts/build_timeline.py <episode folder>`. It calls `tts_words.py` once per beat, caching each beat so a rewrite only redoes changed beats. Each beat's length is its voice duration plus lead and tail padding, and word timings place the captions and visual events. Output: `run.json` for the scene page and `voice/voice.wav` for the mix.
2. **Check the timeline:** read the captions and event times in `run.json`. Missing anchors fail loudly. Fix respellings with `subs`.
3. **Music:** synthesize it with numpy (no licensing risk) or use a track the user has rights to. Shape it to the beats: mood per beat, hits on events.
4. **Scene page:** one HTML page per series (canvas/three.js). It must render deterministically from a time value; see `assets/scene-template.html` for the contract.
5. **Stills first:** render 6-10 stills across the timeline, check them as a contact sheet, and fix layout before the full render.
6. **Render:** run `scripts/render_page.mjs`, which steps the page frame by frame and pipes the frames to ffmpeg.
7. **Mix:** run `scripts/mix_voice_music.sh`, which ducks the music under the voice and normalizes to -14 LUFS.
8. **Thumbnail:** make it from HTML (1280×720, three to six big words).
9. **Upload copies:** if the browser upload tool has a size limit (often 10 MB), run `scripts/under_10mb.sh`. Otherwise the user picks the full-size file in the upload dialog.

Report the duration, resolution, file size and loudness, and remind the user that you have not listened to the audio.

## Phase 4: metadata

Read `references/seo-metadata.md`. Write one publishing sheet per video or series (`publish.md`) with all of the following, then show it to the user:

- the YouTube title, description, tags and settings;
- the Shorts title;
- the TikTok caption;
- the X post or thread text;
- a pinned-comment question.

Check the length limits with code, not by eye: run `scripts/x_weighted_length.py` for X, because letters such as Vietnamese "ậ" count double there.

## Phase 5: publish and schedule

Read `references/publishing.md`. Before you start, confirm the batch, the platforms and the times. Then:

- **YouTube Studio:** upload, fill in the details, and schedule. You can inject `scripts/yt_studio_helpers.js` to fill the fields reliably. Add each video to the series playlist. A playlist whose videos are all still scheduled shows a blank cover, so upload a custom playlist thumbnail.
- **TikTok Studio:** upload, type the caption, schedule and turn on the AI label. Wait for the content check to finish before clicking Schedule. If you click early, a "Continue to post?" dialog offers only "Post now"; cancel it.
- **X:** post a series as a thread of self-replies, one video per post, with the link only in the last post. New accounts reach few people at first.
- **After each item:** confirm it in the platform's content list (date, time, no duplicates) and record its link or ID in the publishing log.

## Phase 6: follow-ups

- Some steps can only happen after a video is public. List them in the publishing log with dates, and remind the user:
  - pinned comments;
  - YouTube Shorts "Related video" links;
  - end screens.
- Only set up recurring automation (scheduled reminders or tasks) if the user asks for it. Remind them to remove it when the series ends.
- If the user keeps memory notes, record decisions: time slots, voice settings, platform gotchas found, and limits the user set (for example, how a host character may look).

## Tools

All scripts print usage when run without arguments. They need `npm i puppeteer-core ffmpeg-static` and `pip install edge-tts`, or a system ffmpeg. Copy them into the project's `tools/` folder before use.

| Script | What it does |
|---|---|
| `scripts/build_timeline.py` | `episode.json` → narration per beat (cached), caption chunks, word-anchored events, `run.json`, `voice/voice.wav` |
| `scripts/tts_words.py` | edge-tts narration with word timings (`.words.json`), retries, rate and pitch |
| `scripts/render_page.mjs` | Renders a deterministic HTML scene page to MP4 frame by frame, with optional audio mux and time ranges; `--stills` for preview frames |
| `scripts/html_shot.mjs` | Screenshots an HTML file at an exact size (thumbnails, avatars, banners, playlist covers) |
| `scripts/mix_voice_music.sh` | Voice and music mix with sidechain ducking, optional voice effects, -14 LUFS output |
| `scripts/under_10mb.sh` | Two-pass H.264 copy under a size target, keeping the resolution |
| `scripts/x_weighted_length.py` | X/Twitter weighted character count (URLs count 23, many non-Latin letters count 2) |
| `scripts/yt_studio_helpers.js` | Paste into the YouTube Studio upload dialog: fill title/description, language, schedule time |

## Keeping state across sessions

Long projects outlive one conversation. Keep these files in the project:

- `script.md`: script and fact table.
- `episode.json`: one per part.
- `publish.md`: metadata and the publishing log, with a status table of platform, link and time per part.
- `tools/`: scripts and environments.

When a session resumes, read `publish.md` first, to see what is already live and avoid duplicate uploads.
