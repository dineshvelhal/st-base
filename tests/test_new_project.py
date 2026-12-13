"""The /new-project scaffolder produces a minimal project that passes its own smoke tests.

This guards against drift between .claude/skills/new-project/templates and the main code.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".claude" / "skills" / "new-project" / "scripts" / "new_project.py"


def scaffold(target: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), str(target), "--no-git", *extra],
                          capture_output=True, text=True, cwd=ROOT)


def test_new_project_is_minimal_and_passes_its_tests(tmp_path):
    target = tmp_path / "demo-app"
    result = scaffold(target, "--name", "Demo & Co", "--description", "A demo.", "--author", "Tester",
                      "--version", "1.2.3")
    assert result.returncode == 0, result.stderr

    for kept in ["app.py", "app_pages/menu.py", "app_pages/home/login_page.py",
                 "app_pages/settings/user_management_page.py", "lib/json_store.py", "CLAUDE.md",
                 ".claude/skills/add-page/SKILL.md", ".claude/skills/remove-page/SKILL.md",
                 ".claude/agents/streamlit-page-developer.md", "workspace/.gitkeep",
                 ".streamlit/config.toml", ".streamlit/secrets.toml.example"]:
        assert (target / kept).exists(), kept
    for dropped in ["app_pages/samples", "app_pages/docs", "lib/demo_lib.py", "lib/docs_lib.py",
                    "lib/sample_data.py", ".streamlit/secrets.toml", ".claude/skills/new-project",
                    "tests/test_new_project.py", "workspace/sample_items.json", ".git"]:
        assert not (target / dropped).exists(), dropped

    settings = (target / "lib" / "settings.py").read_text(encoding="utf-8")
    assert 'APP_NAME = "Demo & Co"' in settings
    assert 'APP_VERSION = "1.2.3"' in settings
    assert 'APP_DESCRIPTION = "A demo."' in settings
    assert 'APP_AUTHOR = "Tester"' in settings
    assert "Demo &amp; Co" in (target / "static" / "home.html").read_text(encoding="utf-8")
    leftovers = [p for p in target.rglob("*.py") if "samples/" in p.read_text(encoding="utf-8")
                 or "app_pages/docs/" in p.read_text(encoding="utf-8")]
    assert not leftovers, leftovers

    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                           capture_output=True, text=True, cwd=target)
    assert tests.returncode == 0, tests.stdout + tests.stderr


def test_refuses_non_empty_target(tmp_path):
    (tmp_path / "existing.txt").write_text("x")
    result = scaffold(tmp_path, "--name", "Demo")
    assert result.returncode != 0
    assert "not an empty folder" in result.stderr


def test_refuses_target_inside_repo():
    result = scaffold(ROOT / "workspace" / "nested", "--name", "Demo")
    assert result.returncode != 0
    assert not (ROOT / "workspace" / "nested").exists()
