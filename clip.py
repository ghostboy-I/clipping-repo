#!/usr/bin/env python3
"""Phase 1 clipper: transcribe -> Claude suggests moments -> you approve -> vertical clips with captions.

  python clip.py transcribe src/talk.mp4 [model]  # writes src/talk.words.json + src/talk.transcript.txt
  python clip.py suggest src/talk.mp4             # Claude picks moments -> src/talk.clips.json
  # edit src/talk.clips.json: set "approved": true on the clips you want, adjust times and hooks
  python clip.py render src/talk.mp4              # clips/talk-01.mp4, ... for approved clips
"""
import json
import subprocess
import sys
from pathlib import Path

W, H = 1080, 1920
WORDS_PER_LINE = 3
MIN_LEN, MAX_LEN = 8, 90  # seconds; Shorts, Reels and TikTok all take this range
PROMPT = Path(__file__).with_name("suggest_prompt.md")

ASS_HEADER = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,7,0,2,80,80,560,1
Style: Hook,DejaVu Sans,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,3,16,0,8,90,90,230,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def files(video):
    stem = Path(video).with_suffix("")
    return {k: Path(f"{stem}.{k}.{ext}") for k, ext in (("words", "json"), ("transcript", "txt"), ("clips", "json"))}


def transcribe(video, model="small"):
    from faster_whisper import WhisperModel  # imported here so render works without it installed

    f = files(video)
    segments, _ = WhisperModel(model, compute_type="int8").transcribe(str(video), word_timestamps=True, vad_filter=True)
    words, lines = [], []
    for s in segments:
        lines.append(f"[{s.start:7.1f} - {s.end:7.1f}] {s.text.strip()}")
        words += [{"start": round(w.start, 2), "end": round(w.end, 2), "text": w.word.strip()} for w in s.words]
    f["words"].write_text(json.dumps(words))
    f["transcript"].write_text("\n".join(lines) + "\n")
    print(f"{len(words)} words -> {f['transcript']}")


def parse_clips(text, duration):
    """Pull the JSON array out of Claude's reply and reject clips that can't be rendered."""
    clips = json.loads(text[text.index("["): text.rindex("]") + 1])
    for i, c in enumerate(clips, 1):
        start, end = float(c["start"]), float(c["end"])
        assert 0 <= start < end <= duration + 1, f"clip {i}: {start}-{end} is outside the video (0-{duration:.0f}s)"
        assert MIN_LEN <= end - start <= MAX_LEN, f"clip {i}: {end - start:.0f}s long, need {MIN_LEN}-{MAX_LEN}s"
        c.update(start=start, end=end, hook=str(c.get("hook", "")), approved=bool(c.get("approved", False)))
    return clips


def suggest(video):
    f = files(video)
    words = json.loads(f["words"].read_text())
    reply = subprocess.run(["claude", "-p", PROMPT.read_text()], input=f["transcript"].read_text(),
                           capture_output=True, text=True, check=True).stdout
    clips = parse_clips(reply, words[-1]["end"])
    f["clips"].write_text(json.dumps(clips, indent=2))
    print(f"{len(clips)} suggestions -> {f['clips']}  (set \"approved\": true on the ones to render)")


def ass_time(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02}:{t % 60:05.2f}"


def ass_text(s):
    return s.replace("{", "(").replace("}", ")").replace("\n", " ")  # braces are ASS override tags


def captions(words, start, end, hook):
    inside = [w for w in words if w["start"] >= start and w["end"] <= end]
    events = []
    if hook:
        events.append(f"Dialogue: 1,{ass_time(0)},{ass_time(end - start)},Hook,,0,0,0,,{ass_text(hook)}")
    for i in range(0, len(inside), WORDS_PER_LINE):
        chunk = inside[i:i + WORDS_PER_LINE]
        line = ass_text(" ".join(w["text"] for w in chunk).upper())
        events.append(f"Dialogue: 0,{ass_time(chunk[0]['start'] - start)},{ass_time(chunk[-1]['end'] - start)},Cap,,0,0,0,,{line}")
    return ASS_HEADER + "\n".join(events) + "\n"


def render(video):
    f = files(video)
    words = json.loads(f["words"].read_text())
    approved = [c for c in json.loads(f["clips"].read_text()) if c.get("approved")]
    if not approved:
        sys.exit(f'No approved clips. Set "approved": true in {f["clips"]} first.')
    out_dir = Path("clips")
    out_dir.mkdir(exist_ok=True)
    stem = Path(video).stem
    for n, c in enumerate(approved, 1):
        name = f"{stem}-{n:02}"
        (out_dir / f"{name}.ass").write_text(captions(words, c["start"], c["end"], c["hook"]))
        # shortcut: centre crop to 9:16, fine for talking heads; add face tracking if speakers sit off-centre
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},subtitles={name}.ass"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(c["start"]), "-to", str(c["end"]),
                        "-i", str(Path(video).resolve()), "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{name}.mp4"],
                       cwd=out_dir, check=True)
        print(f"{out_dir / name}.mp4  {c['end'] - c['start']:.0f}s  {c['hook']}")


if __name__ == "__main__":
    commands = {"transcribe": transcribe, "suggest": suggest, "render": render}
    if len(sys.argv) < 3 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]](*sys.argv[2:])
