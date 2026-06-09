"""Pipeline definitions and orchestration for Creator Forge.

Each pipeline is a named, documented sequence of steps that chain
external creator tools together. Pipelines are discoverable via
`forge list` and runnable via `forge <pipeline>`.
"""

from dataclasses import dataclass, field
from typing import Callable, Any


@dataclass
class PipelineStep:
    """A single step in a pipeline."""
    name: str
    description: str
    tool: str  # Tool required (yt-dlp, clipcraft, xurl, etc.)
    command_template: str  # Template string, {url} style placeholders


@dataclass
class Pipeline:
    """A complete pipeline definition."""
    id: str
    name: str
    description: str
    category: str  # video, social, research, content
    steps: list[PipelineStep] = field(default_factory=list)
    required_tools: list[str] = field(default_factory=list)
    tips: list[str] = field(default_factory=list)


# ── Pipeline Catalog ────────────────────────────────────────────────

PIPELINES: list[Pipeline] = [
    Pipeline(
        id="clip",
        name="Video → Clips",
        description="Download a YouTube video and generate short-form clips with captions",
        category="video",
        required_tools=["yt-dlp", "clipcraft"],
        steps=[
            PipelineStep(
                name="download",
                description="Download video from YouTube",
                tool="yt-dlp",
                command_template=(
                    'yt-dlp -o "~/clips/raw/%(uploader)s - %(title)s.%(ext)s" '
                    '-f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" '
                    '--merge-output-format mp4 "{url}"'
                ),
            ),
            PipelineStep(
                name="transcribe",
                description="Transcribe video with local Whisper (free)",
                tool="clipcraft",
                command_template='clipcraft transcribe "{video}"',
            ),
            PipelineStep(
                name="find",
                description="Find viral moments with LLM analysis",
                tool="clipcraft",
                command_template='clipcraft find "{video}" -n 5',
            ),
            PipelineStep(
                name="extract",
                description="Extract clips with TikTok-style burned captions",
                tool="clipcraft",
                command_template=(
                    'clipcraft extract "{video}" '
                    '-c "{video_stem}_clips.json" '
                    '-t "{video_stem}_transcript.json" '
                    "--style tiktok -o ~/clips/output/"
                ),
            ),
        ],
        tips=[
            "Run in ~/clips/raw/ directory for clean paths",
            "Use step-by-step: transcribe → find → extract (not `clipcraft full`)",
            "Set OPENROUTER_API_KEY for LLM analysis step",
            "Transcription is free (local Whisper); analysis costs ~$0.05/video",
        ],
    ),
    Pipeline(
        id="engage",
        name="X Engagement",
        description="Discover accounts and generate reply drafts for your niche",
        category="social",
        required_tools=["xurl"],
        steps=[
            PipelineStep(
                name="discover",
                description="Search X for accounts in your niche",
                tool="xurl",
                command_template='xurl search "{niche}" -n 15',
            ),
            PipelineStep(
                name="fetch",
                description="Fetch recent tweets from target accounts",
                tool="xurl",
                command_template='xurl search "from:{username}" -n 5',
            ),
            PipelineStep(
                name="draft",
                description="Generate reply drafts (agreement + challenge style)",
                tool="forge",
                command_template="(Reply drafts generated from fetched tweets)",
            ),
        ],
        tips=[
            "Focus on mid-tier accounts (2k-10k followers) for better response rates",
            "Agreement style: validate + add unique insight",
            "Challenge style: thoughtful pushback, curious not hostile",
            "Space replies 2-5 minutes apart to look natural",
        ],
    ),
    Pipeline(
        id="scan",
        name="Problem Scan",
        description="Scan X for pain points in your niche — find what to build next",
        category="research",
        required_tools=["xurl"],
        steps=[
            PipelineStep(
                name="search_frustration",
                description="Search for frustration signals",
                tool="xurl",
                command_template='xurl search "{niche} frustrating OR annoying OR wish someone would" -n 15',
            ),
            PipelineStep(
                name="search_needs",
                description="Search for unmet needs",
                tool="xurl",
                command_template='xurl search "{niche} need a tool OR looking for OR someone should build" -n 15',
            ),
            PipelineStep(
                name="analyze",
                description="Analyze results — identify top 3 problems by frequency × pain × buildability",
                tool="forge",
                command_template="(LLM analysis of search results → top 3 pain points with build recommendations)",
            ),
        ],
        tips=[
            "Run 5+ different search queries for broader coverage",
            "Skip complaints about things that can't be solved with software",
            "Focus on actionable, buildable problems",
            "Look for repeated questions — they signal unmet demand",
        ],
    ),
    Pipeline(
        id="repurpose",
        name="Content Repurpose",
        description="Turn a YouTube video into multiple content formats",
        category="content",
        required_tools=["yt-dlp"],
        steps=[
            PipelineStep(
                name="download",
                description="Download video and extract transcript",
                tool="yt-dlp",
                command_template=(
                    'yt-dlp --write-auto-subs --sub-lang en --convert-subs srt '
                    '--skip-download -o "~/clips/transcripts/%(title)s" "{url}"'
                ),
            ),
            PipelineStep(
                name="tweet_thread",
                description="Extract key points → tweet thread",
                tool="forge",
                command_template="(Extract 5-7 key insights → formatted as tweet thread)",
            ),
            PipelineStep(
                name="blog_outline",
                description="Create blog post outline from transcript",
                tool="forge",
                command_template="(Structure transcript → H2/H3 outline with key quotes)",
            ),
            PipelineStep(
                name="newsletter",
                description="Condense into newsletter format",
                tool="forge",
                command_template="(3 key takeaways + 1 contrarian angle → newsletter)",
            ),
        ],
        tips=[
            "Best for interview/podcast content with clear segments",
            "Tweet thread: one insight per tweet, hook first",
            "Blog: use the speaker's own quotes as section anchors",
            "Newsletter: add your own commentary, don't just summarize",
        ],
    ),
]


def get_pipeline(pipeline_id: str) -> Pipeline | None:
    """Get a pipeline by ID."""
    for p in PIPELINES:
        if p.id == pipeline_id:
            return p
    return None


def list_pipelines() -> list[Pipeline]:
    """Return all available pipelines."""
    return PIPELINES


def check_tool(tool_name: str) -> bool:
    """Check if a tool is available on the system."""
    import shutil
    return shutil.which(tool_name) is not None


def doctor() -> dict[str, bool]:
    """Run a system check — which tools are available?"""
    all_tools = set()
    for p in PIPELINES:
        all_tools.update(p.required_tools)

    results = {}
    for tool in sorted(all_tools):
        results[tool] = check_tool(tool)
    return results
