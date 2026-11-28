# Clipping

Phase 1 of a semi-automated clipping workflow for [Content Rewards](https://contentrewards.com) campaigns: Whisper transcribes, Claude suggests moments, **you approve every clip**, ffmpeg renders 9:16 clips with burned-in captions. Posting stays manual until this earns.

Run it on your own machine, not in a cloud session: cloud sessions can't download from YouTube and lose files when they end.

## Setup (once)

1. **ffmpeg** with libx264 and libass. On Fedora Asahi Remix, `ffmpeg-free` lacks libx264; enable RPM Fusion, then run:
   ```bash
   sudo dnf swap ffmpeg-free ffmpeg --allowerasing
   ```
2. **Python tools** (uses [uv](https://docs.astral.sh/uv/)):
   ```bash
   uv tool install yt-dlp
   ```
   ```bash
   uv venv && uv pip install faster-whisper
   ```
3. **Claude Code** for the `suggest` step (`claude -p` uses your Claude login, no API key).

Check it all works:
```bash
uv run python test_clip.py
```

## Workflow per source video

Only clip videos a campaign gives you or explicitly allows. Content Rewards pays for approved clips from its campaigns; clipping anyone else's video earns nothing and risks copyright strikes.

```bash
yt-dlp -f "bv*[height<=1080]+ba/b" --merge-output-format mp4 -o "src/%(id)s.%(ext)s" "<campaign video URL>"
```
```bash
uv run python clip.py transcribe src/VIDEO_ID.mp4
```
```bash
uv run python clip.py suggest src/VIDEO_ID.mp4
```
Open `src/VIDEO_ID.clips.json`, read the suggestions, set `"approved": true` on the ones worth posting, and fix any start/end times or hooks.
```bash
uv run python clip.py render src/VIDEO_ID.mp4
```
Finished clips land in `clips/`. Watch each one before posting, then log each post in the [Clip Tracker](https://docs.google.com/spreadsheets/d/1r7F1tbJgIajOkpUsKpJejZkv80YfgEQiiVReSgHQcts/edit) sheet: one row per post, so the same clip on three platforms is three rows. Est. payout is calculated from views, the campaign rate and the fee on the Summary tab.

## Settings

`clip.config.json` holds the settings:

| Setting | Default | What it does |
|---|---|---|
| `disclosure` | `"Ad"` | Paid-content label burned into the top-left of every clip. Content Rewards makes you responsible for FTC disclosure, so keep it on for campaign clips; "Paid partnership" also works. |
| `disclosure_seconds` | `0` | How long the label shows; `0` means the whole clip. |
| `whisper_model` | `"small"` | `medium` for better accuracy, `small.en` for English-only sources. `transcribe` also takes a model as a second argument. |
| `suggest_model` | `"sonnet"` | Claude model that picks moments. `haiku` costs least, `opus` most. |
| `words_per_line` | `3` | Caption words shown at once. |
| `min_clip_seconds`, `max_clip_seconds` | `8`, `90` | Suggested clips outside this range are rejected. |

Also turn on each platform's own disclosure when posting: YouTube "includes paid promotion", TikTok "content disclosure", Instagram "paid partnership".

## Other knobs

- Caption look: the `ASS_HEADER` styles in `clip.py` (font, size, position).
- What Claude looks for: `suggest_prompt.md`.
- Framing is a centre crop. Speakers who sit off-centre will be cut off; fix the clip by hand or add face tracking later.
