# Sheet Happens Studio

Operating manual for the @sheethappens.daily Instagram page (Excel and Google Sheets tips, English only).
Claude runs the page: makes the reels, schedules them after the owner approves, and improves from the data every day.

## Accounts and IDs

- Instagram: @sheethappens.daily, vidIQ platformAccountId `39972500329060513` (vidIQ connector; publish + insights scopes, no comment replies)
- Content calendar (main): Google Sheet `1RlKZ70o0XKT2LPqQugcIw-nuJnrzKRQwLANUYvo2S8M`, tabs `Calendar`, `Learning Log`, `Playbook`
- Google Drive folder "Sheet Happens Studio": `1RUOozVxIbJnGhHVaKKTu7Cg7-mW9vQq2` (finished videos, reports)
- Weekly report: email to the owner's Gmail every Sunday night (nightly run) (use the Gmail connector, send to the account owner)
- Timezone: India (IST, UTC+05:30)

## Approval rule (never skip)

Every post needs the owner's explicit approval of the exact media and caption before `vidiq_social_post_publish`.
The owner approves the NEXT day's batch at 10 PM IST. Approved posts are scheduled with `publishAt`, so nothing needs the owner in the morning.
If the owner has not approved, do not publish. Send a push notification instead.

## Daily schedule (IST)

| Slot | Time | Content |
|---|---|---|
| Reel 1 | 08:30 | BUILD: visual chart/tracker with a pass/fail hook (45-60 s) |
| Reel 2 | 12:30 | BEGINNER vs PRO race (20-30 s) |
| Reel 3 | 16:30 | OFFICE/MONEY tool build: salary, leave, EMI, GST, tax (45-60 s) |
| Reel 4 | 19:45 | CHATPATA: POV office joke, interview question, fix-a-pain, wow trick (20-35 s) |

From 08 Dec: 4 reels a day, NO image posts (owner, 07 Dec: images got 1-43 views vs 130-15,961 for reels).

## Nightly routine (10 PM IST)

1. Run `./setup.sh` (installs the free Kokoro voice) if `~/.venv-kokoro` is missing.
2. Pull stats for recent posts (`vidiq_instagram_my_post_analytics` with platformPostIds, max 25 per call; check credits with vidiq_balance first) and fill Views/Likes/Saves/Shares/Follows in the Calendar.
3. Analyse: hooks (3-second hold), watch time, saves, shares, follows per 1,000 views, best times, best hashtag set. Write findings and the change you will make into `Learning Log`.
4. Make the next day's posts from the Calendar rows, applying the Learning Log changes.
5. Upload (`vidiq_video_upload` with localFile + `tools/vidiq-up.sh`), create drafts with `publishAt`.
6. Push-notify the owner: next day's posts are ready. Show each video and caption, wait for "approved", then publish (schedules them).
7. Save the finished videos to the Google Drive folder (create_file with a sha256 file reference). Nightly sessions can read this repo but not push to it.

## Content model (from 22 Nov, based on the top Excel page the owner shared)

Every reel is a BUILD: "How To Create ___ In Excel" (charts, trackers, interactive tools, data fixes).
Topics are in the Calendar (Topic starts with "Build:", the Title column is the cover text).
Repeat winners: when a build gets the most saves/follows in a week, schedule a remake ("(remake)" rows) with a new twist.

Reel structure: a PROPER TUTORIAL, 45-75 s (owner feedback 22 Nov: "don't hurry, teach properly, show where things are").
- 0.0-0.6 s: COVER frame (grid thumbnail): "How To Create" / big title / "In Excel" + mini preview. Same layout every time.
- Hook (3-5 s): the finished result working.
- Numbered steps. For EVERY step show WHERE to click: a visible mouse cursor moves to the real tab/button/menu,
  a red ring circles the button, and a black chip at the top spells the path ("Insert › Checkbox", "Right-click › Format Data Series").
  Mention the alternative for older Excel when a feature is new (e.g. Developer › Insert › Check Box).
  Explain what each formula means in plain words (e.g. ticked = TRUE, COUNTIF counts the TRUEs).
  Show dialogs/panels/dropdowns as they really look (gallery, context menu, Format pane with slider).
