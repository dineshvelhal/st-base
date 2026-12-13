---
name: add-page
description: Add a new page to this Streamlit app - creates app_pages/<section>/<name>_page.py, registers it in app_pages/menu.py for the right roles, adds an icon constant if needed and adds it to the smoke tests. Use when the user asks to add, create or scaffold a page or screen.
argument-hint: "<title> [section] [roles: all|admin]"
---

# Add a page

Pages are plain scripts in `app_pages/<section>/<name>_page.py`. They are registered **only** in
`app_pages/menu.py`, and `app.py` shows the menu that matches the current user's role.

## 1. Collect the inputs
Use the arguments (`$ARGUMENTS`) and ask the user only for what is missing. Use the defaults when they are reasonable.

| Input | Default / rule |
|---|---|
| Title | Required, e.g. `Sales report`. |
| File name | snake_case of the title + `_page.py`, e.g. `sales_report_page.py`. |
| Section | The menu group, e.g. `Reports`. The folder is its lower-case name, e.g. `app_pages/reports/`. Existing groups are in `menu.py`. |
| Roles | `all` = every logged-in user (Admin, Standard, Guest), or `admin` = admins only. |
| Icon | Reuse a constant from `lib/icons.py`, or add a new Material Symbols (rounded) one. |
| Help | A one-line tooltip for the menu entry. |
| Caption | An optional subtitle under the page header. |

If the file already exists, or the title is already in `menu.py`, stop and tell the user.

## 2. Create the page file
```python
import logging

import streamlit as st

from lib import icons
from lib.st_lib import page_header

LOG = logging.getLogger("<name>_page")

page_header("<Title>", icons.<ICON>, "<caption>")

# page content
```
Conventions:
- Every page starts with `page_header(...)`. Do not call `st.set_page_config` (app.py does that).
- Use the helpers in `lib/st_lib.py` for messages (`show_info`, `show_warning`, `show_error`, `show_success`, `toast_success`) and for confirmations (`confirm_dialog`).
- Use icons only from `lib/icons.py`, never inline `:material/...:` strings.
- Put app data under `settings.WORKSPACE`, never next to the code.
- Guests are read-only. Disable or hide write actions when `current_user_is_guest()` (from `lib/user_lib.py`) is true.
- Load a local HTML file with `st.html(Path(...))`. A plain string is rendered as HTML.

If the user described what the page should do, build that content instead of leaving a placeholder.

## 3. Add the icon (if new)
Add `NAME_ICON = ":material/<icon_name>:"` to the right group in `lib/icons.py`.

## 4. Register it in `app_pages/menu.py`
In the `# pages` block, next to the pages of the same section:
```python
sales_report_page = st.Page("app_pages/reports/sales_report_page.py", title="Sales report",
                            icon=icons.CHART_ICON, help="Monthly sales by region")
```
Then add it to a menu:
- **all**: add it to `standard_and_guest_pages()`. Admins inherit that menu through `admin_pages()`.
- **admin**: add it to `admin_pages()` only, under `"Settings"` or a new key.
- For a new section, add a new dict key. Dict order is menu order, so put it where it reads naturally.

If a page should not appear in the menu, add it to a menu list anyway, with `visibility="hidden"` in `st.Page`.

## 5. Add it to the smoke tests
In `tests/test_smoke.py`, add the path to `SAMPLE_PAGES` (pages that every role can see) or to `ADMIN_PAGES`.

## 6. Verify
Run `python -m pytest tests -q` and fix any failure before you report back. Tell the user which files you
changed and how to see the page (`streamlit run app.py`, then the menu section).
