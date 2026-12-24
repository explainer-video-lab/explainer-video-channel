# Publishing, scheduling and cross-posting

Everything here happens in the user's own signed-in browser, through a browser-control tool such as Claude in Chrome. Get a clear yes for the specific batch first, for example "Upload and schedule parts 1-5 on YouTube and TikTok at 21:30 on 23-27 Dec?". If no browser tool is available, hand the user the files and the publishing sheet instead.

## Contents
1. Before you start
2. YouTube Studio: upload and schedule
3. YouTube playlists and playlist covers
4. After a YouTube video goes public
5. TikTok Studio: upload and schedule
6. X: account, profile, threads
7. Verification and the publishing log
8. Troubleshooting

## 1. Before you start

- **Check for existing uploads.** Look at the content lists and drafts on each platform, so you do not upload duplicates. Do this when resuming after a break too.
- **Check the browser.** It must be signed in to the right channel or account. Built-in or sandboxed browsers are often not signed in to Google; use the user's own browser.
- **Check file sizes.** If the upload tool has a size cap (often 10 MB), use the `under_10mb.sh` copies, or ask the user to pick the file in the dialog. Never move files outside the project to work around limits.
- **Work one item at a time.** Upload one video, verify it, then move to the next. Batch actions only when each step is verified.

## 2. YouTube Studio: upload and schedule

Steps (studio.youtube.com, the UI language may vary):

1. Open `https://studio.youtube.com/channel/<id>/videos/upload?d=ud`, or use Create → Upload videos. Find the dialog's `input[type=file]` and send the file to it. Do not click the "Select files" button: it opens a native file picker the tool cannot see.
2. **Details step.** Paste `scripts/yt_studio_helpers.js` into the page (javascript tool), then:
   - `await __prep(title, description, "Tiếng Việt")`: fills title and description, sets "No, not made for kids", expands "Show more", sets the video language, and sets "Altered content: No". **Pass the language label exactly as the UI shows it.** Only use the "No" answers if they are true for this video.
   - Check the returned values. If the language came back unset, open "Show more" (`#toggle-button`) and call `__lang(label)` again.
   - Thumbnail: long videos only. Send the JPEG to the thumbnail file input. This needs a phone-verified channel.
   - Playlist: pick the series playlist in the dropdown.
3. Click Next until you reach Visibility. Video elements and checks can be skipped for Shorts; set end screens for long videos here or later.
4. **Visibility → Schedule.** Pick the date in the date picker, then set the time with `await __time("21:30")`. It types into the time input and returns the date and time text so you can check it. The time zone is the channel's default.
5. Click **Schedule**, dismiss any notice, and read the video link from the final dialog. If the link is not ready, find the video in Content → Shorts/Videos and copy its ID.
6. Zoom into the dialog or content row to confirm the date and time before moving on.

Notes:
- **Helpers lost on reload.** Store the helper source in `localStorage` (`localStorage.__h = src`) and re-run `eval(localStorage.__h)` after navigation, instead of pasting it every time.
- **Selectors change.** Studio's DOM changes over time. If a helper fails, fall back to clicking fields and typing, and fix the helper in the project's `tools/`.
- **Title length.** Studio refuses titles over 100 characters and descriptions containing `<` or `>`.

## 3. YouTube playlists and playlist covers

- **Create the playlist** when scheduling the first part: Content → Playlists → Create → New playlist.
  - Title: `Topic | Series`.
  - Description: what the series covers, and "Watch from Part 1".
  - Visibility: Public.
  - Default order: "Date published (oldest)".
  - Language.
  - Then "Add videos" and tick the parts in order.
- **Scheduled videos stay hidden.** Viewers do not see them in a playlist until each goes public, and a playlist whose videos are all scheduled shows a grey placeholder cover.
  - Fix: open `https://www.youtube.com/playlist?list=<id>`, click the pencil on the cover ("Edit thumbnail"), send a 1280×720 image to the dialog's file input, and click Done. Reload to confirm.
  - A custom cover stays until changed.
- **Record the playlist link** in the publishing log and in each video's description.

## 4. After a YouTube video goes public

These steps can only happen once the video is public. List them with dates in the publishing log, and do them when the user asks, or remind them:

- **Pinned comment:** post the question, then pin it from the comment's menu.
- **Shorts "Related video":** in Studio → edit the Short, link the long episode or the previous part. The field only accepts public videos.
- **End screen (long videos):** add it if it was not set during upload.
- **"Test & compare":** offer thumbnail tests once there are views.

## 5. TikTok Studio: upload and schedule

Steps (`https://www.tiktok.com/tiktokstudio/upload`):

