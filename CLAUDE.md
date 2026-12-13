# Project guide

A Streamlit 1.68 app with local login, Admin/Standard/Guest roles and role-based navigation.

## Commands
- Run: `streamlit run app.py`, or `.\run.ps1` / `./run.sh` (port 8000)
- Test: `python -m pytest tests -q`. Run it after every change.

## Layout
- `app.py`: entry point. Sets up logging, page config and the sidebar, then calls `st.navigation(pages_for_role(...))`.
- `app_pages/menu.py`: **the only place pages are registered**, with the menu for each role.
- `app_pages/<section>/<name>_page.py`: one script per page (home, settings and, if present, samples and docs).
- `lib/`: shared helpers.
  - `settings.py`: app name, paths.
  - `st_lib.py`: `page_header`, `show_*`, `confirm_dialog`.
  - `user_lib.py`: users and the current user.
  - `json_store.py`: a small record store.
  - `icons.py`: icon constants.
- `static/home.html`: home page content. `images/` holds the logos. `.streamlit/config.toml` holds the theme.
- `workspace/`: app data. `tests/test_smoke.py`: AppTest smoke tests for every page and role.

## Conventions
- Every page starts with `page_header(title, icon, caption)`. Pages never call `st.set_page_config`.
- Icons come from `lib/icons.py` constants.
- A new page must be registered in `menu.py` **and** listed in `tests/test_smoke.py`.
- Guests are read-only. Gate writes with `current_user_is_guest()`.
- `.streamlit/secrets.toml` holds the users and is git-ignored. Never commit it or print its contents.
- `st.html` needs a `pathlib.Path` to load a file.

## Claude Code skills and agents
- `/add-page <title> [section] [roles]`: create and register a page.
- `/remove-page <page>`: remove a page and every reference to it.
- `/new-project <target-dir> [name]`: create a minimal new project from this starter (only in the streamlit-base repo).
- Agent `streamlit-page-developer`: builds the content of a page end to end, using the two page skills.
