---
name: new-project
description: Create a new, minimal Streamlit project from this streamlit-base repo in a target folder - copies the base app (login, roles, navigation, theme, lib helpers, tests, add/remove-page skills), drops the sample and docs pages, sets the app name/version/description/author and runs git init.
argument-hint: "<target-dir> [app name]"
disable-model-invocation: true
---

# New project from streamlit-base

A deterministic script does the copying, so the result is the same every time:
`.claude/skills/new-project/scripts/new_project.py`.

**What the new project gets:** `app.py`, the login and home pages, User Management (admins), `lib/` (`settings`,
`st_lib`, `user_lib`, `json_store`, `icons`), `.streamlit/config.toml`, the logos, `static/home.html`,
requirements, run scripts, the smoke tests, `CLAUDE.md`, the `/add-page` and `/remove-page` skills and the
`streamlit-page-developer` agent.

**What it leaves out:** the sample pages, the docs pages, `lib/demo_lib.py`, `lib/docs_lib.py`,
`lib/sample_data.py`, workspace data, `.streamlit/secrets.toml` (users are **not** copied), caches, `.git` and
this skill.

## Steps
1. Get the inputs from `$ARGUMENTS`. Ask the user for any that are missing, in one question:
   - **target folder**: required. It must not exist, or must be empty, and must be outside this repo. A relative path is resolved against the current folder, so show the user the absolute path you will use.
   - **app name**: required.
   - **description**: optional, one line.
   - **author**: optional. The default is `git config user.name`.
   - **version**: optional. The default is `0.1.0`.
   - **git**: the script runs `git init` and makes an initial commit unless `--no-git` is passed.
2. Run it from the repo root (use the same Python that runs this project):
   ```
   python .claude/skills/new-project/scripts/new_project.py "<target>" --name "<name>" [--description "<text>"] [--author "<name>"] [--version 0.1.0] [--no-git]
   ```
   If it exits with an error, report the message. Never delete or overwrite an existing folder to get around the check.
3. Verify the new project: run `python -m pytest tests -q` with the new project as the working folder. The project needs
   `streamlit` and `pytest`, and this repo's environment has both. Report the result.
4. Report back:
   - where the project is;
   - what was left out;
   - the next steps the script printed: create a venv, replace the logos, set the theme colours in `.streamlit/config.toml`, edit `static/home.html`, and add pages with `/add-page`.

   Do not push anything or create remote repositories.