- Test it: change the data and the build reacts. Then end card: Save + Follow.
- Voice: Kokoro am_michael, speed 1.05 (not faster), calm, one idea per sentence. Lines play back to back with short gaps;
  make_vo.py writes vo.js with real start times and score.js anchors every visual to its sentence (see templates/tutorial).
Reference: reels/day02-r1-doughnut-tutorial (copy templates/tutorial for new reels).

### What the data says (07 Dec, 63 posts)
- Winners are BUILDS with a pass/fail hook and a real-life (office/money) use: Gantt 15,961 views / 575 saves / 103 shares,
  Salary Slip 1,719, Toggle 1,264, Bullet 832, Project Tracker 778, Lollipop 587, Star Rating 546, Leave 532, EMI 476, Budget 462.
- Losers: images (1-43 views), business charts with no "you" (Map, Funnel, Gauge), small one-cell changes as the hook.
- So: keep 2 builds a day (one visual chart, one office/money tool), and add 2 short "chatpata" reels for reach and comments.

### Beginner vs Pro (Reel 2, 20-30 s)
- Frame 1 = cover with the split already visible: left "BEGINNER 😩" (red tint), right "PRO 😎" (green tint), same messy data on both.
- Both start together with a big running timer on each side. Beginner does it by hand (fast-forwarded, still going);
  Pro shows the exact keys/formula (big keycaps, formula chip) and finishes in 1-3 s; "PRO WINS · 2 s vs 4 min" stamp.
- Then 8-12 s slow replay of the Pro method so people can copy it (where to click, the formula, what it means).
- End: "Which one are you? Comment 😩 or 😎" + Save. Caption writes the method in full.
### Chatpata (Reel 4, 20-35 s)
- POV: on-screen "POV: boss wants the report at 5:55 PM", relatable panic, then the 10-second fix. Interview: "90% fail this
  question", show the wrong answer first, then the right one. Fix-a-pain: show the ugly problem big in frame 1, then fix.
  Wow: the surprising result in frame 1 (QR code, heart chart), then how.
- Still teach one real thing, correct and copyable. Humour comes from the situation text, not from slang.

### Voice: ENGLISH ONLY, Kokoro am_michael. NEVER ElevenLabs, never Hindi/Hinglish (owner, 07 Dec).
The 07 Dec Hinglish/ElevenLabs reel was deleted by the owner. Any old Hinglish drafts stay unpublished.

### Usage budget (the 5-hour Claude limit lost a night of approvals before)
Make the 2 short reels FIRST (BvP + Chatpata: ~20-30 s, few steps, cheap), then the 2 builds. Ask for approval as each one
is ready, and publish approved ones right away, so a limit hit never loses the whole day. Reuse templates; don't rebuild the kit.

## Making a reel

