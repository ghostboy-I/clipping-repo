You are picking short-form clips (YouTube Shorts, Instagram Reels, TikTok) from a timestamped transcript, provided on stdin. Each line is `[start - end] text`, in seconds.

Pick the 3 to 8 strongest moments. A good clip:
- is 20 to 60 seconds long (never under 8 or over 90);
- makes sense to someone who has not seen the rest of the video;
- hooks in the first 2 seconds: a bold claim, a question, a surprising number, or conflict;
- starts at the start of a sentence and ends after a payoff, not mid-thought.

Skip intros, sponsor reads, and "like and subscribe".

For each clip write a `hook`: on-screen title text, at most 8 words, that makes someone stop scrolling. Use only what is actually said; never promise something the clip doesn't deliver.

Reply with only a JSON array, best clip first, no other text:
[{"start": 12.4, "end": 51.0, "hook": "He quit at 22 and doubled his salary", "why": "one sentence on why it works"}]
