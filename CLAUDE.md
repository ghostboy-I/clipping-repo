# Clipping: project rules for Claude

Semi-automated clipping for [Content Rewards](https://contentrewards.com) campaigns, posted to YouTube Shorts, Instagram Reels and TikTok. The owner runs everything on their own Asahi (aarch64 Linux) Mac. Cloud sessions can't reach YouTube, so in a cloud session write and fix code here, but don't try to download or render real campaign videos.

## Non-negotiable rules

These come from the Content Rewards creator terms, the FTC and the platforms' originality policies. Push back if a request breaks one.

1. **Only clip footage a campaign provides or explicitly allows.** The creator terms make the clipper indemnify Content Rewards for claims over their clips, so copyright risk on unauthorized clips is the owner's. Never suggest "viral" videos to clip.
2. **Every clip carries a paid-content disclosure.** The creator is solely responsible for FTC disclosure, shown at the start of the video. `clip.py` burns in `disclosure` from `clip.config.json` ("Ad" by default). Never set it to "" for campaign clips. Also turn on each platform's own label when posting: YouTube "includes paid promotion", TikTok "content disclosure", Instagram "paid partnership".
3. **A human approves every clip.** Claude suggests; the owner sets `"approved": true`. No fully automated posting: YouTube demonetizes mass-produced content and Instagram cuts the reach of repost accounts.
4. **No bought views, bots or engagement groups.** Content Rewards scores every submission for bots. Upheld fraud reverses unsettled payouts, and a failed appeal is final.
5. **Post by hand** until earnings justify the platforms' API audits or a paid scheduler.

## Money facts (from the creator terms; check the live terms before relying on them)

- Payouts: views ÷ 1,000 × campaign rate, up to the campaign's per-clip maximum. Typical rates are $1–$3 per 1,000 views.
- Fee: 10% on CPM and pool campaigns; 0% on per-post and retainer campaigns with a budget of $5,000 or more.
- Settlement: a 7-day earning period plus a 3-day hold. Unsettled payouts can be reversed, so withdraw once a round settles.
- License: an approved clip gives the brand a perpetual, sublicensable, royalty-free license, including for paid ads, with no extra pay. Matters if the owner ever appears in a clip.
- Not yet verified: arbitration and class-action waiver (creator terms sections 18 and 33, including any opt-out window), and any rules on AI-edited clips. Read them before scaling up.

## Workflow

```bash
yt-dlp -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "src/%(id)s.%(ext)s" "<campaign video URL>"
```
```bash
uv run python clip.py transcribe src/VIDEO_ID.mp4
```
```bash
uv run python clip.py suggest src/VIDEO_ID.mp4
```
Approve clips in `src/VIDEO_ID.clips.json`, then render:
```bash
uv run python clip.py render src/VIDEO_ID.mp4
```

Log every post (one row per platform) in the [Clip Tracker](https://docs.google.com/spreadsheets/d/1r7F1tbJgIajOkpUsKpJejZkv80YfgEQiiVReSgHQcts/edit) Google Sheet. Est. payout there is a formula using the fee on its Summary tab. Claude can read it through the Google Drive connector; editing it needs the Google Sheets connector turned on.

## Claude setup for this repo

- `.claude/settings.json` makes sessions here default to Sonnet; switch with `/model` for hard problems.
- `.claude/skills/` holds the clipping skills, which load only in this repo: `social` (hooks, captions, formats per platform), `video`, `analytics` (the tracking sheet) and `ab-testing` (testing hooks). `ponytail` and `graphify` load everywhere.
- `.claude/agents/` holds two sub-agents: `clip-picker` (suggests clips into `clips.json`, never approves) and `compliance-checker` (read-only check of approved clips against the rules above; run it before `render`).
- To save usage: one task per session, name the file you mean, and use `graphify update .` (free) rather than `/graphify` on docs.

## Code

- `clip.py` is the whole pipeline; `clip.config.json` holds its settings; `suggest_prompt.md` is what Claude is told when picking moments.
- Run `python test_clip.py` after any change to `clip.py`; add a check for new logic.
- Keep it small: no new dependencies or abstractions for a few lines. Media (`src/`, `clips/`) stays out of git.
- When the repo has a few dozen files, build a graph with `/graphify .` and commit `graphify-out/`.

## Roadmap

1. By hand: 10 clips in CapCut across 2–3 campaigns, to learn what gets views.
2. This script for editing, posting by hand, logged in the sheet. **(current)**
3. Track real earnings per clip; drop campaigns that pay less than your time.
4. Only if it pays: more campaigns, a scheduler or the official posting APIs after their audits.
