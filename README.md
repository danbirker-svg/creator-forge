# Creator Forge 🔨

**Workflow glue CLI for Bitcoin/AI creators. Stop manually chaining tools. Forge pipelines.**

Pre-built templates that connect the tools creators already use — yt-dlp → ClipCraft → xurl → Telegram. One command instead of four.

## Why

> "Too many manual updates. Too many unclear handoffs. Too many disconnected tools."

Creators spend 80% of their time on the glue between tools, not the creative work. `forge` codifies proven pipelines into single commands.

## Features

- **🎬 `forge clip`** — Download video → transcribe → find viral moments → extract clips with captions
- **🐦 `forge engage`** — Discover X accounts → fetch tweets → generate reply drafts
- **🔍 `forge scan`** — Scan X for pain points → identify what to build next
- **📝 `forge repurpose`** — YouTube transcript → tweet thread, blog outline, newsletter
- **🩺 `forge doctor`** — Check which tools are installed
- **🎤 `forge templates`** — Voice templates for authentic engagement (educator, challenge, question, agree)

## Installation

```bash
pip install git+https://github.com/danbirker-svg/creator-forge.git

# Or clone
git clone https://github.com/danbirker-svg/creator-forge.git
cd creator-forge
pip install -e .
```

## Quick Start

```bash
# See what's available
forge list

# Check your tool setup
forge doctor

# Initialize config
forge init
```

### Clip a video

```bash
forge clip https://youtube.com/watch?v=abc123 --count 5 --style tiktok
```

### Engage in a niche

```bash
forge engage "Bitcoin educator" --style educator
```

### Scan for problems

```bash
forge scan "Bitcoin creator"
```

### Repurpose content

```bash
forge repurpose https://youtube.com/watch?v=abc123 --format all
```

## Pipeline Catalog

| Pipeline | Command | Tools Needed |
|----------|---------|-------------|
| Video → Clips | `forge clip` | yt-dlp, clipcraft |
| X Engagement | `forge engage` | xurl |
| Problem Scan | `forge scan` | xurl |
| Content Repurpose | `forge repurpose` | yt-dlp |

## Voice Templates

Used with `forge engage --style <template>`:

| Template | Tone | Best For |
|----------|------|----------|
| `educator` | Warm, accessible, non-jargony | Default — building trust |
| `challenge` | Respectful skepticism | Standing out in replies |
| `question` | Genuine curiosity | Driving engagement |
| `agree` | Collaborative, generous | Building relationships |

## Tool Requirements

| Tool | Install | Used By |
|------|---------|---------|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | `uv tool install yt-dlp` | clip, repurpose |
| [ClipCraft](https://github.com/danbirker-svg/clipcraft) | `pip install clipcraft` | clip |
| [xurl](https://github.com/xdevplatform/xurl) | `curl ... | bash` | engage, scan |

## Configuration

`~/.creatorforge/config.toml`:

```toml
[openrouter]
api_key = "sk-or-v1-..."    # For ClipCraft LLM analysis

[preferences]
clip_count = 5
caption_style = "tiktok"
voice = "educator"
```

## Philosophy

**Tools don't create consistency — pipelines do.**

The best creators don't have better tools. They have better workflows. Creator Forge makes systematic creation the default, not the exception.

Each pipeline is:
- **Documented** — every step explained, with tips
- **Composable** — pipelines chain together: `forge clip <url> && forge repurpose <url>`
- **Discoverable** — `forge list` shows everything available
- **Extensible** — add your own pipelines by contributing to `pipelines.py`

## Development

```bash
git clone https://github.com/danbirker-svg/creator-forge.git
cd creator-forge
pip install -e ".[dev]"
pytest              # 22 tests
```

## License

MIT — see [LICENSE](LICENSE)
