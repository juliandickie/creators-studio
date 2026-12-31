<!-- Updated: 2026-04-17 -->
<!-- Originally forked from: https://github.com/AgriciDaniel/banana-claude -->

![Creators Studio](screenshots/cover-image.webp)

# Creators Studio

> **Imagine · Direct · Generate** - Creative Engine for Claude Code

**You shouldn't have to be an AI prompt engineer to make on-brand content.** Most AI image tools hand you a text box and a generic model - you spend more time wrangling prompts than creating, and the output never quite matches your brand voice. Creators Studio flips the script: **Claude becomes your Creative Director**, interpreting your intent, selecting the right domain expertise, and orchestrating the best-in-class AI models for every shot - images, video, audio, and lip-sync - all from inside Claude Code.

Let an AI that's been trained on the best practices for every model write the prompts for you, instead of spending hours teaching yourself to prompt-engineer a moving target.

[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-blue)](https://claude.ai/claude-code)
[![Version](https://img.shields.io/badge/version-4.13.0-coral)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

<details>
<summary><b>📑 Table of Contents</b></summary>

- [The Problem](#the-problem)
- [Meet Your Creative Director](#meet-your-creative-director)
- [The Plan](#the-plan)
- [What You Can Make](#what-you-can-make)
  - [📷 Images](#-images)
  - [🎬 Video](#-video)
  - [🎙️ Audio](#-audio)
- [Installation & Setup](#installation--setup)
- [Quick Start](#quick-start)
- [Commands](#commands)
- [How It Works](#how-it-works)
- [The 5-Component Prompt Formula](#the-5-component-prompt-formula)
- [Domain Modes](#domain-modes)
- [Models](#models)
- [Architecture](#architecture)
- [Release History](#release-history)
- [Requirements](#requirements)
- [License](#license)

</details>

## The Problem

**Generic AI tools cost you hours and give you work that doesn't look like your brand.** If you've tried producing visual content with AI, you already know the pattern:

- 🎯 **Prompt fatigue** - you spend more time tuning the wording than creating the thing
- 🎨 **Brand drift** - the output looks like "AI art," not your product, your tone, or your aesthetic
- 🔄 **Model lock-in** - you pick a tool, learn its quirks, and a better model ships six weeks later

The AI race is emphatically **not finished**. Kling beat VEO to become the video default. ElevenLabs beat Lyria to become the music default. Fabric opened lip-sync that Kling can't do. The next swap is coming. Anchoring your workflow to any one model will cost you.

## Meet Your Creative Director

Creators Studio installs a **Creative Director skill** into Claude Code. Claude isn't just calling a model API - it's reading your intent, consulting the locked reference guides for every model (*"describe the scene, don't just list keywords"* for Gemini 3.1; character-matching start_image prompts for Kling; audio-duration-calibrated line lengths for ElevenLabs voices), selecting the right provider, constructing the optimized prompt, and orchestrating the result. You describe what you want. Claude figures out how.

**The model-agnostic philosophy is deliberate.** When a new model wins a head-to-head bake-off, it becomes the new default - without you having to relearn the prompting rules. v3.8.0 made Kling v3 the video default after a 94-generation bake-off against VEO. v3.8.3 made ElevenLabs Music the music default after a 12-genre blind A/B test. The underlying `/create-image` and `/create-video` commands don't change. Your brand presets don't change. Your existing workflow doesn't change.

![How It Works](screenshots/pipeline-flow.webp)

## The Plan

Three steps. No prompt engineering required.

| 1 | 2 | 3 |
|---|---|---|
| **Install the plugin** - one `claude plugin install` command, guided API-key setup | **Describe your intent** - "a product launch hero for wireless earbuds" or "30-second narrated explainer video" | **Claude directs best-in-class AI** - selects domain mode, constructs optimized prompts, orchestrates generation, hands you the result |

## What You Can Make

Three creative surfaces, one Creative Director.

### 📷 Images

**Brand-native visual assets across 87 sizes and ratios on 16 platforms** - broadcast social (Instagram, Facebook, YouTube, LinkedIn, Twitter/X, TikTok, Pinterest, Threads, Snapchat, Google Ads, Spotify, BlueSky) plus messaging channels for marketing campaigns and automated response engines (Telegram, Signal, WhatsApp, ManyChat). Presentations, brand books, and product assets too. Claude reads your intent, picks a domain lens (Cinema, Product, Editorial, UI/Web, Logo, Landscape, etc.), applies your brand style guide if you have one, and generates at the correct aspect ratio and resolution for the target surface - at max-quality upload specs, not platform minimums.

![5-Input Creative Brief](screenshots/creative-brief.webp)

![Asset Registry](screenshots/asset-registry.webp)

![Brand Guide Builder](screenshots/brand-builder.webp)

![Platform-Native Generation](screenshots/social-platforms.webp)

![Deck Builder](screenshots/deck-builder-new.webp)

![A/B Testing](screenshots/ab-testing.webp)

![Content Pipeline](screenshots/content-pipeline.webp)

**Key features:** 5-Input Creative Brief · 11 Domain Modes · 5-Component Prompt Formula · Edit-First refinements · Brand Style Guides · Asset Registry (save once, reuse everywhere) · Platform-native generation (87 sizes × 16 platforms at max-quality specs) · Slide decks and brand books · A/B prompt variation testing · Multi-format output · Session history with gallery export.

### 🎬 Video

**Cinematic sequences with character cohesion, professional audio, and lip-synced narration.** From a one-line idea to a 30-second shipped video: plan the shot list, approve the storyboard frames before burning video budget, generate the clips with the character locked across every shot, and stitch the final with a full audio bed.

![Character Consistency](screenshots/character-consistency.webp)

![Idea to Final](screenshots/video-idea-to-final.webp)

![Video Pipeline](screenshots/video-pipeline.webp)

![Video Domain Modes](screenshots/video-domain-modes.webp)

![Sequence Production](screenshots/sequence-production.webp)

![Storyboard Workflow](screenshots/storyboard-workflow.webp)

**Key features:** Kling v3 Std default (1080p, $0.02/s, 1:1 Instagram-square native) · VEO 3.1 opt-in backup · Character consistency via `start_image` + matched prompt · Multi-shot sequence pipeline (plan → storyboard → generate → stitch) · Mandatory review gate before expensive clip generation · Fabric 1.0 lip-sync (any face + any audio → talking-head MP4) · Image-to-video (animate a still from `/create-image`) · FFmpeg stitch/concat/trim utilities.

### 🎙️ Audio

**Music, sound effects, narration and mixed audio beds - on their own with `/create-audio`, or laid over your video.** Custom voice design from plain-English descriptions. Instant Voice Cloning. Multi-provider music with negative-prompt support. Side-chain ducking. End-to-end audio-bed replacement in one command.

![Audio Pipeline](screenshots/audio-pipeline.webp)

**Key features:** ElevenLabs Sound Effects (whooshes, impacts, Foley, seamless ambience loops, drum loops) · ElevenLabs TTS narration (custom voice design + IVC) · ElevenLabs Music (default, won 12-0 blind bake-off vs Lyria) · Lyria 2 alternative ($0.06/clip, negative-prompt support) · Side-chain ducking (music dips under narration automatically) · Auto-measured per-voice WPM for duration-calibrated line lengths · Client-side stripping of copyrighted-creator triggers (so Lyria/Eleven Music don't reject your prompt) · Full audio-bed replacement pipeline for stitched video sequences.

---

**The whole system is the product.** Brand presets feed into images AND video. Asset registry entries appear in both. A custom voice designed once plays in every narrated video. The workflows are deliberately connected.

## Installation & Setup

### Prerequisites

- [Claude Code](https://claude.ai/claude-code) installed and working
- [Git](https://git-scm.com/) installed

### Install (recommended - native plugin marketplace)

In any Claude Code session, run:

```
/plugin marketplace add juliandickie/creators-studio
/plugin install creators-studio@creators-studio-marketplace
```

That's it. Claude Code clones the marketplace, fetches the plugin, and registers `/create-image` and `/create-video` immediately. No `git clone`, no `--plugin-dir`, no `/reload-plugins` dance.

<details>
<summary><b>Alternative: clone for local development</b></summary>

If you want to hack on the plugin itself rather than just use it:

```bash
git clone https://github.com/juliandickie/creators-studio.git ~/creators-studio
claude --plugin-dir ~/creators-studio
```

Use `/reload-plugins` after edits to pick up changes without restarting.

</details>

### Configure your Google AI API key

Get a key at [Google AI Studio](https://aistudio.google.com/apikey) with billing enabled, then in Claude Code:

```
/create-image setup
```

Claude walks you through the key setup conversationally. Your key is saved to `~/.creators-studio/config.json`, where the plugin's own image server and the fallback scripts read it (v4.2.2+ - auto-migrates from the legacy `~/.banana/config.json` on first run). Keys never leave your machine and are never sent to GitHub.

> **Image cost:** about $0.05 per 2K image on Nano Banana 3. The current Gemini image models have no free tier.
>
> **Video generation (paid):** Kling v3 Std at $0.02/s via Replicate ($0.16 per 8s clip). VEO 3.1, the opt-in backup, uses the same Replicate token.

### Test it

```
/create-image generate "a golden banana wearing a beret"
```

If you see an image path and the file exists, you're all set.

### Updating

```
/plugin marketplace update creators-studio-marketplace
/plugin update creators-studio
```

The first command refreshes the marketplace catalog from GitHub; the second pulls down any new plugin version. If you installed via the local-clone alternative above, run `cd ~/creators-studio && git pull` instead, then `/reload-plugins`.

<details>
<summary><b>🔧 Optional: Replicate as fallback backend</b></summary>

Replicate provides an alternative API backend using `google/nano-banana-3` for images and is the required backend for Kling v3 video and Fabric 1.0 lip-sync. Useful when the MCP server isn't available, or if you prefer simpler auth.

1. Get a token at [replicate.com/account/api-tokens](https://replicate.com/account/api-tokens)
2. In Claude Code: `/create-image setup replicate`
3. Paste the token when prompted

The image fallback chain is automatic: MCP → Direct Gemini API → Replicate. Video always uses Replicate for Kling/Fabric.

</details>

<details>
<summary><b>🎬 Optional: VEO 3.1 video (Replicate, paid)</b></summary>

VEO is the opt-in backup for video. It runs through Replicate and needs only the Replicate token you already use for Kling. Google shut down VEO on its own API on 2026-10-22.

Invoke via `/create-video generate "..." --provider veo --tier {lite|fast|standard}`.

</details>

## Quick Start

```bash
# --- Images ---
/create-image generate "a hero image for a coffee shop website"
/create-image generate "a sticker of a smiling banana, flat colors" --transparent    # real transparent PNG
/create-image cutout ~/photos/desk.jpg "the notebook, the pen, the coffee cup"       # one transparent PNG per object
/create-image layers ~/photos/poster.png                                            # background + transparent layers
/create-image upscale ~/photos/hero.jpg 4K
/create-image svg "a rising sun over a mountain peak, flat logo"                    # editable layered SVG
/create-image social "product launch hero" --platforms ig-feed,yt-thumb,li-feed,tt-feed
/create-image slides plan --content ~/transcripts/ --preset my-brand
/create-image brand                                                        # conversational brand-guide builder
/create-image asset create "my-product" --reference ~/photos/item.jpg      # save for reuse
/create-image batch "landing page hero for fintech app" 3                  # Literal + Creative + Premium variations

# --- Video ---
/create-video generate "product reveal of wireless earbuds on dark surface"
/create-video animate ~/image.png "slow orbit revealing the product"
/create-video sequence plan --script "30-second product launch ad" --target 30
/create-video sequence storyboard --plan shot-list.json
/create-video sequence review --plan shot-list.json --storyboard ~/storyboard/
/create-video sequence generate --storyboard ~/storyboard/
/create-video sequence stitch --clips ~/clips/ --output final.mp4

# --- Audio + Lip-sync ---
/create-audio music --prompt "warm acoustic folk, fingerpicked guitar, hopeful, 90 BPM"
/create-audio sfx --prompt "a single soft whoosh transition" --duration 2
/create-audio voice design --description "warm baritone with a slight British accent"
/create-video audio pipeline --video final.mp4 --text "Meet the new..." --music-prompt "cinematic swell"
/create-video lipsync --image face.jpg --audio narration.mp3

# --- Utilities ---
/create-image cost summary
/create-image status
```

Claude acts as Creative Director for every call - selecting domain modes, constructing optimized prompts, and managing brand/asset consistency across media.

## Commands

### 📷 Image Commands

| Command | Description |
|---------|-------------|
| `/create-image` | Interactive - Claude detects intent and guides you |
| `/create-image generate <idea>` | Full Creative Director pipeline |
| `/create-image edit <path> <instructions>` | Intelligent image editing (add `--mask` to limit the edit to a painted area) |
| `/create-image generate <idea> --transparent` | **v4.12.0** Sticker, icon or product asset as a real transparent PNG |
| `/create-image cutout <path> <objects>` | **v4.12.0** Cut objects out of a photo, one transparent PNG per object |
| `/create-image layers <path> [elements]` | **v4.12.0** Split an image into a clean background plus transparent layers at their original positions |
| `/create-image upscale <path...> [2K\|4K\|8K]` | **v4.12.0** Upscale 1 to 14 images, keeping the composition |
| `/create-image svg <idea>` | **v4.12.0** Logo, icon or flat graphic as an editable layered SVG plus a PNG preview |
| `/create-image chat` | Multi-turn visual session (character/style consistent) |
| `/create-image slides [plan\|prompts\|generate]` | Slide deck pipeline: content → design brief → prompts → batch images |
| `/create-image inspire [category]` | Browse prompt database for ideas |
| `/create-image batch <idea> [N]` | Generate N variations (default: 3) |
| `/create-image social <idea> --platforms <list>` | Platform-native image generation (87 sizes × 16 platforms, max-quality upload specs, exact-shape render (2K tier, 4K for the two largest) on Nano Banana 3 with no crop, text-rendering by default) |
| `/create-image brand` | Conversational brand guide builder (learn → refine → preview → save) |
| `/create-image asset [list\|show\|create\|delete]` | Manage persistent character/product/object references |
| `/create-image reverse <image-path>` | Analyze image → extract 5-Component Formula prompt |
| `/create-image book --preset <name> [--tier quick\|standard\|comprehensive]` | Generate visual brand book (markdown + pptx + html) |
| `/create-image setup` | Guided Google AI API key setup |
| `/create-image setup replicate` | Guided Replicate token setup (optional fallback) |
| `/create-image status` | Check version, installation, and API key status |
| `/create-image update` | Pull latest version from GitHub |
| `/create-image preset [list\|create\|show\|delete]` | Manage brand/style presets |
| `/create-image cost [summary\|today\|estimate]` | View cost tracking and estimates |
| `/create-image formats <path> [--formats] [--sizes]` | Convert image to multiple formats/sizes |
| `/create-image history [list\|show\|export\|sessions]` | View session generation history and export gallery |
| `/create-image ab-test <idea> [--count N]` | Generate Literal/Creative/Premium variations and track preferences |
| `/create-image deck --images DIR --output PATH` | Assemble slide images into editable .pptx with brand styling |
| `/create-image analytics [--format html\|json]` | Usage analytics dashboard (cost trends, domain usage, quota) |
| `/create-image content <idea> --outputs hero,social,email` | Multi-modal content pipeline from a single idea |
| `/create-image vectorize <image>` | **v4.1.0** Convert raster (PNG/JPG/WEBP) → scalable SVG via Recraft Vectorize ($0.01/call) |

### 🎬 Video Commands

| Command | Description |
|---------|-------------|
| `/create-video generate <idea>` | Text-to-video with full Creative Director pipeline |
| `/create-video animate <image> <motion>` | Animate a still image (from /create-image or uploaded) |
| `/create-video sequence plan --script "..." --target Ns [--shot-types ...]` | Break a script into a shot list with shot-type defaults |
| `/create-video sequence storyboard --plan PATH [--shots 1,3-5]` | Generate start/end frame pairs (optionally a subset) |
| `/create-video sequence review --plan PATH --storyboard DIR` | Generate REVIEW-SHEET.md - mandatory approval gate in v3.6.3+ |
| `/create-video sequence generate --storyboard PATH [--skip-review]` | Batch-generate clips from approved storyboard frames |
| `/create-video sequence stitch --clips DIR --output PATH` | Assemble clips into final sequence via FFmpeg |
| `/create-video extend <clip> [--to Ns]` | Extend a clip (+7s per hop, max 148s) - **DEPRECATED in v3.8.0**, requires `--acknowledge-veo-limitations` |
| `/create-video lipsync --image FACE --audio AUDIO [--resolution 480p\|720p]` | **v3.8.1** lip-sync a face image to audio via Fabric 1.0 - pairs with `/create-audio narrate` custom voices |
| `/create-video stitch <clips...>` | Concat, trim, convert video via FFmpeg |
| `/create-video audio pipeline --video V --text "..." --music-prompt "..." [--music-source lyria\|elevenlabs]` | **v3.7.1+v3.8.3** end-to-end: parallel TTS + music (ElevenLabs default, Lyria alt), mix, swap into video |
| `/create-video audio swap --video V --audio A` | **v3.7.1** swap an audio file into a video (lossless video) |
| `/create-video cost [estimate]` | Video cost estimation |
| `/create-video status` | Check VEO API access and FFmpeg availability |
| `/create-video social <idea> --platforms <list>` | **Coming in v4.2.0** - platform-native video generation (spec catalogue shipped in v4.1.2 at `references/social-platforms.md`: 37 placements × 14 platforms with duration ranges) |

### 🎙️ Audio Commands

| Command | Description |
|---------|-------------|
| `/create-audio music --prompt "..." [--length-ms N] [--with-vocals] [--source lyria\|elevenlabs]` | **v3.8.3** music track - ElevenLabs default (3 s to 5 min), Lyria alt (supports `--negative-prompt`) |
| `/create-audio sfx --prompt "..." [--duration S] [--loop] [--influence 0-1]` | **v4.7.0** sound effect, ambience or musical element (0.5 to 30 s), optional seamless loop |
| `/create-audio narrate --text "..." [--voice ROLE]` | **v3.7.1** ElevenLabs TTS narration |
| `/create-audio mix --narration N --music M` | **v3.7.1** mix narration over music with side-chain ducking |
| `/create-audio voice design --description "..."` | **v3.7.1** generate 3 voice previews from a text description |
| `/create-audio voice promote --generated-id ID --name N --role R` | **v3.7.1** save a chosen preview as a permanent custom voice |
| `/create-audio voice clone --audio PATH --name N --role R` | **v3.7.4** Instant Voice Cloning from 30+ seconds of audio |
| `/create-audio voice list` | **v3.7.1** list saved custom voices from `~/.creators-studio/config.json` |
| `/create-audio status` | **v3.7.1** check ElevenLabs API key + ffmpeg + custom voices |

### 📝 Transcript Commands

| Command | Description |
|---------|-------------|
| `/create-transcript <file>` | **v4.3.0** Transcribe audio/video via ElevenLabs Scribe v3 with smart default formats |
| `/create-transcript <file> --formats md,srt,vtt,json` | **v4.3.0** Choose outputs (`all` for every format; JSON cache always written) |
| `/create-transcript <file> --keyterm-set dental` | **v4.4.0** Activate a named keyterm set (per-category vocab from config) on this video only |
| `/create-transcript <file> --keyterms "Medit,iTero,iDD"` | **v4.3.0** Add ad-hoc bias terms for this run (one-offs, union on top of any set) |
| `/create-transcript <file> --speakers "0=Julian,1=Dr Ahmad"` | **v4.3.0** Name diarized speakers up front |
| `/create-transcript <folder> --batch` | **v4.3.0** Transcribe every audio/video file in a folder |
| `/create-transcript rename --json X.json --speakers "0=Name,1=Name"` | **v4.3.0** Re-render formats with named speakers - no API call, no charge |
| `/create-transcript retitle --json X.json --title "..."` | **v4.5.0** Set a descriptive H1 + filename prefix (video name kept at the end) - no API call |
| `/create-transcript cost <file or folder>` | **v4.3.0** Estimate audio-minutes before running |
| `/create-transcript status` | **v4.3.0** Check ElevenLabs key + ffmpeg/ffprobe + config keyterms |
| `/create-transcript watch <file or URL> [--start T --end T] [--timestamps T1,T2]` | **v4.8.0** Watch a video: timestamped frames plus the Scribe transcript, URLs via yt-dlp; re-watching reuses the cached transcript |

## How It Works

Every generation follows the same Creative Director pipeline:

1. **Intent** - Claude reads your request and gathers the 5-Input Creative Brief (Purpose, Audience, Subject, Brand, References)
2. **Domain** - Claude selects the right creative lens (Cinema, Product, Portrait, Editorial, UI/Web, Logo, Landscape, Abstract, Infographic, Presentation)
3. **Prompt** - Claude constructs the prompt using the model's native strengths (Gemini 3.1's narrative understanding, Kling's multi_prompt shot list, ElevenLabs' audio-tag vocabulary)
4. **Generate** - Claude calls the best-in-class model for the task with the optimized parameters
5. **Deliver** - Save the asset, log the cost, offer refinement suggestions

Every reference guide (`references/prompt-engineering.md`, `references/kling-models.md`, `references/audio-pipeline.md`, etc.) is loaded on demand - Claude only reads what's relevant to the current task. The references are revised against the official model docs every time a new model version ships; that's the "AI writes for AI" loop in practice.

## The 5-Component Prompt Formula

![Prompt Formula](screenshots/reasoning-brief.webp)

Instead of sending "a cat in space" to the API, Claude constructs:

> A medium shot of a tabby cat floating weightlessly inside the cupola module of the International Space Station, paws outstretched toward a floating droplet of water, Earth visible through the circular windows behind. Soft directional light from the windows illuminates the cat's fur with a blue-white rim light, while the interior has warm amber instrument panel glow. Captured with a Canon EOS R5, 35mm f/2.0 lens, slight barrel distortion emphasizing the curved module interior. Sharp documentary clarity.

**Components used:** Subject (tabby cat, physical detail) → Action (floating, paw gesture) → Location/Context (ISS cupola, Earth visible) → Composition (medium shot, curved framing) → Style (Canon R5, directional window light + amber instruments)

## Domain Modes

![Domain Modes](screenshots/domain-modes.webp)

| Mode | Best For | Example |
|------|----------|---------|
| **Cinema** | Dramatic, storytelling | "A noir detective scene in a rain-soaked alley" |
| **Product** | E-commerce, packshots | "Photograph my handmade candle for Etsy" |
| **Portrait** | People, characters | "A cyberpunk character portrait for my game" |
| **Editorial** | Fashion, lifestyle | "A fashion shot for my brand's lookbook" |
| **UI/Web** | Icons, illustrations | "A set of onboarding illustrations" |
| **Logo** | Branding, identity | "A minimalist logo for a tech startup" |
| **Landscape** | Backgrounds, wallpapers | "A misty mountain sunrise for my desktop" |
| **Infographic** | Data, diagrams | "Visualize our Q1 sales growth" |
| **Abstract** | Generative art, textures | "Voronoi tessellation in neon gradients" |
| **Presentation (Complete)** | Finished slides with text | "Title slide with 'DIGITAL INNOVATION' headline" |
| **Presentation (Background)** | Slide backgrounds for layering | "Dark premium background for keynote deck" |

## Models

Creators Studio is model-agnostic - models are swapped in and out based on empirical bake-offs, not brand loyalty. The current roster reflects tried-and-tested winners as of v4.0.0.

| Surface | Default | Alternative | Specialist |
|---|---|---|---|
| **Image** | Nano Banana 3 ($0.05 per 2K image) | Nano Banana 2.1 · Nano Banana 2 Lite · Replicate `google/nano-banana-3` | Seedream 5 Pro and Lite on Replicate (second opinion, `--model`) |
| **Video** | Kling v3 Std ($0.02/s, 1080p) | VEO 3.1 Lite/Fast/Standard (opt-in, `--provider veo`) | DreamActor M2.0 (deferred to v4.1.x) |
| **Music** | ElevenLabs Music (won 12-0 bake-off) | Lyria 2 ($0.06/clip, supports negative-prompt) | - |
| **Voice/TTS** | ElevenLabs (custom design + cloning) | - | - |
| **Lip-sync** | - | - | VEED Fabric 1.0 ($0.15/s output, 720p max) |

## What Makes This Different

- **5-Input Creative Brief** - Gathers Purpose, Audience, Subject, Brand, References before generating
- **Domain Expertise** - Selects the right creative lens per the 11 modes above
- **5-Component Prompt Formula** - Subject + Action + Location + Composition + Style
- **Start with Intent, Refine with Specs** - Two-phase prompting with the PEEL strategy (Position, Expression, Environment, Lens)
- **Edit-First Workflow** - 90% of refinements edit the image rather than regenerating
- **Brand Style Guides** - Rich preset system with background styles, motifs, keywords, do's/don'ts, and prompt suffixes
- **Asset Registry** - Save characters, products, equipment, environments once; reuse forever across sessions
- **Presentation Mode** - Complete slides with rendered text, or clean backgrounds for layering
- **Multi-Provider Fallback** - MCP → Direct Gemini API → Replicate for maximum availability
- **Session Consistency** - Character/style maintained across multi-turn chat with progressive enhancement
- **4K Output · 14 Aspect Ratios** - Including ultra-wide 21:9 and extreme 8:1 banners

## Architecture

<details>
<summary><b>🗂 Full plugin tree</b></summary>

```
creators-studio/                       # Claude Code Plugin
├── .claude-plugin/
│   ├── plugin.json                    # Plugin manifest (also registers the image MCP server)
│   └── marketplace.json               # Marketplace catalog
├── skills/create-image/               # Image skill
│   ├── SKILL.md                       # Creative Director orchestrator (~355 lines)
│   ├── references/                    # 20 reference guides, loaded on demand
│   │   ├── prompt-engineering.md      # 5-component formula, 11 domain modes, PEEL
│   │   ├── gemini-models.md           # Model specs, resolution tables, input limits
│   │   ├── mcp-tools.md               # Image MCP server tools (generate, edit, cutout, layers, upscale, chat, describe)
│   │   ├── replicate.md               # Replicate backend API reference
│   │   ├── vectorize.md               # Raster to SVG via Recraft
│   │   ├── social-platforms.md        # 87 sizes × 16 platforms at max-quality specs (image side)
│   │   ├── brand-builder.md           # Conversational brand guide flow
│   │   ├── asset-registry.md          # Persistent asset system
│   │   ├── reverse-prompt.md          # Image → prompt extraction
│   │   ├── brand-book.md              # Brand book generator
│   │   ├── post-processing.md         # ImageMagick/FFmpeg pipelines
│   │   ├── cost-tracking.md           # Pricing table + ledger
│   │   ├── presets.md                 # Brand Style Guide schema (17 fields)
│   │   ├── content-pipeline.md        # Multi-modal output orchestration
│   │   ├── analytics.md               # Analytics dashboard
│   │   ├── deck-builder.md            # Deck assembly + brand styling
│   │   ├── ab-testing.md              # A/B variation styles
│   │   ├── session-history.md         # Session tracking + gallery export
│   │   ├── multi-format.md            # PNG/WebP/JPEG multi-size conversion
│   │   └── setup.md                   # Guided API key configuration
│   ├── presets/                       # 12 example brand guide JSONs
│   └── scripts/                       # stdlib-only Python scripts (no pip deps), incl. mcp_server.py
├── skills/create-video/               # Video skill
│   ├── SKILL.md                       # Video Creative Director orchestrator (~295 lines)
│   ├── scripts/
│   │   ├── video_generate.py          # Async video API with --backend/--provider routing
│   │   ├── _vertex_backend.py         # Vertex AI helper (being retired in v4.2.1)
│   │   ├── video_sequence.py          # Multi-shot pipeline + review gate
│   │   ├── video_lipsync.py           # Fabric 1.0 standalone runner
│   │   ├── video_extend.py            # DEPRECATED in v3.8.0 (hard-gated)
│   │   ├── audio_pipeline.py          # TTS + music + mix + swap
│   │   └── video_stitch.py            # FFmpeg concat/trim/convert
│   └── references/                    # 9 video reference guides
│       ├── kling-models.md            # Kling v3 Std default, Seedance verdict
│       ├── lipsync.md                 # Fabric 1.0 2-step workflow
│       ├── veo-models.md              # VEO backup specs + Vertex constraints
│       ├── video-prompt-engineering.md
│       ├── video-domain-modes.md      # 6 video domain modes + shot types
│       ├── video-sequences.md         # Multi-shot production
│       ├── audio-pipeline.md          # Full audio architecture
│       ├── image-to-video.md          # Animate-a-still
│       └── social-platforms.md        # v4.1.2: 37 video placements × 14 platforms with duration ranges
├── skills/create-audio/               # v4.7.0 Audio skill (music, sound effects, narration, voices)
│   └── SKILL.md                       # Audio Creative Director; calls create-video/scripts/audio_pipeline.py
├── skills/create-transcript/          # v4.3.0 Transcript skill (speech-to-text)
│   ├── SKILL.md                       # Transcript Creative Director orchestrator
│   ├── scripts/
│   │   ├── transcribe.py              # Scribe CLI: prep, upload, cache, render, rename, cost, status
│   │   ├── formats.py                 # Pure renderers: JSON → md/srt/vtt/chapters/txt
│   │   └── watch.py                   # v4.8.0 watch: yt-dlp download, scene/uniform frames, report
│   └── references/
│       ├── scribe-models.md           # Scribe roster, endpoint, constraints, billing
│       ├── transcript-formats.md      # The 5 formats, timecodes, turn vs cue grouping
│       └── keyterms.md                # Keyterm prompting + recommended standing list
├── scripts/                           # v4.2.0+ shared provider abstraction (plugin-root)
│   ├── backends/
│   │   ├── _base.py                   # ProviderBackend ABC + canonical types
│   │   ├── _canonical.py              # Image normalizer + constraint validator
│   │   └── _replicate.py              # Replicate backend (Kling, Fabric, Recraft)
│   ├── registry/
│   │   ├── models.json                # Canonical model registry
│   │   └── registry.py                # Typed loader + query API
│   └── routing.py                     # Two-stage model + provider resolution
├── references/                        # v4.2.0+ shared provider/model reference catalog
│   ├── providers/                     # One per provider (auth, polling, pricing, quirks)
│   │   ├── replicate.md
│   │   └── gemini-direct.md           # (placeholder; backend refactor deferred)
│   └── models/                        # One per canonical model (capabilities, constraints, prompt notes)
│       ├── kling-v3.md, kling-v3-omni.md
│       ├── nano-banana-2.md, nano-banana-2.1.md, nano-banana-3.md
│       ├── seedream-5-lite.md, seedream-5-pro.md
│       ├── fabric-1.0.md, dreamactor-m2.0.md
│       ├── recraft-vectorize.md
│       └── veo-3.1.md                 # (placeholder; content lands in v4.2.1)
├── tests/                             # v4.2.0+ stdlib unittest suite, zero pip deps
│   ├── fixtures/                      # Frozen sample provider responses
│   └── test_*.py                      # 313 tests across 18 modules
└── agents/
    ├── brief-constructor.md           # Image prompt subagent
    └── video-brief-constructor.md     # Video prompt subagent
```

</details>

## Release History

<details open>
<summary><b>🎬 v4.13.0 (current) - Video settings that reach the model · 2027-01-01</b></summary>

Your first frame, last frame and resolution now reach Google VEO, so the clip starts from your picture at the size you asked for. You can also make a clip without sound for less, name the file yourself, and put up to six shots in one Kling clip.

</details>

<details>
<summary><b>🧩 v4.12.0 and v4.12.1 - Nano Banana 3, transparency, layers and 8K · 2026-12-09</b></summary>

Nano Banana 3 gives you real transparent PNGs, one-command cutouts, layer splits, upscaling, editable SVG, 8K and exact pixel sizes, at the same price as before. In a blind test it beat Seedream 5 on 7 of 10 comparisons, so Seedream stays on hand as a second opinion.

</details>

<details>
<summary><b>🔧 v4.11.1 - Image server fix for plugin developers · 2026-12-07</b></summary>

Opening Claude Code inside the creators-studio repo no longer starts a broken second copy of the image server. Installed users see no change.

</details>

<details>
<summary><b>🍌 v4.11.0 - Nano Banana 2.1 image model · 2026-12-07</b></summary>

Images now come from Google's Nano Banana 2.1, which renders text more cleanly, keeps characters consistent across edits, and costs about half as much per image as Nano Banana 2. The plugin now ships its own image server, so no third-party package can pin you to a model Google has retired, and multi-turn chat sessions keep your character on model.

</details>

<details>
<summary><b>🎙️ v4.10.0 - Eleven v4 narration and Scribe v3 transcripts · 2026-12-07</b></summary>

Narration and transcripts now run on ElevenLabs' newest voice and speech-to-text models, at the same price. That means ElevenLabs' most expressive voice model and transcripts with fewer errors, with the previous models still one flag away.

</details>

<details>
<summary><b>🔄 v4.9.0 - Newest ElevenLabs music and sound-effect models · 2026-12-07</b></summary>

Music beds and sound effects now use ElevenLabs' newest models, Music v2.5 and SFX v3, before the old ones stop working in early 2027. When ElevenLabs ships the next model, switching to it is a one-line config edit, not a plugin update.

</details>

<details>
<summary><b>👀 v4.8.0 - Watch any video with /create-transcript · 2026-10-15</b></summary>

Ask Claude to watch a video file or a YouTube, Instagram or TikTok link and it sees the frames and reads an accurate Scribe transcript, lined up by time. Scene-aware frame picking covers the whole video, `--start`/`--end` zooms in, and asking a follow-up question on the same video costs nothing because the download and transcript are reused.

</details>

<details>
<summary><b>🎙️ v4.7.0 - /create-audio with sound effects · 2026-10-15</b></summary>

Make audio on its own, no video needed. The new `/create-audio` skill brings music, narration, mixing and voice design together in one place, and adds ElevenLabs sound effects: whooshes, impacts, Foley, drum loops and seamless ambience loops up to 30 seconds, from a plain-English prompt.

</details>

<details>
<summary><b>🏷️ v4.5.0 - Descriptive transcript titles · 2026-07-23</b></summary>

Transcripts now get a meaningful title, not just the video filename. `retitle --json <cache> --title "..."` sets the markdown H1 and prefixes every output filename with `<title> - `, keeping the video name at the end for search (e.g. `Design Videos in Reverse - Video by adley - 1280p.md`). No API call - it re-renders from cache. The skill derives and applies a title on every transcription.

</details>

<details>
<summary><b>🏷️ v4.4.0 - Keyterm sets for /create-transcript · 2026-07-23</b></summary>

Curate named keyterm vocabularies in config (e.g. `dental`, `agency`) and activate one per video with `--keyterm-set dental`, so brand-name bias (and its cost) applies only to the videos that need it instead of every transcription. Ad-hoc `--keyterms` still stacks on top for one-offs. Backwards-compatible with existing configs.

</details>

<details>
<summary><b>📝 v4.3.0 - /create-transcript speech-to-text · 2026-07-23</b></summary>

Transcribe audio or video into speaker-labelled markdown, subtitles (SRT/VTT), YouTube chapters, and plaintext with ElevenLabs Scribe v2 - the plugin's first ingest capability. Diarization separates each speaker, keyterm prompting fixes brand-name spelling, and every format re-renders from a single cached API call, so renaming a speaker or adding a format never re-transcribes. New `/create-transcript` skill; reuses your existing ElevenLabs key.

</details>

<details>
<summary><b>🏷️ v4.2.2 - Config dir rename `~/.banana/` → `~/.creators-studio/` · 2026-04-27</b></summary>

The user state directory finally matches the plugin name. **Auto-migrates safely**: copies `~/.banana/` to `~/.creators-studio/` on first run, preserving the old directory indefinitely so older plugins keep working and you have a fallback. API keys, custom voices, presets, cost ledger, and history all move automatically. Run `python3 skills/create-image/scripts/validate_setup.py --check-migration` to inspect state. Plus PixVerse V6 runtime backend (PR #6) if it's merged into the release zip.

</details>

<details>
<summary><b>🎵 v4.2.1 - Vertex Retirement + Lyria 3 Upgrade · 2026-04-24</b></summary>

Sub-project B of the provider-agnostic roadmap. Deleted `_vertex_backend.py` (958 lines). VEO 3.1 (all three tiers) and Lyria family now route through Replicate. Lyria upgraded from Lyria 2 → Lyria 3 Clip as within-Lyria default (30% cheaper, new image-input capability). Lyria 2 still available for `negative_prompt` via `--lyria-version 2`. Lyria 3 Pro registered for full-song generation with structure tags, auto-selected when prompt contains `[Verse]`/`[Chorus]`/timestamp markers (gated by `--confirm-upgrade` to prevent 2x cost surprises). Bonus: Kling v3 pricing corrected - VEO Lite turns out to be ~4× cheaper than Kling at 1080p with audio, inverting the v3.8.0 cost narrative.

</details>

<details>
<summary><b>🔌 v4.2.0 - Provider-Agnostic Architecture · 2026-04-23</b></summary>

The plugin is now marketplace-neutral. Bring your own API key for Replicate today; the architecture is ready for Kie.ai, Hugging Face Inference Providers, fal.ai, or any future marketplace to ship as a **one-file addition**. New `scripts/backends/` abstraction, canonical task schema, model registry, and two-stage routing - all tested (74 tests) with zero behavior change for existing commands. Python floor lifted 3.6 → 3.12.

</details>

<details>
<summary><b>📜 v4.0.0 - Rebrand to Creators Studio · 2026-04-17</b></summary>

Full rebrand from `nano-banana-studio` to **Creators Studio** - *Imagine · Direct · Generate. Creative Engine for Claude Code.* The old name anchored the plugin to a single Google model at a moment when Kling, ElevenLabs Music, and Fabric had already become best-in-class for their respective surfaces; the new identity is model-agnostic so future swaps don't require a rebrand. Commands change to `/create-image` and `/create-video`. Your `~/.banana/` config, API keys, custom voices, and presets carry forward unchanged - zero config loss on upgrade.

</details>

<details>
<summary><b>📦 v3.8.4 - Replicate Cost Tracking + Strip-List Config · 2026-04-16</b></summary>

Replicate video costs now land in your cost ledger. Kling ($0.02/s), DreamActor ($0.05/s), and Fabric ($0.15/s) pricing is registered in `cost_tracker.py`, and every successful `/create-video generate` or `/create-video lipsync` run auto-logs. Also: extend the named-creator strip-list via `named_creator_triggers` in `~/.banana/config.json`, and wrapper phrases (*"in the style of"*, *"inspired by"*) are cleaned up after the creator name is removed.

</details>

<details>
<summary><b>🎵 v3.8.3 - ElevenLabs Music as Default Provider · 2026-04-16</b></summary>

A 12-genre blind A/B bake-off found ElevenLabs Music decisively outperforms Lyria 2 across every genre tested. ElevenLabs is now the default `--music-source`; Lyria remains available via `--music-source lyria` for its unique `negative_prompt` feature.

</details>

<details>
<summary><b>🎬 v3.8.2 - Character Consistency via start_image · 2026-04-16</b></summary>

Kling's `start_image` feature serves as a character identity lock for multi-clip brand work: generate a reference image once, then pass it as `--first-frame` on every Kling call with a character-matching prompt - and the character persists across separate generations at full 1080p. DreamActor M2.0 deferred to v4.1.x for real-footage-to-avatar workflows.

</details>

<details>
<summary><b>🎤 v3.8.1 - Fabric Lip-Sync + Defensive Hardening · 2026-04-15</b></summary>

New `/create-video lipsync` command pairs any face image with any audio file (including custom-designed ElevenLabs voices from `/create-video audio narrate`) via VEED Fabric 1.0. Also includes Cloudflare User-Agent hardening on the image-gen Replicate path, `_vertex_backend smoke-test` subcommand, and the Seedance 2.0 retest verdict: **permanently rejected** (E005 filter triggers on every human subject tested).

</details>

<details>
<summary><b>🎥 v3.8.0 - Kling v3 as Default Video Model · 2026-04-15</b></summary>

v3.8.0 switches the default video model from VEO 3.1 to Kling v3 Std (via Replicate) after a 15-shot-type head-to-head bake-off. Kling wins 8 of 15 playback-verified shot types (VEO 0), is 7.5× cheaper per 8s clip, natively supports 1:1 Instagram-square aspect ratio, and produces coherent 30-second narratives where VEO's extended workflow produces glitches. VEO remains available as an opt-in backup via `--provider veo`.

</details>

<details>
<summary><b>📚 Older releases (v1.4.2 → v3.7.4)</b></summary>

### Audio & Video era (v3.x)

**v3.7.4** - Audio polish bundle: real stereo narration mix, Instant Voice Cloning, auto-measured per-voice WPM, multi-call Lyria with FFmpeg crossfade, shared client-side creator stripping across Lyria + ElevenLabs Music.

**v3.7.3** - Prompt-engineering reference refreshed against Google's official Gemini 3.1 Flash Image guide. Leads with *"describe the scene, don't just list keywords"*.

**v3.7.2** - Google Lyria 2 made the (then-)default music source after 5-way bake-off (Lyria > ElevenLabs > MusicGen > MiniMax > Stable Audio). Script renamed `elevenlabs_audio.py` → `audio_pipeline.py`.

**v3.7.1** - ElevenLabs Audio Replacement Pipeline + Custom Voice Design. One command replaces the entire audio bed on stitched VEO sequences. Design a voice from plain-English description, save under a semantic role name.

**v3.6.3** - Review Gate Enforcement + Smarter Plans. Mandatory review gate before any video generation call, catching the expensive failure mode of generating a $12 clip against a silently-regenerated frame.

**v3.6.2** - Sequence Production Polish from the first real shoot: review subcommand, `use_veo_interpolation` per-shot flag, partial storyboard regeneration via `--shots 1,3-5`.

**v3.6.1** - First+last frame interpolation + reference images on Vertex.

**v3.6.0** - Vertex AI Backend. A new backend using bound-to-service-account API-key auth (no OAuth, no service account JSON, no `gcloud`) unlocks VEO 3.1 Lite at $0.05/sec, image-to-video via `--first-frame`, Scene Extension v2, and GA `-001` model IDs.

**v3.5.0** - VEO 3.1 Model Variants & Draft Workflow. Lite/Fast/Standard tiers, `--quality-tier` flag, model routing infrastructure, corrected VEO pricing.

**v3.4.x → v3.0.0** - Video skill launch: VEO 3.1 text-to-video, image-to-video, first/last frame, multi-shot sequences, extension + stitching toolkit, domain modes + audio prompting, cross-skill integration with image generation.

### Image expansion era (v2.x)

**v2.7.0** - Multi-Modal Content Pipeline. Single idea → hero image + social pack + email header + format pack + video clip.

**v2.6.0** - Analytics Dashboard (HTML with SVG charts).

**v2.5.0** - Deck Builder (.pptx with brand styling, 3 layouts).

**v2.4.0** - Smart A/B Testing with preference tracking.

**v2.3.0** - Session History with gallery export.

**v2.2.0** - Multi-format output (PNG/WebP/JPEG at 4K/2K/1K/512).

**v2.0.0** - Visual Brand Book Generator (markdown + pptx + html).

**v1.9.0** - Reverse Prompt Engineering.

**v1.8.0** - Asset Registry - persistent characters/products/objects.

**v1.7.0** - Social Media Generation (46 platforms) + Brand Guide Builder + 12 example presets.

**v1.6.0** - Slide Deck Pipeline.

**v1.5.0** - Presentation Mode + Brand Style Guides + logo exclusion rule.

### Origin (v1.4.2)

**v1.4.2** - Original fork: Replicate backend, 5-Input Creative Brief, PEEL strategy, Edit-First principle, Three Prompt Variations (Literal/Creative/Premium), Progressive Enhancement, expanded character consistency, multilingual support, resolution pixel tables. Forked from [AgriciDaniel/banana-claude](https://github.com/AgriciDaniel/banana-claude) at v1.4.1.

</details>

See [CHANGELOG.md](CHANGELOG.md) for the full release notes including technical details, research findings, and cost-breakdown tables.

## Requirements

**Required for all workflows:**
- [Claude Code](https://claude.ai/claude-code)
- [Git](https://git-scm.com/)
- [Python 3.6+](https://www.python.org/) - system Python is fine; all plugin scripts use `urllib.request` with zero pip dependencies
- Google AI API key - [get one here](https://aistudio.google.com/apikey). Image generation needs billing enabled, because the current Nano Banana models have no free tier

**Optional command-line tools - each unlocks specific features:**

| Tool | Install (macOS) | Unlocks |
|---|---|---|
| [ImageMagick](https://imagemagick.org/) | `brew install imagemagick` | `/create-image social` exact-dimension crop · green-screen transparency · post-processing pipelines |
| [FFmpeg](https://ffmpeg.org/) | `brew install ffmpeg` | `/create-video audio pipeline` · `stitch` · `lipsync` audio mixing · video concat/trim/convert |
| [cwebp](https://developers.google.com/speed/webp) | `brew install webp` | Efficient WebP encoding path for `/create-image formats` (fallback when ImageMagick is missing) |

Run `/create-image status` to see which of these are installed on your machine.

**Optional API credentials - each activates specific model providers:**

| Credential | Configure via | Activates |
|---|---|---|
| Replicate API token | `/create-image setup replicate` | Kling v3 video, Fabric lipsync, Recraft vectorize, Gemini-via-Replicate fallback |
| ElevenLabs API key | `/create-audio status` | `/create-audio` music, sound effects, narration, voice design + cloning; `/create-video audio` pipeline; `/create-transcript` |
| Vertex AI key | Manual `~/.creators-studio/config.json` edit | VEO 3.1 video backup, Lyria 2 music |

## Uninstall

```bash
rm -rf ~/creators-studio
rm -rf ~/.creators-studio              # removes API keys, custom voices, presets, cost ledger
rm -rf ~/.banana                       # legacy directory (pre-v4.2.2; only present after upgrades)
```

If you used a version before v4.11.0, also remove the old image server: `claude mcp remove nanobanana-mcp`.

## License

MIT - see [LICENSE](LICENSE).
