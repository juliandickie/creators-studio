# Cost Tracking Reference

> Load this on-demand when the user asks about costs or before batch operations.

## Pricing Table

| Model | Resolution | Cost/Image | Notes |
|-------|-----------|-----------|-------|
| Nano Banana 3 (`gemini-nano-banana-3`) | 1K | $0.0336 | Drafts, web |
| Nano Banana 3 | 2K | $0.0504 | Plugin default |
| Nano Banana 3 | 4K | $0.113 | Print/hero images |
| Nano Banana 3 | 8K | $0.3402 | Large format, about 45 s |
| Nano Banana 3 | exact `WIDTHxHEIGHT` | by area | 1K or 2K, see below |
| Nano Banana 2.1 (`gemini-nano-banana-2.1`) | 1K / 2K / 4K | $0.0336 / $0.0504 / $0.113 | Same prices as Nano Banana 3 |
| Nano Banana 2 (`gemini-3.1-flash-image`) | 512 / 1K / 2K / 4K | $0.045 / $0.067 / $0.101 / $0.151 | Only model with 512 |
| Nano Banana 2 Lite (`gemini-3.1-flash-lite-image`) | 1K | $0.0336 | 1K only, fastest |
| Batch API | Any | 50% of above | Asynchronous, higher latency |
| Replicate (`google/nano-banana-3`) | 1K / 2K / 4K / 8K | $0.0336 / $0.0504 / $0.1134 / $0.3402 | Billed per output image |
| Replicate (`google/nano-banana-2.1`) | 1K / 2K / 4K | $0.0336 / $0.0504 / $0.1134 | Billed per output image |
| Replicate (`bytedance/seedream-5-lite`) | 2K / 3K | $0.035 | One flat price per output image |
| Replicate (`bytedance/seedream-5-pro`) | 1K / 2K | $0.045 / $0.09 | Layer decomposition is not wired |

Prices are per output image, from Google's model pages and Replicate's model pages, checked 2026-12-07 (Nano Banana 3 and Seedream 5 on 2026-12-09).

**Exact sizes** are billed by area. Google accepts an exact size of at most 4096 patches of 32x32 px, each side rounded up (the 2K tier), so it bills as 1K (up to 1.1 MP) or 2K. `cost_tracker.py` also maps larger areas to 4K (up to 17 MP) and 8K, but Google rejects those sizes. A live check of `1080x1350` billed as 2K.

**Every returned image is billed.** A layer split with 3 layers, a cutout of 3 objects or a Seedream set of 4 bills that many images. Log them with `--count`.
Re-check at https://ai.google.dev/gemini-api/docs/pricing before quoting a batch.

## Free Tier

None of the current image models (Nano Banana 3, 2.1, 2, 2 Lite, Seedream 5) has a free tier on the Gemini API, and Replicate has none either. Every image is billed.

## Cost Tracker Commands

```bash
# Log a generation
cost_tracker.py log --model gemini-nano-banana-3 --resolution 2K --prompt "coffee shop hero"

# Log a call that returned several images (layers, cutouts, Seedream sets)
cost_tracker.py log --model gemini-nano-banana-3 --resolution 2K --count 3 --prompt "layer split"

# Log an exact-size render
cost_tracker.py log --model gemini-nano-banana-3 --resolution 1080x1350 --prompt "ig feed"

# View summary (total + last 7 days)
cost_tracker.py summary

# Today's usage
cost_tracker.py today

# Estimate before batch
cost_tracker.py estimate --model gemini-nano-banana-3 --resolution 2K --count 10

# Reset ledger
cost_tracker.py reset --confirm
```

## Storage

Ledger stored at `~/.creators-studio/costs.json`. Created automatically on first use.
