# Cost Tracking Reference

> Load this on-demand when the user asks about costs or before batch operations.

## Pricing Table

| Model | Resolution | Cost/Image | Notes |
|-------|-----------|-----------|-------|
| Nano Banana 2.1 (`gemini-nano-banana-2.1`) | 1K | $0.0336 | Drafts, web |
| Nano Banana 2.1 | 2K | $0.0504 | Plugin default |
| Nano Banana 2.1 | 4K | $0.113 | Print/hero images |
| Nano Banana 2 (`gemini-3.1-flash-image`) | 512 / 1K / 2K / 4K | $0.045 / $0.067 / $0.101 / $0.151 | Only model with 512 |
| Nano Banana 2 Lite (`gemini-3.1-flash-lite-image`) | 1K | $0.0336 | 1K only, fastest |
| Batch API | Any | 50% of above | Asynchronous, higher latency |
| Replicate (`google/nano-banana-2.1`) | 1K / 2K / 4K | $0.0336 / $0.0504 / $0.1134 | Billed per output image |

Prices are per output image, from Google's model pages and Replicate's model pages, checked 2026-12-07.
Re-check at https://ai.google.dev/gemini-api/docs/pricing before quoting a batch.

## Free Tier

None of the current image models (Nano Banana 2.1, 2, 2 Lite) has a free tier on the Gemini API, and Replicate has none either. Every image is billed.

## Cost Tracker Commands

```bash
# Log a generation
cost_tracker.py log --model gemini-nano-banana-2.1 --resolution 2K --prompt "coffee shop hero"

# View summary (total + last 7 days)
cost_tracker.py summary

# Today's usage
cost_tracker.py today

# Estimate before batch
cost_tracker.py estimate --model gemini-nano-banana-2.1 --resolution 2K --count 10

# Reset ledger
cost_tracker.py reset --confirm
```

## Storage

Ledger stored at `~/.creators-studio/costs.json`. Created automatically on first use.
