"""Tests for Creator Forge CLI."""

from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from click.testing import CliRunner

from creatorforge.cli import main
from creatorforge.pipelines import list_pipelines, get_pipeline, doctor
from creatorforge.templates import list_templates, get_template


@pytest.fixture
def runner():
    return CliRunner()


# ── CLI Tests ──────────────────────────────────────────────────────

def test_version(runner):
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "forge" in result.output


def test_help(runner):
    result = runner.invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "clip" in result.output
    assert "engage" in result.output
    assert "scan" in result.output
    assert "repurpose" in result.output
    assert "list" in result.output
    assert "doctor" in result.output
    assert "templates" in result.output


def test_list(runner):
    result = runner.invoke(main, ["list"])
    assert result.exit_code == 0
    assert "Video → Clips" in result.output
    assert "X Engagement" in result.output
    assert "Problem Scan" in result.output
    assert "Content Repurpose" in result.output


def test_list_shows_tools(runner):
    result = runner.invoke(main, ["list"])
    assert "yt-dlp" in result.output
    assert "clipcraft" in result.output
    assert "xurl" in result.output


def test_doctor(runner):
    result = runner.invoke(main, ["doctor"])
    assert result.exit_code == 0
    assert "Tool Availability" in result.output


def test_templates(runner):
    result = runner.invoke(main, ["templates"])
    assert result.exit_code == 0
    assert "Educator" in result.output
    assert "Thoughtful Challenge" in result.output
    assert "Engagement Question" in result.output
    assert "Agreement + Insight" in result.output


def test_init(runner):
    with patch("creatorforge.cli.ensure_config_dir") as mock_ensure:
        mock_ensure.return_value = Path("/tmp/.creatorforge")
        result = runner.invoke(main, ["init"])
        assert result.exit_code == 0
        assert "Config created" in result.output


def test_clip_missing_ytdlp(runner):
    """Clip should warn when yt-dlp is missing."""
    with patch("creatorforge.cli.check_tool") as mock_check:
        mock_check.side_effect = lambda t: t not in ("yt-dlp",)
        result = runner.invoke(main, ["clip", "https://youtube.com/watch?v=test"])
        # Should exit gracefully with missing tool message


def test_clip_help(runner):
    result = runner.invoke(main, ["clip", "--help"])
    assert result.exit_code == 0
    assert "--count" in result.output
    assert "--style" in result.output


def test_engage_missing_xurl(runner):
    """Engage should warn when xurl is missing."""
    with patch("creatorforge.cli.check_tool") as mock_check:
        mock_check.return_value = False
        result = runner.invoke(main, ["engage", "bitcoin"])
        assert "xurl not found" in result.output


def test_engage_help(runner):
    result = runner.invoke(main, ["engage", "--help"])
    assert result.exit_code == 0
    assert "--style" in result.output
    assert "--count" in result.output


def test_scan_help(runner):
    result = runner.invoke(main, ["scan", "--help"])
    assert result.exit_code == 0
    assert "--depth" in result.output


def test_repurpose_help(runner):
    result = runner.invoke(main, ["repurpose", "--help"])
    assert result.exit_code == 0
    assert "--format" in result.output


# ── Pipeline Tests ─────────────────────────────────────────────────

def test_pipeline_count():
    pipelines = list_pipelines()
    assert len(pipelines) == 4


def test_get_pipeline_clip():
    p = get_pipeline("clip")
    assert p is not None
    assert p.name == "Video → Clips"
    assert len(p.steps) == 4


def test_get_pipeline_invalid():
    p = get_pipeline("nonexistent")
    assert p is None


def test_get_pipeline_engage():
    p = get_pipeline("engage")
    assert p is not None
    assert "xurl" in p.required_tools


# ── Template Tests ─────────────────────────────────────────────────

def test_template_count():
    templates = list_templates()
    assert len(templates) == 4


def test_get_template_educator():
    t = get_template("educator")
    assert t is not None
    assert "Educator" in t.name
    assert len(t.openings) >= 3


def test_get_template_invalid():
    t = get_template("nonexistent")
    assert t is None


# ── Doctor Tests ──────────────────────────────────────────────────

def test_doctor_returns_dict():
    results = doctor()
    assert isinstance(results, dict)
    assert len(results) >= 3


def test_doctor_has_key_tools():
    results = doctor()
    assert "yt-dlp" in results
    assert "xurl" in results
    assert "clipcraft" in results
