# Session Handoff 2026-12-09 - Nano Banana 3, isolation and layering, Seedream 5

**In flight:** nothing. Final state, closed 2026-12-09 evening: PR #29 (v4.12.0) merged as `8f9c333` and tagged `v4.12.0`. Follow-up sessions merged PR #30 (batch scripts on `post_gemini()`), #31 (`social.py` sizes within Google's 2K patch budget) and #32 (exact sizes refused before the call). This handoff ships in the v4.12.1 release PR; v4.12.1 is the GitHub release and the installed plugin version. Worktrees and merged branches were cleaned up and the related sessions archived. Verify with `git log`, `gh release list` and `claude plugin list` rather than trusting this paragraph.

**Correction to the v4.12.0 work below:** Google refuses an exact `WIDTHxHEIGHT` over 4,096 patches of 32x32 px (each side rounded up), so the v4.12.0 social sizes (about 4.2 MP) and the 2048x2048-area layer cap were refused for most shapes. The LinkedIn banner live check passed only because 4095x1023 is exactly 4,096 patches. Fixed in PR #31 and #32 (v4.12.1). Where this file says exact sizes reach the 4K or 8K tier, read: exact sizes bill as 1K or 2K only.

**State verified as of:** 2026-12-09 17:07 AEST for the sections below (pre-merge), session `ca5c4a63-5c52-46f2-817f-4e64fc037b33`

## Previous handoff

[SESSION-HANDOFF-2026-12-07-nano-banana.md](SESSION-HANDOFF-2026-12-07-nano-banana.md)

## Goal

Move the plugin onto Google's Nano Banana 3 (released 2026-12-08) and use what it can now do (transparency, cutouts, layers, upscale, SVG, masks, 8K, exact sizes), and decide where ByteDance's Seedream 5 Lite and Pro fit.

## State

**Repo:** `/Users/juliandickie/code/creators-studio-project/creators-studio` (GitHub `juliandickie/creators-studio`)

**main:** `d6f4707`, unchanged this session. The main checkout is on `main`.

**Branch:** `feat/nano-banana-3`, pushed, worktree `.claude/worktrees/nano-banana-3`. Commits: `f31de0a` generate and edit, `bb751af` MCP tools and SKILL.md, `ea218e2` Replicate scripts, `fbbded7` registry, prices and social, `c7efab7` docs and version bump, plus this handoff.

