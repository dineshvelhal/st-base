# streamlit-base

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit 1.68](https://img.shields.io/badge/streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Tests: pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](tests/test_smoke.py)
[![GitHub last commit](https://img.shields.io/github/last-commit/dineshvelhal/st-lib)](https://github.com/dineshvelhal/st-lib/commits/main)

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Dinesh%20Velhal-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/dineshvelhal/)

A starter project for new Streamlit apps, built for Streamlit 1.68. It includes:
- a project structure
- local login with Admin, Standard and Guest roles
- role-based navigation
- a neutral light and dark theme
- shared helpers
- sample pages that show the main Streamlit features

**Overview**

![Overview of the app](images/01.gif)

**Charts**

![Charts in the app](images/02.gif)

**Diagrams**

![Diagrams in the app](images/03.gif)

## Run it

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
streamlit run app.py          # or .\run.ps1 (port 8000)
```

The first time the app runs, the login page asks you to create the admin account. Users are stored in `.streamlit/secrets.toml`, which git ignores. See `.streamlit/secrets.toml.example` for the format.

Run the tests with `python -m pytest tests`.

## Layout

```
app.py                  entry point: logging, page config, logo, sidebar, role-based navigation
app_pages/menu.py       page registry and the menu for each role
app_pages/home/         home page and login page
app_pages/docs/         in-app documentation: overview, navigation & pages, users & roles, theme, helper reference,
                        development (shows the live source files, so it stays accurate)
app_pages/samples/      Widgets, Layout, Data, Charts (ECharts), Diagrams (Mermaid), Forms & CRUD, Chat
lib/sample_data.py      cached sample datasets used by the showcase pages
lib/demo_lib.py         demo() card helper for showcase pages: explainer, live demo and its own source code
app_pages/settings/     User Management (admin only)
lib/settings.py         app name, version, logo paths, workspace and user-store locations
lib/st_lib.py           page setup, sidebar, show_info/warning/error/success, page_header, confirm_dialog
lib/user_lib.py         user store (salted PBKDF2 hashes) and current-user session helpers
lib/json_store.py       small JSON-file record store used by the CRUD sample
lib/icons.py            Material icon constants
static/home.html        home page content (served at app/static/...)
images/                 logo.svg and logo_icon.svg, shown with st.logo
workspace/              application data files
.streamlit/config.toml  theme, fonts and client settings
tests/                  AppTest smoke tests
CLAUDE.md, .claude/     Claude Code project guide, skills and agent
```

## Working with Claude Code

If you use Claude Code, it can help you manage pages, create new projects, and automate repetitive tasks within this Streamlit app.

`CLAUDE.md` describes the project for Claude Code. The `.claude/` folder adds these skills and an agent:

| Command / agent | What it does |
|---|---|
| `/add-page <title> [section] [roles]` | Creates the page file, registers it in `app_pages/menu.py` for the chosen roles, adds an icon constant if needed, adds the page to the smoke tests and runs them. |
| `/remove-page <page>` | Deletes the page and every reference to it (menu, tests, `st.page_link`s, docs, README). Asks before it deletes helpers or data that only that page used. |
| `/new-project <target-dir> [name]` | Creates a minimal new project, without the samples and docs, by running `.claude/skills/new-project/scripts/new_project.py`. You can also run the script yourself: `python .claude/skills/new-project/scripts/new_project.py ../my-app --name "My App"`. |
| `streamlit-page-developer` agent | Builds a page's content end to end, for example "add a sales report page with filters and a chart". |

> **Note for GitHub Copilot users:** You can use these agents and skills by moving them under the `.github` folder.

## Start a new project from this baseline

The quickest way is `/new-project` (see above). To do it by hand:

1. Copy the folder, delete `.git`, then run `git init`.
2. In `lib/settings.py`, set `APP_NAME`, `APP_VERSION` and `APP_DESCRIPTION`.
3. Replace `images/logo.svg` and `images/logo_icon.svg`. The icon is also used as the browser tab icon (`APP_ICON`).
4. In `.streamlit/config.toml`, set `primaryColor` and the other colours under `[theme.light]` and `[theme.dark]`.
5. Change the fonts if you want (see the next section).
6. Replace `static/home.html` with your own home page content.
7. Delete the sample pages you don't need from `app_pages/samples/` and from `app_pages/menu.py`.

## Add a page

Use the Claude Code command `/add-page` to automatically create and register a new page. Use the steps below if you want to do it manually.

1. Create `app_pages/<section>/<name>_page.py`:
   ```python
   import logging
   import streamlit as st
   from lib import icons
   from lib.st_lib import page_header

   LOG = logging.getLogger("<name>_page")
   page_header("My Page", icons.HOME_ICON, "Optional caption")
   ...
   ```
2. In `app_pages/menu.py`, define it with `st.Page(...)` and add it to the menu of each role that should see it.

## Fonts

No font files are stored in the project. Streamlit 1.68 can load fonts from a stylesheet URL with the `"<name>:<css url>"` form, so to change a font, edit `font`, `headingFont` or `codeFont` in `.streamlit/config.toml`:

```toml
font = "Inter:https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap, sans-serif"
```

The trailing `sans-serif` or `monospace` is the fallback when Google Fonts can't be reached.

## License

Released under the [MIT License](LICENSE).
