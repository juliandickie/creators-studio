# Session Handoff 2026-12-07 - Nano Banana 2.1 and the plugin's own image MCP server

Nothing is in flight. v4.11.0 and v4.11.1 are merged to `main` and released. Your installed plugin (`creators-studio@outfit`) is on 4.11.1, and the old `nanobanana-mcp` server is removed from your config. The only open choices are the ranked follow-ups under "Open work".

**State verified as of:** 2026-12-07 12:55 AEST, session `0b99d5d9-c32e-4164-b940-68d4584d25fc` (a side session started by `local_2773dc6c-b59f-4edd-9193-bb26a492adff`)

## Previous handoff

[SESSION-HANDOFF-2026-10-16.md](SESSION-HANDOFF-2026-10-16.md)

## Goal

Move image generation off the Gemini model ids Google has shut down or is retiring, onto the newest model, verified by live images. Then stop depending on a third-party MCP package that pins model ids.

## State

**Repo:** `/Users/juliandickie/code/creators-studio-project/creators-studio` (GitHub `juliandickie/creators-studio`)

**main:** `5ab7174` (v4.11.1), pushed. The main checkout is on `main` at `5ab7174`.

**Releases:** v4.11.1 (Latest, tag at `5ab7174`) and v4.11.0 (tag at `231f29b`). Zips are at `creators-studio-project/creators-studio-v4.11.0.zip` and `creators-studio-v4.11.1.zip`.

**PRs:** #26 (v4.11.0, squash-merged as `231f29b`) and #27 (v4.11.1, squash-merged as `5ab7174`). No PRs open.

**Installed plugin:** `creators-studio@outfit` 4.11.1 (user scope). `claude mcp list` in the repo shows `plugin:creators-studio:image` connected from the 4.11.1 cache, and no project-level warning.

**Old server:** `nanobanana-mcp` removed by Julian. It is absent from `~/.claude.json` (user and project scopes) and from `~/.claude/settings.json`.

**Local branches from this session:** `claude/objective-davinci-633093` (squash-merged, multi-commit) is kept until 24 to 72 hours after the merge, per the repo's branch-hygiene rule. `fix/mcp-config-in-plugin-json` (single commit) and this handoff's docs branch are deleted at close. All remote branches are gone.

**Not this session's work, left untouched:** the untracked `docs/dev-notes/2026-06-05-create-video-field-gaps.md` in the main checkout. Also the worktree `.claude/worktrees/competent-elion-15e3fd` on `feat/elevenlabs-v4-scribe-v3` (its work landed as v4.10.0, #25), and the local branches `claude/competent-elion-15e3fd`, `claude/elevenlabs-new-models-fe71d6` and `docs/session-handoff-2026-07-27`.

## What shipped

