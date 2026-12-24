# Metadata and SEO per platform

Write everything into one publishing sheet (`publish.md`) per video or series, show it to the user, then publish. Check limits with code: for X, run `python scripts/x_weighted_length.py posts.txt`; for the others, use `len()`.

## Contents
1. Keyword research (fast)
2. YouTube long videos
3. YouTube Shorts
4. TikTok
5. X (Twitter)
6. Pinned comments
7. Series consistency checklist

## 1. Keyword research (fast)

- **Collect phrasings.** Type the topic into YouTube search and note the autocomplete phrasings in the user's language, for example "trái đất hình thành như thế nào" (how was the Earth formed). These are real search queries.
- **Write the main keyword phrase as a question** ("How did Earth form?", "What if Earth stopped spinning?"). Question titles match how people search and leave a curiosity gap.
- **Add the English equivalent** to tags and the description. Many viewers search in English even in other markets.
- **Do not stuff keywords** or add unrelated trending terms. YouTube treats misleading metadata as spam.

## 2. YouTube long videos

**Title** (100 characters max; about the first 60 show in search)
- Pattern: `Main question or hook, with a promise | Series Ep N`.
- Example: `What If Earth Stopped Spinning? | What If… Ep 1`
- Write 2-3 alternatives in the sheet so the user can A/B test them later with YouTube's "Test & compare".

**Description** (5,000 characters max; the first ~150 show above the fold)
1. Two hook lines that contain the main keyword phrase naturally.
2. "In this video:" followed by 5-8 bullets of what the viewer will see.
3. **Chapters:** the first must be `00:00`, with at least 3 chapters, each at least 10 seconds long. Take them from the beat start times. Chapters show in search and help retention.
4. "Numbers to remember": 4-6 key figures. These are good for search and are the facts you already checked.
5. A disclaimer for simulations or speculation ("illustrative simulation based on current science; sizes and distances exaggerated").
6. Sources (short citations).
7. Links: the previous episode, the series playlist, and the channel with a subscribe prompt.
8. Disclosure: "Visuals and music made for this channel. Narration is text-to-speech."
9. 3-5 hashtags on the last line. The first three appear above the title, so put the most important first.

**Tags** (500 characters total)
- 15-25 tags: the main phrase, variants, sub-topics, the series name, the channel name, and English equivalents.
- Tags matter little for ranking, but help with misspellings.

**Settings** (set them in the upload dialog and record them in the sheet)
- **Audience:** not made for kids, unless it really is. The made-for-kids setting turns off comments and personalized ads.
- **Altered or synthetic content:** answer truthfully. Animated simulations and stylized avatars are usually "No". Realistic synthetic people, places or events are "Yes".
- **Category:** Science & Technology or Education. **Language:** the narration language.
- **Playlist:** the series playlist. **End screen:** the last 5-20 seconds, with "Best for viewer" plus Subscribe, placed so it covers no text.
- **Visibility:** schedule at the series slot.

## 3. YouTube Shorts

- **Title:** 40-70 characters. Lead with the hook, then the series and part, then `#shorts`, for example `85% of the Universe Is Hiding | Dark Matter P1 #shorts`.
- **Description:** 2-4 sentences that tell the story in brief, with "Series X has N parts, new part daily at HH:MM", previous and next part names, and 3-5 hashtags.
  - Links in Shorts descriptions are not clickable in the Shorts player. Use the **Related video** field (edit the Short in Studio) to point to the long episode or the next part. It only accepts videos that are already public, so set it after the target goes live.
- **First frame:** in Shorts, the hook title on screen does the job of the title.

## 4. TikTok

- **Caption:** 1-2 short sentences. The first line is the hook. Add "Part N/5 of the [series] series" and, for series, "Part N+1 tomorrow at HH:MM".
- **Hashtags:** 3-5, mixing niche (#darkmatter) and broad (#science, #space). Skip filler tags. Type each hashtag followed by a space, so the suggestion popup closes on the right tag.
- **No links:** captions have no clickable links. Use the bio link once the account qualifies.
- **AI-generated content label:** turn it on when the voice or visuals are synthetic.
- **Before posting a comment,** check how TikTok renders it. Some names and phrases become search links, possibly to other people's accounts. Avoid "@" in comments unless you mean to tag someone.
- **Emoji:** optional. Keep them out of captions if the series has a serious or eerie tone.

## 5. X (Twitter)

- **Length:** free accounts get 280 *weighted* characters.
  - Weight 1: code points up to U+10FF (Latin, Latin-1, Latin Extended-A/B, Greek, Cyrillic, and so on).
  - Weight 2: everything else, including CJK and Vietnamese letters with stacked diacritics in U+1EA0-U+1EF9 ("ậ, ế, ộ, ừ…").
  - Every URL counts as 23. Emoji count 2.
  - Vietnamese posts hit the limit at about 230-250 visible characters. Use `scripts/x_weighted_length.py` and keep 5-10 characters of margin.
- **Series as a thread:** post Part 1 as the main post (hook line + 1-2 sentences + "Thread below" + 1-2 hashtags). Then reply to it with Part 2, reply to Part 2 with Part 3, and so on. Attach each part's video to its own post.
- **Links:** they reduce reach. Put the playlist or channel link only in the last post of the thread.
- **Profile:** a bio that states what the account posts and where the full videos are, and a website set to the playlist or channel.

## 6. Pinned comments

Write one question per video that invites a short opinion ("Which candidate would you bet on: WIMPs, axions or primordial black holes?").

- On YouTube, pin the comment after the video is public.
- On TikTok, pinning works only in the mobile app; give the user the text.
- If the user wants this automated at publish time, ask before setting up any recurring task.

## 7. Series consistency checklist

- [ ] The same series name and part numbering on every platform.
- [ ] The publishing times in the sheet match the series slot, with the time zone written.
- [ ] Every number in titles and descriptions appears in the fact table.
- [ ] Each part links to the previous and next part where the platform allows.
- [ ] A playlist on YouTube, created when the first part is scheduled.
- [ ] Length limits checked with code (YouTube title ≤100, X ≤280 weighted).
