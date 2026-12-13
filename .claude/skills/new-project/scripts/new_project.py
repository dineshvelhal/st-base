"""Create a new, minimal Streamlit project from this streamlit-base repo.

The new project keeps: login, role-based navigation, the home page, User Management, lib/ helpers, theme,
logos, tests and the Claude Code add-page / remove-page skills.
It drops: the sample pages, the docs pages and the helpers only they use.

Usage (from anywhere):
    python .claude/skills/new-project/scripts/new_project.py <target-dir> --name "My App" \
        [--description "..."] [--author "..."] [--version 0.1.0] [--no-git]
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL_DIR / "templates"
ROOT = SKILL_DIR.parents[2]  # .claude/skills/new-project -> repo root

# Directory or file names skipped anywhere in the tree.
SKIP_NAMES = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".idea"}
SKIP_SUFFIXES = {".pyc", ".log"}
# Paths (relative to the repo root, POSIX style) that are not copied.
SKIP_PATHS = {
    ".streamlit/secrets.toml",
    ".claude/settings.local.json",
    ".claude/skills/new-project",
    "tests/test_new_project.py",
    "app_pages/samples",
    "app_pages/docs",
    "images/avatars",  # used only by the samples' chat page
    "lib/demo_lib.py",
    "lib/docs_lib.py",
    "lib/sample_data.py",
}
SKIP_CONTENTS_OF = {"workspace"}  # keep the folder, drop its data files

# template file -> destination in the new project
TEMPLATE_FILES = {
    "menu.py.tmpl": "app_pages/menu.py",
    "home_page.py.tmpl": "app_pages/home/home_page.py",
    "home.html.tmpl": "static/home.html",
    "test_smoke.py.tmpl": "tests/test_smoke.py",
    "README.md.tmpl": "README.md",
}


def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def ignore(directory: str, names: list[str]) -> set[str]:
    rel_dir = Path(directory).resolve().relative_to(ROOT).as_posix()
    rel_dir = "" if rel_dir == "." else rel_dir
    skipped = set()
    for name in names:
        rel = f"{rel_dir}/{name}" if rel_dir else name
        if (name in SKIP_NAMES or Path(name).suffix in SKIP_SUFFIXES or rel in SKIP_PATHS
                or rel_dir in SKIP_CONTENTS_OF):
            skipped.add(name)
    return skipped


def render(template: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    return template


def set_setting(text: str, name: str, value: str) -> str:
    """Replace the string literal of a top-level `NAME = "..."` assignment, keeping any trailing comment."""
    pattern = re.compile(rf'^({name}\s*=\s*)"[^"\n]*"', re.MULTILINE)
    literal = json.dumps(value, ensure_ascii=False)  # a valid double-quoted Python string literal
    text, count = pattern.subn(lambda m: m.group(1) + literal, text)
    if count != 1:
        fail(f"could not find exactly one `{name} = \"...\"` line in lib/settings.py")
    return text


def git_user_name() -> str | None:
    if not shutil.which("git"):
        return None
    result = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True)
    return result.stdout.strip() or None


def git_init(target: Path) -> None:
    if not shutil.which("git"):
        print("git not found: skipped git init")
        return
    run = lambda *args: subprocess.run(["git", *args], cwd=target, capture_output=True, text=True)  # noqa: E731
    if run("init").returncode != 0:
        print("warning: git init failed")
        return
    run("add", "-A")
    commit = run("commit", "-m", "Initial commit from streamlit-base")
    if commit.returncode != 0:
        print("warning: git repository created, but the initial commit failed "
              f"(set git user.name/user.email and commit yourself):\n{commit.stderr.strip()}")
    else:
        print("git repository created with an initial commit")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", type=Path, help="folder for the new project (must not exist, or be empty)")
    parser.add_argument("--name", required=True, help="application name, e.g. 'Sales Portal'")
    parser.add_argument("--description", default=None, help="one-line description shown under About")
    parser.add_argument("--author", default=None, help="author shown under About (default: git user.name)")
    parser.add_argument("--version", default="0.1.0", help="initial version (default 0.1.0)")
    parser.add_argument("--no-git", action="store_true", help="do not run git init / initial commit")
    args = parser.parse_args()

    if not (ROOT / "app.py").is_file() or not (ROOT / "app_pages" / "menu.py").is_file():
        fail(f"{ROOT} does not look like the streamlit-base repo")
    name = args.name.strip()
    if not name:
        fail("--name must not be empty")
    if not re.fullmatch(r"\d+\.\d+\.\d+([.\-+][0-9A-Za-z.\-]+)?", args.version):
        fail(f"--version '{args.version}' is not like 1.2.3")
    description = (args.description or f"{name}, a Streamlit app.").strip()

    target = args.target.expanduser().resolve()
    if target == ROOT or ROOT in target.parents:
        fail("the target must be outside this repo")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        fail(f"{target} already exists and is not an empty folder")

    # 1. copy, leaving out samples, docs, secrets, caches and this skill
    shutil.copytree(ROOT, target, ignore=ignore, dirs_exist_ok=True)
    (target / "workspace").mkdir(exist_ok=True)
    (target / "workspace" / ".gitkeep").touch()

    # 2. minimal versions of the files that referenced the samples and docs
    values = {"APP_NAME": name, "APP_DESCRIPTION": description}
    html_values = {k: html.escape(v) for k, v in values.items()}
    for template, dest in TEMPLATE_FILES.items():
        text = (TEMPLATES / template).read_text(encoding="utf-8")
        text = render(text, html_values if dest.endswith(".html") else values)
        (target / dest).write_text(text, encoding="utf-8", newline="\n")

    # 3. app identity
    settings_file = target / "lib" / "settings.py"
    text = settings_file.read_text(encoding="utf-8")
    text = set_setting(text, "APP_NAME", name)
    text = set_setting(text, "APP_VERSION", args.version)
    text = set_setting(text, "APP_DESCRIPTION", description)
    author = args.author or git_user_name()
    if author:
        text = set_setting(text, "APP_AUTHOR", author.strip())
    text = set_setting(text, "APP_AUTHOR_URL", "")  # never carry the starter author's profile link over
    settings_file.write_text(text, encoding="utf-8", newline="\n")

    # 4. git
    if not args.no_git:
        git_init(target)

    print(f"""
Created '{name}' in {target}

Next steps:
  cd "{target}"
  python -m venv .venv  (then activate it)
  pip install -r requirements-dev.txt
  python -m pytest tests
  streamlit run app.py      # the first run asks you to create the admin account

Make it yours: replace images/logo.svg and images/logo_icon.svg, set the colours in
.streamlit/config.toml, and edit static/home.html. Add pages with /add-page in Claude Code.""")


if __name__ == "__main__":
    main()