1. **Upload.** Find the page's file input and send the file to it.
2. **Caption.**
   - Do not inject JavaScript into this editor; it corrupts the editor state.
   - Click into the description box, select all and delete the pre-filled file name, then type the caption.
   - Type each hashtag followed by a space so the suggestion list closes.
   - If typing goes nowhere (no focus), take a screenshot, click the box again, and retype.
3. **Settings.** Click "Show more" to reach the settings: who can watch (Everyone), comments, and the **AI-generated content** toggle. Turn on the AI label when the voice or visuals are synthetic.
4. **Schedule.**
   - Choose "Schedule". The date picker is a calendar; click the day.
   - The time picker is a scroll wheel: scrolling changes the value directly (about 3 rows per tick). Click the hour, then the minute, then click outside to close it.
   - Zoom in to confirm the date and time.
5. **Wait for the content check.** It can take several minutes after upload ("Content check lite").
   - If you click Schedule while the check is still running, a "Continue to post?" dialog appears whose only action is **Post now**. That publishes immediately. Click **Cancel**, wait for the check to finish, then schedule.
   - If the check shows "Something went wrong", click Retry. It usually finishes in seconds.
6. **Verify.** Click Schedule, then go to Posts and confirm the row shows the scheduled date and time and the right privacy. Several uploads can run in parallel tabs while you wait for slow checks.

Notes:
- **Pinned comments** can only be pinned in the phone app. Give the user the text.
- **Playlists** may be unavailable below a follower threshold (see channel-setup.md). If there is no create option on the web, say so instead of guessing.
- **Duplicates.** The post count on the Posts page jumps while uploads process. Count your series' captions in the page text to make sure nothing was posted twice.

## 6. X: account, profile, threads

**Account and profile.** See channel-setup.md: sign-up by the user, then rename the display name and handle, upload the avatar and header, write the bio and add a link.

- The sign-up flow also asks for a profile photo, a passkey, notifications and interests. Upload the photo. Skip the passkey (it is the user's security choice; remind them). Continue past the notifications screen without granting the browser permission. Skip interests.

**Posting a series as a thread:**
1. Check each post's weighted length with `scripts/x_weighted_length.py`.
2. Go to `https://x.com/compose/post`, type Part 1's text, send the video to the composer's file input, wait until the preview shows, then click Post.
3. Find Part 1's status ID (profile → the post's link). Open `https://x.com/<handle>/status/<id>`, type Part 2's text in the reply box, attach Part 2's video, and click Reply.
4. Open Part 2's page and reply with Part 3, and so on. Each part replies to the previous part, which makes a clean thread.
5. Verify on Part 1's page that all parts appear in order with video. The profile's "Replies" tab can lag behind for a minute.

Notes:
- **New-account notice.** After the first posts, X may show "Unlock more on X" (graduated access). Dismiss it with "Got it", and tell the user that reach and search visibility start low for new accounts.
- **Scheduling.** If the user wants scheduled posts, check whether the composer offers a schedule option on their account; do not assume it.
- **Engagement.** Do not follow, like or reply in bulk to build reach. It looks like spam and risks the account.

## 7. Verification and the publishing log

After each platform batch, confirm in the platform's own list: one row per part, the right date and time, the right privacy and labels. Then update the publishing log in `publish.md`:

```
## Status (updated <date>)
| Part | YouTube | TikTok | X |
|---|---|---|---|
| 1 | 23/12 21:30 scheduled, https://youtube.com/shorts/<id> | 23/12 21:30 scheduled | posted 24/12, https://x.com/<handle>/status/<id> |
Playlist: https://www.youtube.com/playlist?list=<id> (custom cover uploaded)
Pending after publish: pinned comments (YT after public, TikTok in app), Related video links.
```

Report to the user:
- what was scheduled or posted, where, and when;
- what still needs them (app-only actions, security settings, listening to audio);
- what you could not verify.

## 8. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| File upload refused as too large | The tool's size cap. Make an `under_10mb.sh` copy, or ask the user to pick the file in the dialog. |
| YouTube language shows "Select" after `__prep` | The "Show more" panel collapsed. Click `#toggle-button`, run `__lang(label)`, and return to Visibility; the schedule is kept. |
| YouTube share dialog shows no link | It was not ready yet. Copy the ID from Content → Shorts/Videos. |
| TikTok typing lands nowhere or selects the page | The editor lost focus. Click the description box, press ctrl+a then Delete, and type again. |
| TikTok shows only "Post now" | The content check has not finished. Cancel and wait (see section 5). |
| X reply not visible on the profile right away | The profile lags. Check the parent post's page instead before retrying, to avoid a double post. |
| Account handle contains personal info | Auto-generated at sign-up. Change it in settings right away (with the user's OK). |
