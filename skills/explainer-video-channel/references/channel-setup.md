# Channel setup, branding and accounts

## Contents
1. Concept and series structure
2. Publishing slots
3. Visual identity and channel art
4. Creating and configuring accounts
5. Optional: an avatar host
6. Platform feature thresholds to check

## 1. Concept and series structure

A channel that grows usually has a clear promise and a few recognizable formats, not one-off uploads. Help the user define:

- **Promise:** a one-line answer to "what do I get here?" (for example, "the universe explained with 3D simulations, in Vietnamese").
- **Series lines.** Each line has a name, a format, a length and a tone. One project ran three:
  - "History of Earth": 16:9 episodes of about 2-5 minutes, with documentary narration.
  - "What if…": 16:9 episodes of about 5 minutes, with an avatar host.
  - A mystery line: 9:16 Shorts in 5-part series, with no host, an eerie voice and creepy music.
- **Naming pattern:** use it everywhere so the series reads as one, for example `Hook | Series name Ep N` on YouTube, `Part N/5` in captions, and a playlist named `Topic | Series`.
- **Each short is complete on its own.** Every Short carries its whole idea. Use a series to split a big topic into self-contained parts. Do not cut "teaser" clips that only say "watch the full video". Shorts can still point to a long episode through YouTube's Related-video link (see publishing.md).

## 2. Publishing slots

- Choose fixed local peak times and give each series line its own slot, so the lines never compete with each other. For example: 19:00 on Tuesdays for long episodes, 19:30 daily for Shorts, and 21:30 daily for the mystery series.
  - Early-to-late evening is the usual peak for consumer audiences.
  - A late slot suits darker or mystery tones.
- Keep slots at least about 2 hours apart.
- Use the user's time zone. Write the zone in the publishing log (for example GMT+7).
- If there is analytics data, check "When your viewers are on YouTube" in YouTube Studio → Analytics → Audience, and adjust after a few weeks.

## 3. Visual identity and channel art

Make the art as HTML, then screenshot it with `scripts/html_shot.mjs <file.html> <out.png> <w> <h>`. Text stays sharp, sizes are exact, and the same fonts and colors carry over to thumbnails and captions.

| Asset | Size | Notes |
|---|---|---|
| YouTube profile picture | 800×800 | Shown as a circle; keep it simple, readable at 48 px |
| YouTube banner | 2560×1440 | Only the center 1546×423 is safe on all devices |
| YouTube thumbnail | 1280×720 | Under 2 MB, 3-6 big words, high contrast, consistent template |
| YouTube playlist cover | 1280×720 | Custom covers are uploaded on the youtube.com playlist page |
| X avatar | 400×400 | Shown as a circle |
| X header | 1500×500 | The avatar covers the bottom-left, and the edges may crop |
| TikTok avatar | 200×200 minimum | Shown as a circle |

Style tips that worked:

- Pick one display font and one UI font, for example a heavy serif for titles and a clean sans for labels. Make sure both have full glyph coverage for the language; Vietnamese diacritics break many fonts.
- Use one accent color per series (for example, purple glow for the mystery line). Dark backgrounds need a dark overlay behind the text.
- Reuse real frames from the videos as backgrounds. Blur them slightly (about 2 px) and darken them; upscaled JPEG frames otherwise show blocky artifacts.
- After rendering, look at the image yourself (open the PNG) and check that no text touches the edges.

## 4. Creating and configuring accounts

Account creation needs the user's explicit request. The user does every step that involves secrets.

**Sign-up:**
1. Open the platform's sign-up page in the user's signed-in browser.
2. Recommend "Continue with Google/Apple". The user picks the account and approves in the provider's window. No new password is needed, and Claude never sees one.
3. If the user prefers email or phone sign-up, they type the email or phone, birthday, password and verification code themselves.
4. CAPTCHAs, passkeys, 2FA and "allow notifications" browser prompts are the user's. Skip passkey screens with "Skip for now", note it, and remind the user at the end.

**Right after sign-up:**
- **Check the display name.** It is often the user's real name copied from Google. Change it to the channel or series name the user chose.
- **Check the handle.** Auto-generated handles can contain initials and a birth date (for example `@abc230985`). Offer to change it right away (X: Settings → Your account → Account information → Username). Try the clean name first; the field shows suggestions when it is taken.
- **Fill in the profile:** avatar, header, a bio that says what the account posts (and where the full videos are), and a link to the main channel or playlist.
- **Birth date visibility.** Some platforms show it in profile settings; tell the user where to check it.

**YouTube channel essentials (YouTube Studio):**
- Verify a phone number. This unlocks custom thumbnails, videos over 15 minutes, and the Shorts "Related video" link.
- Settings → Channel: country, keywords. Settings → Upload defaults: category, language, comment settings.
- Customization: profile picture, banner, a channel trailer once there is a good episode, and the channel description with the series schedule.

**TikTok:**
- A personal account needs about 1,000 followers before a bio link is available. Until then, name the main channel in the bio and in pinned comments.
- TikTok can turn some phrases in captions and comments into search links, and a channel name can link to someone else's account. Check a posted comment once to see how TikTok rendered it.

## 5. Optional: an avatar host

A recurring host helps retention on long episodes. The approach that worked: a 3D anime-style VRM avatar rendered in the same HTML pipeline (three.js plus `@pixiv/three-vrm`), with lip-sync driven by the TTS word timings, shown picture-in-picture over the scenes.

- **Check the model license.** Some official VRoid/pixiv sample models allow commercial use and modification without credit. Others do not. Record the license in the project.
- **Set a content ceiling with the user early, then keep it.** For a general or family audience, a stylized character with a young-looking face stays in fully appropriate, non-sexualized clothing: no cleavage, lingerie or swimwear looks, and no exaggerated proportions. If the user later asks for more, decline and explain this ceiling.
- **Keep the voice consistent.** Use one TTS voice with fixed rate and pitch for the host, and a different voice for faceless series.

## 6. Platform feature thresholds to check

These change often. Look them up or check in the UI before you promise them to the user.

- **YouTube Shorts length:** up to 3 minutes is allowed. Shorts over 1 minute with Content ID claims can be blocked, so use self-made or properly licensed music.
- **YouTube "Related video" on Shorts:** needs advanced features (phone verification), and the target video must be public.
- **TikTok playlists:** creating them needed about 10k followers in late 2026, and the web UI showed no create button below that. Check in the phone app (Profile → Posts tab).
- **TikTok scheduling:** available on the web in TikTok Studio, up to about 10 days ahead.
- **X:** free accounts get 280 weighted characters per post. New accounts get "graduated access": low reach and not in search at first.
