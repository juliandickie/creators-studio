# Scribe v3 can silently lose most of a recording

Date: 2027-01-02. Found while testing `scribe_v3` against another speech-to-text engine on real course audio and calls. It matters here because `scribe_v3` has been the default for `/create-transcript` since v4.10.0.

## What happened

One request out of 47 came back almost empty. The recording was a 445-second lesson with continuous speech.

**Words returned:** 11, where a good run returns about 1,390

**What filled the gap:** a single audio event, `[laughs]`, lasting 278 seconds

**Error:** none. The request succeeded, and the JSON was well formed.

The same file with the same settings was complete on every later run, so the fault is intermittent. The other 46 requests were complete. Their recordings ran from under 2 minutes to 94 minutes.

## Why the skill would miss it

The skill treats a successful request as a good transcript, and it caches the JSON. Every later format, rename and retitle then renders the broken cache. Step 8 (read back one rendered file) catches it only if someone notices that the transcript is far too short.

## How to spot it

Check two numbers in the cached JSON.

1. **Words per minute.** The 16 recordings in this test ran at 146 to 221. The broken reply had 1.5.
2. **The longest audio event.** In the longer calls, no healthy reply had one over 15 seconds.

If either looks wrong, delete the cached JSON and transcribe the file again.

## Status

Nothing in the skill has changed. A check that warns on both numbers would be small, and it would sit well in `transcribe.py` straight after the reply arrives. Julian has been offered it and has not decided.

## Also measured

**Keyterms are still the accuracy lever.** On four dental lessons, `scribe_v3` got 86 percent of names and clinical terms right with no keyterms (six runs), and 96 percent with 100 keyterms (one run). This agrees with `2026-09-14-scribe-medical-vs-general-bakeoff.md`.

**v2 against v3 on business calls:** level. Two calls held 129 uses of known names. `scribe_v2` got 124 right and `scribe_v3` got 123, so a v2 transcript does not need redoing for accuracy alone.