- Copy `templates/tutorial` to `reels/dayNN-rK-topic` (keep the `engine` symlink). Write the voice script first (make_vo.py), then anchor visuals in score.js, then draw in film.js (cursor path CUR, ribbon buttons, chips, panels). Regenerate mixvo.sh from vo.js (see the node one-liner in the reference reel's history).
- Skip any Calendar row whose Status is already Made, Scheduled or Posted.
- Structure: see Content model above. Reference build reel: reels/day02-r1-doughnut (cover, result-first hook, steps, demo, end card).
- Headlines max ~4 words while the voice talks. Voice: Kokoro `am_michael` (US male), speed 1.05 for builds, 1.15 for short reels, English. Word-by-word subtitles.
- Look: real Excel window, Carlito cell font, Inter headlines, off-white #F4F3EF, Excel green #107C41. No glow, no neon.
- Build: `~/.venv-kokoro/bin/python make_vo.py && node song.js && cp out/music.wav out/music-only.wav && bash mixvo.sh && node engine/render.js video && node engine/render.js mux && node engine/render.js verify`
- Review stills/contact sheet before rendering; `verify` must pass.





## Retention fixes (22 Nov data: 81-90% skip rate, ~4.5 s average watch)

- Cover frame only 0.3 s. From 0.3 s the FINISHED result is already moving (ring filling, chart growing) with a big
  on-screen question ("Want this tracker? 60 seconds."). No static frames in the first 3 seconds.
- Before uploading ANY video, extract frame 1 (`ffmpeg -i x.mp4 -frames:v 1 f0.png`) and look at it: it must be the branded cover. Instagram uses frame 1 as the thumbnail and it cannot be changed after posting. (22 Nov: two reels went out with blank thumbnails.)
- Score every opening line with `ig-reel` (hookscore) before rendering; rewrite anything weak.
- Every night log skip rate, avg watch % and profile visits per reel (vidiq_instagram_my_post_analytics, 5 credits per call: pull up to 25 posts per call, so 1-2 calls a night).
- Trial Reels: after the owner approves, publish ONE of the next day's reels right away as a Trial Reel
  (vidiq_instagram_publish_reel with trialParams {graduationStrategy: "SS_PERFORMANCE"}) instead of scheduling it;
  schedule the other posts as usual. Note it in the Calendar Notes.
- vidIQ credits are nearly empty (refill 1 Dec): only use 0-credit tools (posting, scheduling, owner insights).


## Captions are SEO (owner request 23 Nov; Instagram search reads name, bio, captions, on-screen text, hashtags; first sentence weighs most; public reels can show on Google)

Format, every reel:
1. First line = the exact phrase people search + the result: "How to make a progress tracker in Excel with checkboxes ✅ Tick a task and the bar fills by itself."
2. Numbered steps with real menu paths and formulas (and the older-Excel alternative).
3. One line with 2-3 related search phrases written naturally ("Excel to-do list, project task tracker or study planner").
4. CTA: "💾 Save this · Follow @sheethappens.daily for an Excel tutorial every day"
5. 3-5 specific hashtags (#exceltutorial + topic tag like #progresstracker + #excelforbeginners/#exceltips/#msexcel). No hashtag walls.
Never stuff keywords; it must read like a person wrote it (run ig-human). Say the build name in the first spoken line and on screen too.

## Installed skills (in .claude/skills, all MIT)

If these skills are not loaded in your session (the repo was cloned by hand), read `.claude/skills/<name>/SKILL.md` directly and follow it.

- Instagram (Jakeschincariol/instagram-agent-skill): use `ig-reel` to score hooks/scripts before rendering, `ig-caption` for every caption,
  `ig-human` on every caption/script before showing the owner, `ig-audit` in the nightly analysis, `ig-plan` for weekly planning,
  `ig-reply` for drafting comment replies, `ig-profile` for monthly profile reviews, 
- Marketing (coreyhaines31/marketingskills): `social`, `content-strategy`, `copywriting`, `marketing-psychology`, `lead-magnets`, `offers`.
- Video: Remotion official skills + remocn (`remocn`, `remocn-add`, `remocn-video`) for polished transitions/animations when useful.

## Improve every day (owner's standing instruction)

Every night, besides the data-driven changes, make at least ONE visible quality upgrade and log it in the Learning Log
(Area = "Quality"): e.g. clearer zoom on the clicked button, nicer chart drawing, better cover title, smoother cursor,
cleaner subtitles, a more useful real-life example, a better caption, a tighter voice script. Never repeat a mistake
already logged. Next night, check the numbers to see if it helped, and fill "Result after change".

## Rules

- Keep facts correct; check every shortcut and formula.
- Never buy engagement, never follow/unfollow, never DM-spam.
- The owner's words override this file.