**PR:** [#29](https://github.com/juliandickie/creators-studio/pull/29), open, CI `validate` passed. Not merged, not tagged, no release, installed plugin still 4.11.1.

**Tests:** 313 pass (289 before).

**Blind test page:** https://claude.ai/artifact/QDAQ3SAJs9HwumuYgyVxxp (private to Julian).

**Not this session's work, left untouched:** the untracked `docs/dev-notes/2026-06-05-create-video-field-gaps.md` in the main checkout; worktrees `competent-elion-15e3fd` and `objective-davinci-633093`; local branches `claude/competent-elion-15e3fd`, `claude/elevenlabs-new-models-fe71d6`, `claude/objective-davinci-633093` (past its 2026-12-10 deletion window from the last handoff), `docs/session-handoff-2026-07-27` and `feat/elevenlabs-v4-scribe-v3`.

## What shipped (on the branch)

- **Default model:** `gemini-nano-banana-3` everywhere; Replicate `google/nano-banana-3`; registry image default `nano-banana-3`. 2.1 stays selectable.
- **New commands:** `generate --transparent`, `cutout`, `layers`, `upscale`, `svg`, `edit --mask`; 8K and exact `WIDTHxHEIGHT` sizes; PNG output; every image in a reply saved (`paths`).
- **New MCP tools:** `cutout_objects`, `split_layers`, `upscale_image`; new parameters on `generate_image` and `edit_image`.
- **Replicate:** one table-driven `run()` for Nano Banana 3, 2.1, Seedream 5 Lite and Pro; `replicate_edit.py` is a wrapper; 600 s polling with retries; paid URLs reported on a failed download.
- **Social:** exact-shape render at no less than the 2K tier, no crop, on Nano Banana 3.
- **Cost tracker:** new prices, exact sizes priced by tier, `log --count`.
- **Docs:** CHANGELOG, README, PROGRESS (session 33), ROADMAP, CLAUDE.md, every image reference, three new model docs, the dev-note, five pinned files in `../dev-docs/`.

## Decisions

**Default:** Nano Banana 3 everywhere (Julian). Same price as 2.1, ranks higher, and only it has the new features.

**Seedream:** registered with routing rules (Julian), and the blind test set the rule. Nano Banana 3 stays first for identity edits and matching sets; Seedream 5 Pro and Lite are the second opinion.

**API surface:** stay on `generateContent`. Google's guide now teaches only the Interactions API, but every feature works on `generateContent`.

**Layers:** ask for the source's exact shape, capped at the 2K tier. Rejected: full source size (a 24 MP photo billed every layer at 8K) and leaving the size to the model (it changed shape, and the stack did not line up).

**Social:** exact shape at 2K or more, then downscale. Rejected: keeping 4K plus crop (crops banners, costs $0.113 per group).

**Seedream 5 Pro layer split:** not wired. Replicate returns only URLs, so each layer's position is lost.

**Replicate edit:** merged into `replicate_generate.run()` instead of keeping a 242-line near-copy.

## Tried and failed

- **SVG layering on a photo:** it recomposed the scene (the cup came back twice as large). Use it for flat artwork only.
- **`responseFormat.image.delivery: URI`:** accepted and ignored; images still come back inline.
- **`candidateCount: 2`:** free HTTP 400. Ask for several images in the prompt.
- **Upscale with a text part:** free HTTP 400.
- **Masked edit with a mask that missed part of the saucer:** a ghost of the saucer stayed.
- **ImageMagick SVG rendering:** draws Gemini's SVG wrongly (no `href`/`<use>` support). Check SVG in Chrome.
- **Free probes for size limits:** Google checks thinking level and ratio before size, so pairing an invalid value hides the size check.

## Julian's feedback

- **Review loop (third time asked):** "keep running in a loop a /ponytail:ponytail-review at every step and fix everything it finds until there is nothing left to fix". Saved as memory `feedback_ponytail_review_loop`.
- **Blind tests:** he asked for blind split tests of Nano Banana 3 against Seedream for identity keeping and matching sets, before routing was decided.
- **Blind test notes:** for scene changes he preferred results that dressed the person for the setting ("presenting on stage in a jumper" felt wrong) and noticed the shape switch when no ratio was set.

## Recipes and footguns

**Run tests** (from the repo root or worktree):

```bash
python3 -m unittest discover tests
```

**After the merge, release from a clean tree:** fast-forward the main checkout to `origin/main`, detach the worktree at `origin/main`, then:

```bash
scripts/dev/release-zip.sh 4.12.0
```

Move `../creators-studio-v4.12.0.zip` from `.claude/worktrees/` to the workspace root.

**Update the installed plugin:**

```bash
claude plugin marketplace update outfit
```

```bash
claude plugin update creators-studio@outfit
```

**Footguns:**
- **Model-only features:** transparency, layers, cutouts, masks, upscale, SVG, 8K and exact sizes need `gemini-nano-banana-3`. Other models give a free 400.
- **Replicate Nano Banana 3:** only transparency, 8K and thinking. No layers, SVG, masks, upscale, exact sizes or 1:4 to 8:1 ratios.
- **Transparency prompts:** never write "checkerboard", "white background" or "solid background".
- **Multi-image costs:** each returned layer, cutout or set image is billed; log with `--count`.
- **Pixel sizes differ by host:** 16:9 8K is 10880x6120 on Google, 8192x4608 on Replicate.

## Kept files

`/Users/juliandickie/code/creators-studio-project/spikes/v4.12.0-nb3-seedream-blind/` (with README): the blind test page and key, votes, the three research reports, and the probe and live-check scripts. Generated images from the live checks are in `~/Documents/creators_generated/`.

## Open work

1. Done: merge, tag, release v4.12.1 and plugin update.
2. Done: batch scripts on `post_gemini()` (PR #30).
3. **Seedream 5 Pro layers:** only worth wiring through BytePlus direct, which returns each layer's position and name.
4. **Seedance trust watermark:** Seedream outputs carry a watermark that lets Seedance skip its real-person check (research claim, untested). It may unblock the Seedance E005 human-subject refusals in `/create-video`.
5. **Branch cleanup:** delete `claude/objective-davinci-633093` (past its window) and `feat/nano-banana-3` after the merge (multi-commit: wait 24 to 72 hours).
6. **`social.py` exact sizes are rejected (found 2026-12-09, after the merge).** On Nano Banana 3 every non-square placement fails with a free HTTP 400, because `generation_size()` asks for about 4.19 MP and Google allows at most 4096 patches of 32x32 px (each side rounded up). Fix `generation_size()` to stay within that budget, and decide whether shapes bigger than it (for example `yt-thumb` at 3840x2160) render at the cap and upscale. Details in PROGRESS.md session 34. **Fixed 2026-12-09 on branch `fix/social-size-budget` (PROGRESS.md session 35):** the largest size within the budget, and `4K` with the ratio for `yt-thumb` and `spotify-cover`. `generate.py`, `edit.py` and the MCP server refuse an over-budget exact size before the call since branch `fix/exact-size-budget` (PROGRESS.md session 36), which also fixed layer splits of photos over the 2K tier.

## Questions for Julian

- **Merge and tag:** merge PR #29 and tag v4.12.0 now that CI is green?
- **Old branches:** keep or clean up `claude/competent-elion-15e3fd`, `claude/elevenlabs-new-models-fe71d6` and `docs/session-handoff-2026-07-27` (asked on 2026-12-07, still open)?

## Kickoff prompt for the next session

```
Working directory: /Users/juliandickie/code/creators-studio-project (workspace, not a git repo). The plugin repo is creators-studio/ (GitHub juliandickie/creators-studio). Do branch work in a worktree under creators-studio/.claude/worktrees/, never in the main checkout.

READ FIRST, in order, and treat those over any assumption:
1. creators-studio/docs/SESSION-HANDOFF-2026-12-09-nano-banana-3.md (on main once PR #29 merges; until then on branch feat/nano-banana-3)
2. CLAUDE.md (workspace) and creators-studio/CLAUDE.md
3. creators-studio/PROGRESS.md, session 33
4. creators-studio/docs/dev-notes/2026-12-09-nano-banana-3-and-seedream-5-findings.md

State (verified 2026-12-09 17:07 AEST, session ca5c4a63-5c52-46f2-817f-4e64fc037b33):
- main = d6f4707. PR #29 (feat/nano-banana-3, v4.12.0) open, CI validate green, not merged, not tagged, no release; installed plugin 4.11.1.
- DONE on the branch: Nano Banana 3 default; cutout, layers, upscale, svg, masks, transparency, 8K, exact sizes; MCP tools cutout_objects, split_layers, upscale_image; Replicate run() with Seedream 5 Lite and Pro as second opinion (blind test: NB3 7, Seedream 1, ties 2); exact-shape social; 313 tests.
- OPEN (ranked in the handoff): merge and tag on Julian's go, then release zip and plugin update; batch scripts onto post_gemini(); Seedream Pro layers via BytePlus; Seedance trust-watermark idea.

DO NOT TOUCH (other sessions' work): the untracked docs/dev-notes/2026-06-05-create-video-field-gaps.md in the main checkout; worktrees competent-elion-15e3fd and objective-davinci-633093; branches claude/competent-elion-15e3fd, claude/elevenlabs-new-models-fe71d6, docs/session-handoff-2026-07-27, feat/elevenlabs-v4-scribe-v3.

Standing rules: verify by looking at real output (open the image, read the live API reply), never a status line. Run /ponytail:ponytail-review after every step and fix everything until clean. Sonnet subagents for fan-out. Never push, merge, tag or release without Julian's go. No em or en dashes, no colons in headings.

First action: run `gh pr view 29 --repo juliandickie/creators-studio --json state,mergeCommit` and `git -C creators-studio log --oneline -1 origin/main`, then ask Julian which open item to start.
```
