"""Налаштування для AI-агента — теж код: hook запускаємо так, як це робить Claude Code."""
import json
import os
import subprocess
import sys
from pathlib import Path

HOOK = Path(".claude/hooks/unit_tests.py")


def run_hook(file_path: str, project: Path) -> subprocess.CompletedProcess:
    """JSON події — на stdin, тека проєкту — у CLAUDE_PROJECT_DIR."""
    event = {"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_input": {"file_path": file_path}}
    return subprocess.run([sys.executable, str(HOOK.resolve())], input=json.dumps(event), capture_output=True,
                          text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": str(project.resolve())})


def make_project(tmp_path: Path, **files: str) -> Path:
    (tmp_path / "pytest.ini").write_text("[pytest]\nmarkers =\n    unit: швидкі\n", encoding="utf-8")
    for name, text in files.items():
        (tmp_path / f"{name}.py").write_text(text, encoding="utf-8")
    return tmp_path


def test_hook_silent_for_non_python(tmp_path) -> None:
    assert run_hook("README.md", make_project(tmp_path)).returncode == 0


def test_hook_red_when_unit_tests_fail(tmp_path) -> None:
    project = make_project(tmp_path, test_broken="import pytest\n\n\n@pytest.mark.unit\ndef test_broken():\n    assert 1 == 2\n")
    result = run_hook("news_hub/scraper.py", project)
    assert result.returncode == 2                        # код 2: Claude Code покаже stderr агентові
    assert "1 failed" in result.stderr


def test_hook_shows_import_error(tmp_path) -> None:
    """Помилка імпорту в conftest.py йде в stderr pytest. Раніше hook пересилав лише stdout — агент бачив порожнечу."""
    project = make_project(tmp_path, conftest="from news_hub.models import NoSuchModel\n")
    result = run_hook("news_hub/scraper.py", project)
    assert result.returncode == 2
    assert "NoSuchModel" in result.stderr