**v4.11.0 (#26):**
- **Default model:** every image script defaults to `gemini-nano-banana-2.1`, and the Replicate fallback uses `google/nano-banana-2.1`. Nano Banana 2 Lite is the budget option.
- **Prices:** corrected, with one price table in `cost_tracker.py`.
- **Own MCP server:** `skills/create-image/scripts/mcp_server.py`, with the tools `generate_image`, `edit_image`, `chat` (multi-turn, sends `thoughtSignature` parts back) and `describe_image` (`gemini-4-neon`).
- **File names and references:** files are named by their real format, and up to 14 reference images are allowed.
- **Shared request code:** `post_gemini()` retries 429, 500 and 503, and sends the key in the `x-goog-api-key` header.
- **Fixes:** the A/B tester's request body, Replicate list output, the content pipeline's video path, and `--thinking low`.

**v4.11.1 (#27):**
- **Server location:** the server is registered in `.claude-plugin/plugin.json` (`mcpServers`), and the root `.mcp.json` is removed.
- **Test:** a regression test guards this.

**Tests:** 289 pass. CI `validate` passed on both PRs.

## Decisions

**Model:**
- **Chosen:** `gemini-nano-banana-2.1` as the default everywhere. Google names it the replacement, it costs about half of Nano Banana 2 ($0.0336 / $0.0504 / $0.113 at 1K / 2K / 4K), and it passed live checks.
- **Rejected:** the GA `gemini-3.1-flash-image` as the default. It costs twice as much, and even its 512 tier costs more than 2.1 at 1K. It stays registered as `nano-banana-2` for 512 output only.

**MCP route:**
- **Chosen (Julian):** build our own server. His words: "long term it's easier to not have to worry about an upstream."
- **Rejected:** making the direct path primary, switching to another npm package, and waiting on upstream.

**Server design:**
- **Plain library only:** stdlib Python over stdio, wrapping `generate.py` and `edit.py`.
- **Model choice:** the model is a free string, with no list of allowed ids.
- **Upload check:** only files whose bytes are JPEG, PNG, WebP or GIF are uploaded.
- **Errors:** the script's stdout errors are captured and returned with `isError`.
- **Concurrency:** one request at a time, marked with a `shortcut:` comment.
- **Chat history:** kept in memory per session.

**Describe tool:**
- **Chosen:** the text model `gemini-4-neon`.
- **Rejected:** the image model, because Nano Banana 2.1 ignores `responseModalities: ["TEXT"]` and draws an image.

**File naming:**
- **Chosen:** name files by their bytes (`image_ext()`).
- **Rejected:** asking Google for PNG. `generateContent` has no such option: `imageOutputOptions`, `outputMimeType` and `mimeType` in `imageConfig` are all rejected with HTTP 400.

**Registration:**
- **Chosen:** `plugin.json` `mcpServers`.
- **Rejected:** a root `.mcp.json`, which Claude Code also reads as project config.

**Batch scripts:** `abtester.py`, `slides.py`, `social.py` and `brandbook.py` keep their own request loops. They continue a batch when one image fails, which `post_gemini()` would not do.

## Tried and failed

- **The brief's premise:** it said the direct path had been failing since June. It wasn't: the preview id still generated an image on 2026-12-07.
- **A 512 request on 2.1:** HTTP 400, "Image size 512 is not supported for this model" (free).
- **Text-only on 2.1:** it returned an image anyway (cost one 1K image).
- **PNG output:** three field-name probes were rejected (free).
- **A mistyped commit hash in `gh pr merge --match-head-commit`:** the merge was refused. Read the hash with `gh pr view --json headRefOid` and retry.

## Julian's feedback

- **Review loop:** "keep running in a loop a /ponytail:ponytail-review at every step and fix everything it finds until there is nothing left to fix." He asked for this twice, so do it on this stream of work.
- **Long-term approach:** own the integration rather than depend on an upstream package.
- **Old server:** Julian ran the removal himself, then asked for the plugin update and verification.

## Recipes and footguns

**Run tests** (from the repo root):

```bash
python3 -m unittest discover tests
```

**Release from a clean tree:**
1. Fast-forward the main checkout to `origin/main`. The script needs local `main` to equal `origin/main`.
2. In your own worktree, run `git checkout --detach origin/main`.
3. Run `scripts/dev/release-zip.sh X.Y.Z "notes"`.
4. Move `../creators-studio-vX.Y.Z.zip` from `.claude/worktrees/` to the workspace root.
5. Return the worktree to its branch.

The script zips the current folder, untracked files included. Your main checkout has an untracked dev-note, which is why the release is built from a clean worktree instead.

**Update the installed plugin:** it comes from the `outfit` marketplace, which tracks `main` with no pin.

```bash
claude plugin marketplace update outfit
```

```bash
claude plugin update creators-studio@outfit
```

**Test the image server directly over stdio:**

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 skills/create-image/scripts/mcp_server.py
```

**Footguns:**
- **Google key:** it lives in `~/.creators-studio/config.json` as `google_ai_api_key`, which the server and scripts read.
- **Root `.mcp.json`:** never add one for the plugin's own server. Claude Code reads it for every session opened under that folder, including worktrees under the main checkout.
- **Image format:** Gemini returns JPEG bytes. Older outputs from before v4.11.0 are JPEG files with a `.png` name, and Google still accepts them as inputs.
- **Thinking levels:** Nano Banana 2.1 accepts `minimal`, `medium` and `high`. Nano Banana 2 and Lite accept only `minimal` and `high`.
- **Replicate output:** `google/nano-banana-2.1` returns its output as a one-item list.

## Kept files

None. The scratchpad held only probe images, third-party npm tarballs read for lessons (`@fjacquet/nano-banana-mcp`, `@kindlmann/nano-banana-mcp`) and throwaway test files. Generated images are in `~/Documents/creators_generated/`. API findings are recorded in [docs/dev-notes/2026-12-07-gemini-image-api-findings.md](dev-notes/2026-12-07-gemini-image-api-findings.md).

## Open work

1. **Batch scripts:** move `abtester.py`, `slides.py`, `social.py` and `brandbook.py` onto `post_gemini()`. That needs a variant that returns an error instead of exiting, so a batch can continue. Today they miss the 5xx retries and still put the key in the URL.
2. **dev-docs:** pin the Nano Banana 2.1 model cards in `../dev-docs/` (the Google model page and the Replicate `google/nano-banana-2.1` page), as the workspace CLAUDE.md asks for model references.
3. **Lite model:** live-test `gemini-3.1-flash-lite-image`. It is documented and priced but has never been called.
4. **Pro model:** decide whether to register `gemini-3-pro-image`. It is GA, but the plugin does not use it and it is untested.
5. **Branch cleanup:** delete the local branch `claude/objective-davinci-633093` after 2026-12-08 to 2026-12-10.

## Questions for Julian

- **Ponytail review loop:** should it become a standing rule for creators-studio work, written into the repo CLAUDE.md, or stay per request?
- **Old branches:** the local branches `claude/competent-elion-15e3fd`, `claude/elevenlabs-new-models-fe71d6` and `docs/session-handoff-2026-07-27` belong to other sessions. Keep them or clean them up?

## Kickoff prompt for the next session

```
Working directory: /Users/juliandickie/code/creators-studio-project (workspace, not a git repo). The plugin repo is creators-studio/ (GitHub juliandickie/creators-studio). Do branch work in a worktree under creators-studio/.claude/worktrees/, never in the main checkout.

READ FIRST, in order, and treat those over any assumption:
1. creators-studio/docs/SESSION-HANDOFF-2026-12-07-nano-banana.md
2. CLAUDE.md (workspace) and creators-studio/CLAUDE.md
3. creators-studio/PROGRESS.md, session 32 (three parts)
4. creators-studio/docs/dev-notes/2026-12-07-gemini-image-api-findings.md

State (verified 2026-12-07 12:55 AEST, session 0b99d5d9-c32e-4164-b940-68d4584d25fc):
- main = 5ab7174 (v4.11.1), pushed. Releases v4.11.1 (Latest) and v4.11.0 published. No open PRs.
- Image default is gemini-nano-banana-2.1. The plugin's own image MCP server is skills/create-image/scripts/mcp_server.py, registered in .claude-plugin/plugin.json mcpServers. The installed plugin is creators-studio@outfit 4.11.1. The old nanobanana-mcp is removed.
- DONE: model swap, own MCP server (generate, edit, chat, describe), real file formats, 14 reference images, .mcp.json fix.
- OPEN (ranked in the handoff): move abtester/slides/social/brandbook onto post_gemini() with a non-exiting error variant; pin the Nano Banana 2.1 model cards in dev-docs/; live-test gemini-3.1-flash-lite-image; decide on gemini-3-pro-image.

DO NOT TOUCH (other sessions' work, not yours to redo): the untracked docs/dev-notes/2026-06-05-create-video-field-gaps.md in the main checkout; the worktree .claude/worktrees/competent-elion-15e3fd; the local branches claude/competent-elion-15e3fd, claude/elevenlabs-new-models-fe71d6 and docs/session-handoff-2026-07-27.

Standing rules: verify by looking at real output (open the generated image, read the live API reply), never a status line. Run a /ponytail:ponytail-review after every step and fix everything it finds until it comes back clean. Sonnet subagents for fan-out. Never push, merge, tag or release without Julian's go. No em or en dashes, no colons in headings.

First action: read the handoff, confirm `git -C creators-studio log --oneline -1 origin/main` shows 5ab7174, then ask Julian which open item to start.
```
