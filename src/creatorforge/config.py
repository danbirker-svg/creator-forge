"""Configuration management for Creator Forge."""

from pathlib import Path
import tomllib
import os


CONFIG_DIR = Path.home() / ".creatorforge"
CONFIG_FILE = CONFIG_DIR / "config.toml"

DEFAULT_CONFIG = """# Creator Forge configuration
# https://github.com/danbirker-svg/creator-forge

[openrouter]
# Required for ClipCraft LLM analysis (~$0.05/video)
api_key = ""

[x]
# X/Twitter API config (used by engagement and scan pipelines)
# xurl handles auth separately via ~/.xurl

[output]
# Default output directories
clips = "~/clips/output"
transcripts = "~/clips/transcripts"
raw = "~/clips/raw"

[preferences]
# Default clip count
clip_count = 5
# Default caption style: tiktok, default, minimal, karaoke
caption_style = "tiktok"
# Default voice template: educator, challenge, question, agree
voice = "educator"
"""


def ensure_config_dir() -> Path:
    """Ensure config directory exists, create with defaults if not."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(DEFAULT_CONFIG)
    return CONFIG_DIR


def load_config() -> dict:
    """Load Forge configuration."""
    ensure_config_dir()
    try:
        with open(CONFIG_FILE, "rb") as f:
            return tomllib.load(f)
    except Exception:
        # Return defaults if config is corrupted
        return {}


def get_api_key() -> str | None:
    """Get OpenRouter API key from config or environment."""
    return os.environ.get("OPENROUTER_API_KEY") or load_config().get("openrouter", {}).get("api_key", "").strip() or None
