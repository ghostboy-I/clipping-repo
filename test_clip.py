"""Self-checks for the parts of clip.py that don't need ffmpeg or Whisper. Run: python test_clip.py"""
from clip import ass_time, captions, parse_clips

assert ass_time(0) == "0:00:00.00"
assert ass_time(75.5) == "0:01:15.50"
assert ass_time(3725.25) == "1:02:05.25"

words = [{"start": s, "end": s + 0.4, "text": t} for s, t in
         [(9.0, "before"), (10.0, "one"), (10.5, "{two}"), (11.0, "three"), (11.5, "four"), (30.0, "after")]]
ass = captions(words, 10.0, 20.0, "Hook {text}")
events = [l for l in ass.splitlines() if l.startswith("Dialogue")]
assert events[0] == "Dialogue: 1,0:00:00.00,0:00:10.00,Hook,,0,0,0,,Hook (text)", events[0]
assert events[1] == "Dialogue: 0,0:00:00.00,0:00:01.40,Cap,,0,0,0,,ONE (TWO) THREE", events[1]
assert events[2] == "Dialogue: 0,0:00:01.50,0:00:01.90,Cap,,0,0,0,,FOUR", events[2]
assert len(events) == 3  # words outside the clip are dropped

# Disclosure label: whole clip by default, or only its first N seconds
disc = [l for l in captions(words, 10.0, 20.0, "", "Ad").splitlines() if ",Disc," in l]
assert disc == ["Dialogue: 2,0:00:00.00,0:00:10.00,Disc,,0,0,0,,Ad"], disc
disc = [l for l in captions(words, 10.0, 20.0, "", "Paid partnership", 3).splitlines() if ",Disc," in l]
assert disc == ["Dialogue: 2,0:00:00.00,0:00:03.00,Disc,,0,0,0,,Paid partnership"], disc
assert ",Disc," not in captions(words, 10.0, 20.0, "Hook")  # off unless asked for

reply = 'Here you go:\n[{"start": 5, "end": 40.5, "hook": "Big claim", "why": "x"}]\nDone.'
clips = parse_clips(reply, duration=120)
assert clips == [{"start": 5.0, "end": 40.5, "hook": "Big claim", "why": "x", "approved": False}], clips

for bad, msg in [('[{"start": 10, "end": 12}]', "long"), ('[{"start": 100, "end": 150}]', "outside")]:
    try:
        parse_clips(bad, duration=120)
        raise SystemExit(f"accepted a bad clip: {bad}")
    except AssertionError as e:
        assert msg in str(e), e

print("all checks passed")
