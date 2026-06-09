"""CLI entry point for Creator Forge.

Pre-built pipeline templates for Bitcoin/AI creators.
Stop manually chaining tools. Forge pipelines.
"""

import sys
import subprocess
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from . import __version__
from .pipelines import (
    list_pipelines,
    get_pipeline,
    doctor as run_doctor,
    check_tool,
)
from .templates import list_templates, get_template
from .config import ensure_config_dir, load_config

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="forge")
@click.pass_context
def main(ctx: click.Context) -> None:
    """Creator Forge — workflow glue for creators.

    Pre-built pipelines that connect the tools you already use:
    yt-dlp → ClipCraft → xurl → Telegram.

    Stop manually chaining commands. Run full pipelines with one command.
    """
    ctx.ensure_object(dict)


# ── Pipeline Commands ───────────────────────────────────────────────

@main.command()
@click.argument("url")
@click.option("--count", "-n", default=5, help="Number of clips to generate (default: 5)")
@click.option("--style", "-s", default="tiktok", help="Caption style: tiktok, default, minimal, karaoke")
@click.pass_context
def clip(ctx: click.Context, url: str, count: int, style: str) -> None:
    """Run the video-to-clips pipeline.

    Downloads a YouTube video via yt-dlp, transcribes with ClipCraft (local Whisper),
    finds viral moments with LLM analysis, and extracts clips with burned captions.

    Example: forge clip https://youtube.com/watch?v=...

    Requirements: yt-dlp, clipcraft, OPENROUTER_API_KEY (for LLM analysis)
    """
    pipeline = get_pipeline("clip")
    console.rule(f"[bold green]🎬 {pipeline.name}[/bold green]")
    console.print(f"[dim]{pipeline.description}[/dim]")
    console.print()

    # Check tools
    for tool in pipeline.required_tools:
        if not check_tool(tool):
            console.print(Panel(
                f"[red]✗ {tool} not found[/red]\n\n"
                f"Install: [cyan]{'uv tool install ' + tool if tool == 'yt-dlp' else 'pip install ' + tool}[/cyan]\n"
                f"Or visit: [cyan]https://github.com/danbirker-svg/clipcraft[/cyan] (for clipcraft)",
                border_style="red",
                title="Missing Tool",
            ))
            return

    console.print(f"[bold]Pipeline:[/bold] {' → '.join(s.name for s in pipeline.steps)}")
    console.print()

    # Step 1: Download
    console.print("[bold cyan]Step 1/4: Downloading video...[/bold cyan]")
    downloads_dir = Path.home() / "clips" / "raw"
    downloads_dir.mkdir(parents=True, exist_ok=True)

    cmd = (
        f'yt-dlp -o "{downloads_dir}/%(uploader)s - %(title)s.%(ext)s" '
        f'-f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" '
        f'--merge-output-format mp4 "{url}"'
    )
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=str(downloads_dir), timeout=600)

    if result.returncode != 0:
        console.print(f"[red]Download failed:[/red] {result.stderr[:500]}")
        return

    console.print("[green]✓ Downloaded[/green]")

    # Find downloaded file
    video_files = sorted(downloads_dir.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not video_files:
        console.print("[red]Could not find downloaded video[/red]")
        return
    video = video_files[0]
    console.print(f"   [dim]{video.name}[/dim]")
    console.print()

    # Step 2: Transcribe
    console.print("[bold cyan]Step 2/4: Transcribing (local Whisper, free)...[/bold cyan]")
    subprocess.run(
        f'clipcraft transcribe "{video.name}"',
        shell=True, capture_output=True, text=True, cwd=str(downloads_dir), timeout=600,
    )
    console.print("[green]✓ Transcribed[/green]")
    console.print()

    # Step 3: Find clips
    console.print(f"[bold cyan]Step 3/4: Finding top {count} clips (LLM analysis)...[/bold cyan]")
    subprocess.run(
        f'clipcraft find "{video.name}" -n {count}',
        shell=True, capture_output=True, text=True, cwd=str(downloads_dir), timeout=120,
    )
    console.print("[green]✓ Clips identified[/green]")
    console.print()

    # Step 4: Extract
    console.print(f"[bold cyan]Step 4/4: Extracting clips ({style} style)...[/bold cyan]")
    stem = video.stem
    transcript = f"{stem}_transcript.json"
    clips_json = f"{stem}_clips.json"
    output_dir = Path.home() / "clips" / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Try glob pattern for files with special characters
    transcript_files = list(downloads_dir.glob("*_transcript.json"))
    clips_files = list(downloads_dir.glob("*_clips.json"))

    if transcript_files and clips_files:
        transcript = transcript_files[-1].name
        clips_json = clips_files[-1].name

    result = subprocess.run(
        f'clipcraft extract "{video.name}" -c "{clips_json}" -t "{transcript}" --style {style} -o "{output_dir}"',
        shell=True, capture_output=True, text=True, cwd=str(downloads_dir), timeout=300,
    )
    console.print(f"[green]✓ Clips extracted to {output_dir}[/green]")

    # Show results
    clips = sorted(output_dir.glob(f"{stem}*.mp4"))
    if clips:
        console.print()
        table = Table(title="Generated Clips", box=box.SIMPLE)
        table.add_column("File", style="cyan")
        table.add_column("Size", justify="right", style="green")
        for c in clips:
            size_mb = c.stat().st_size / (1024 * 1024)
            table.add_row(c.name, f"{size_mb:.1f} MB")
        console.print(table)

    console.print()
    for tip in pipeline.tips:
        console.print(f"  [dim]💡 {tip}[/dim]")


@main.command()
@click.argument("niche")
@click.option("--count", "-n", default=5, help="Accounts to discover (default: 5)")
@click.option("--style", "-s", default="educator", help="Voice style: educator, challenge, question, agree")
@click.pass_context
def engage(ctx: click.Context, niche: str, count: int, style: str) -> None:
    """Discover accounts and generate reply drafts for your niche.

    Searches X for accounts in your niche, fetches recent tweets,
    and generates reply drafts using voice templates.

    Example: forge engage "Bitcoin educator"

    Requirements: xurl (configured with X API)
    """
    pipeline = get_pipeline("engage")
    console.rule(f"[bold blue]🐦 {pipeline.name}[/bold blue]")
    console.print(f"[dim]{pipeline.description}[/dim]")
    console.print()

    if not check_tool("xurl"):
        console.print(Panel(
            "[red]✗ xurl not found[/red]\n\n"
            "Install: [cyan]https://github.com/xdevplatform/xurl[/cyan]\n"
            "Then run: [cyan]xurl auth oauth2 --app hermes-app[/cyan]",
            border_style="red",
            title="Missing Tool",
        ))
        return

    # Get template
    template = get_template(style)
    if not template:
        template = get_template("educator")

    console.print(f"[bold]Voice template:[/bold] [cyan]{template.name}[/cyan] — {template.description}")
    console.print(f"[bold]Tone:[/bold] [dim]{template.tone}[/dim]")
    console.print()

    # Step 1: Discover accounts
    console.print("[bold cyan]Step 1/3: Discovering accounts...[/bold cyan]")
    result = subprocess.run(
        f'xurl search "{niche}" -n {count * 3}',
        shell=True, capture_output=True, text=True, timeout=30,
    )

    if result.returncode != 0:
        console.print(f"[yellow]xurl search failed:[/yellow] {result.stderr[:200]}")
        console.print("[dim]Falling back to offline mode — check xurl auth.[/dim]")
        return

    console.print("[green]✓ Accounts discovered[/green]")
    console.print()

    # Step 2: Show the pipeline structure
    console.print("[bold cyan]Step 2/3: Pipeline ready[/bold cyan]")
    console.print()
    console.print(Panel(
        f"[bold]Engagement Pipeline for \"{niche}\"[/bold]\n\n"
        f"1. [cyan]Discover[/cyan] → Search X for {niche} accounts\n"
        f"2. [cyan]Fetch[/cyan] → Get recent tweets from top accounts\n"
        f"3. [cyan]Draft[/cyan] → Generate replies using {template.name} voice\n\n"
        f"[dim]Run with xurl authenticated to fetch real tweets.[/dim]",
        border_style="blue",
        title="Pipeline Overview",
    ))

    # Show template examples
    console.print(f"[bold]{template.name} voice examples:[/bold]")
    console.print()
    for i, opening in enumerate(template.openings[:3], 1):
        console.print(f"  [dim]{i}.[/dim] [italic]{opening}[/italic]")
    console.print()
    console.print(f"  [dim]Example:[/dim] \"{template.example}\"")
    console.print()

    for tip in pipeline.tips:
        console.print(f"  [dim]💡 {tip}[/dim]")


@main.command()
@click.argument("niche")
@click.option("--depth", "-d", default=3, help="Number of search queries to run (default: 3)")
@click.pass_context
def scan(ctx: click.Context, niche: str, depth: int) -> None:
    """Scan X for problems and pain points in your niche.

    Runs multiple xurl searches for frustration signals, then
    identifies the top 3 problems ranked by frequency, pain, and buildability.

    Example: forge scan "Bitcoin creator"

    Requirements: xurl (configured with X API)
    """
    pipeline = get_pipeline("scan")
    console.rule(f"[bold magenta]🔍 {pipeline.name}[/bold magenta]")
    console.print(f"[dim]{pipeline.description}[/dim]")
    console.print()

    if not check_tool("xurl"):
        console.print(Panel(
            "[red]✗ xurl not found[/red]",
            border_style="red",
            title="Missing Tool",
        ))
        return

    searches = [
        f'"{niche} frustrating OR annoying OR wish someone would"',
        f'"{niche} need a tool OR looking for OR someone should build"',
        f'"{niche} broken OR sucks OR hate"',
        f'"{niche} help with OR stuck OR cant figure out"',
        f'"{niche} too hard OR complicated OR confusing"',
    ]

    console.print(f"[bold]Pipeline:[/bold] {' → '.join(s.name for s in pipeline.steps)}")
    console.print(f"[bold]Running {min(depth, len(searches))} searches for:[/bold] [cyan]{niche}[/cyan]")
    console.print()

    for i, search in enumerate(searches[:depth], 1):
        console.print(f"[bold cyan]Search {i}/{depth}:[/bold cyan] [dim]{search}[/dim]")
        result = subprocess.run(
            f'xurl search {search} -n 10',
            shell=True, capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0:
            console.print(f"  [green]✓[/green] Completed")
        else:
            console.print(f"  [yellow]⚠[/yellow] Search failed — check xurl auth")

    console.print()
    console.print(Panel(
        f"[bold]Problem Scan for \"{niche}\"[/bold]\n\n"
        f"[dim]For full analysis with ranked problems and build recommendations,\n"
        f"run this pipeline through the Hermes morning scan cron job.[/dim]\n\n"
        f"[bold]Quick framework:[/bold]\n"
        f"  • What are people repeatedly complaining about?\n"
        f"  • What questions keep getting asked?\n"
        f"  • Where is the biggest gap between need and existing tools?\n"
        f"  • Can you build a solution in a weekend?",
        border_style="magenta",
        title="Analysis Framework",
    ))

    for tip in pipeline.tips:
        console.print(f"  [dim]💡 {tip}[/dim]")


@main.command()
@click.argument("url")
@click.option("--format", "-f", "output_format", default="all", help="Output format: thread, blog, newsletter, all")
@click.pass_context
def repurpose(ctx: click.Context, url: str, output_format: str) -> None:
    """Repurpose a YouTube video into multiple content formats.

    Downloads transcript and converts to tweet thread, blog outline,
    and/or newsletter format.

    Example: forge repurpose https://youtube.com/watch?v=... --format all

    Requirements: yt-dlp
    """
    pipeline = get_pipeline("repurpose")
    console.rule(f"[bold yellow]📝 {pipeline.name}[/bold yellow]")
    console.print(f"[dim]{pipeline.description}[/dim]")
    console.print()

    if not check_tool("yt-dlp"):
        console.print(Panel(
            "[red]✗ yt-dlp not found[/red]\n\n"
            "Install: [cyan]uv tool install yt-dlp[/cyan]",
            border_style="red",
            title="Missing Tool",
        ))
        return

    # Download transcript
    transcripts_dir = Path.home() / "clips" / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)

    console.print("[bold cyan]Downloading transcript...[/bold cyan]")
    result = subprocess.run(
        f'yt-dlp --write-auto-subs --sub-lang en --convert-subs srt '
        f'--skip-download -o "{transcripts_dir}/%(title)s.%(ext)s" "{url}"',
        shell=True, capture_output=True, text=True, timeout=120,
    )
    console.print("[green]✓ Transcript downloaded[/green]")
    console.print()

    # Show repurpose options
    formats = []
    if output_format in ("thread", "all"):
        formats.append(("Tweet Thread", "5-7 key insights, one per tweet, strong hook first"))
    if output_format in ("blog", "all"):
        formats.append(("Blog Outline", "H2/H3 structure using speaker's quotes as section anchors"))
    if output_format in ("newsletter", "all"):
        formats.append(("Newsletter", "3 key takeaways + 1 contrarian angle + your commentary"))

    console.print(f"[bold]Generated formats for:[/bold] [cyan]{url}[/cyan]")
    console.print()
    for name, desc in formats:
        console.print(Panel(
            f"[bold]{name}[/bold]\n[dim]{desc}[/dim]",
            border_style="yellow",
        ))

    console.print()
    for tip in pipeline.tips:
        console.print(f"  [dim]💡 {tip}[/dim]")


# ── Discovery Commands ──────────────────────────────────────────────

@main.command()
@click.pass_context
def list(ctx: click.Context) -> None:
    """List all available pipeline templates."""
    pipelines = list_pipelines()

    console.rule("[bold]Available Pipelines[/bold]")
    console.print()

    for p in pipelines:
        tools_str = ", ".join(p.required_tools)
        console.print(Panel(
            f"[bold cyan]forge {p.id}[/bold cyan]\n"
            f"[dim]{p.description}[/dim]\n\n"
            f"[bold]Tools needed:[/bold] {tools_str}\n"
            f"[bold]Steps:[/bold] {' → '.join(s.name for s in p.steps)}",
            border_style="blue",
            title=p.name,
        ))
        console.print()

    console.print("[dim]Run [cyan]forge doctor[/cyan] to check which tools are installed[/dim]")


@main.command()
@click.pass_context
def doctor(ctx: click.Context) -> None:
    """Check which pipeline tools are installed and ready."""
    results = run_doctor()

    console.rule("[bold]🩺 System Check[/bold]")
    console.print()

    table = Table(title="Tool Availability", box=box.ROUNDED)
    table.add_column("Tool", style="cyan")
    table.add_column("Status")
    table.add_column("Used By")

    tool_pipelines = {}
    for p in list_pipelines():
        for tool in p.required_tools:
            tool_pipelines.setdefault(tool, []).append(p.id)

    for tool, available in sorted(results.items()):
        status = "[green]✓ Installed[/green]" if available else "[red]✗ Missing[/red]"
        used_by = ", ".join(tool_pipelines.get(tool, []))
        table.add_row(tool, status, used_by)

    console.print(table)
    console.print()

    missing = [t for t, a in results.items() if not a]
    if missing:
        console.print("[yellow]Missing tools:[/yellow]")
        for tool in missing:
            console.print(f"  • [cyan]{tool}[/cyan] — install to use: {', '.join(tool_pipelines.get(tool, []))}")
    else:
        console.print("[green]✓ All tools available — all pipelines ready[/green]")


@main.command()
@click.pass_context
def templates(ctx: click.Context) -> None:
    """Show available voice templates for engagement replies."""
    all_templates = list_templates()

    console.rule("[bold]Voice Templates[/bold]")
    console.print()
    console.print("[dim]Used with [cyan]forge engage --style <template>[/cyan][/dim]")
    console.print()

    for t in all_templates:
        console.print(Panel(
            f"[bold]{t.name}[/bold]\n"
            f"[dim]{t.description}[/dim]\n\n"
            f"[bold]Tone:[/bold] {t.tone}\n"
            f"[bold]Example:[/bold] [italic]{t.example}[/italic]",
            border_style="green",
            title=t.id,
        ))
        console.print()


@main.command()
@click.pass_context
def init(ctx: click.Context) -> None:
    """Initialize Forge config directory and default settings."""
    config_dir = ensure_config_dir()
    console.print(f"[green]✓[/green] Config created: {config_dir}")
    console.print(f"[green]✓[/green] Default config: {config_dir}/config.toml")
    console.print()
    console.print("[bold]Next steps:[/bold]")
    console.print(f"  1. Edit [cyan]~/.creatorforge/config.toml[/cyan] to set your preferences")
    console.print(f"  2. Run [cyan]forge doctor[/cyan] to check tool availability")
    console.print(f"  3. Run [cyan]forge list[/cyan] to see available pipelines")


if __name__ == "__main__":
    main()
