"""Docs: how navigation, pages and role-based menus are configured."""
import streamlit as st

from app_pages import menu
from lib import icons
from lib.docs_lib import show_file
from lib.st_lib import page_header
from lib.user_lib import get_current_user_type

page_header("Navigation & pages", icons.NAVIGATION_ICON,
            "How pages are registered, how the menu changes by role, and how to add a page.")

st.markdown("""
The app uses Streamlit's **`st.navigation` + `st.Page`** API. There is no `pages/` folder magic: every page is
registered explicitly in **one file**, `app_pages/menu.py`, and `app.py` decides which of them the current user
gets to see.
""")

# ------------------------------------------------------------------------ the three pieces
st.markdown("##### The three pieces")
c1, c2, c3 = st.columns(3, border=True)
with c1:
    st.markdown("**1 · Page files**")
    st.markdown("Each page is an ordinary Python script in `app_pages/<section>/<name>_page.py`. It runs top to "
                "bottom when the page is selected, just like a single-page Streamlit app.")
with c2:
    st.markdown("**2 · `menu.py`**")
    st.markdown("Wraps each file in an `st.Page` (title, icon, URL) and groups pages into **sections** per role "
                "with functions such as `admin_pages()`.")
with c3:
    st.markdown("**3 · `app.py`**")
    st.markdown("Calls `pages_for_role(...)` with the logged-in user's role, passes the result to "
                "`st.navigation`, and runs the page the user selected.")

st.mermaid_chart("""
flowchart LR
    U["Session state:<br/>CURRENT_USER_TYPE"] --> R["pages_for_role(role)"]
    R -->|None| L["no_user_pages()<br/>Login only"]
    R -->|STANDARD / GUEST| S["standard_and_guest_pages()<br/>Home · Samples · Docs"]
    R -->|ADMIN| A["admin_pages()<br/>everything + Settings"]
    L & S & A --> N["st.navigation(pages)"]
    N --> P["page.run()"]
""", alt="Role from session state selects a menu function, which feeds st.navigation")

# ------------------------------------------------------------------------ app.py
st.markdown("##### `app.py`: the entry point")
st.markdown("""
`app.py` runs on **every** rerun, before the selected page:

1. `setup_logging()` configures logging once per process.
2. `configure_page()` sets the browser title, favicon, wide layout and the ⋮ menu's *About* entry.
3. `configure_sidebar()` draws the logo and the logged-in user box.
4. `st.navigation(pages_for_role(role), position="sidebar", expanded=True)` builds the menu and returns the page
   the user selected (or the default page).
5. `track_page_switch(page.title)` logs page changes, and `page.run()` executes the page file.

Anything you put in `app.py` therefore appears on, or runs for, **every page**: a good place for shared sidebar
widgets or session-state initialisation.
""")
show_file("app.py", label="Current `app.py`", expanded=True)

# ------------------------------------------------------------------------ st.Page
st.markdown("##### Defining a page: `st.Page`")
st.markdown("""
| Parameter | What it does in this app |
|---|---|
| `page` | Path to the script, relative to the project root, e.g. `"app_pages/samples/widgets_page.py"`. A function also works. |
| `title` | Text shown in the menu and the browser tab. |
| `icon` | A Material icon from `lib/icons.py`, e.g. `icons.WIDGETS_ICON`, or an emoji. |
| `url_path` | The page's URL. Defaults to the file name without `.py`, e.g. `/widgets_page`. Must be unique, without slashes. |
| `help` | Tooltip shown when hovering the page in the menu. Every page in `menu.py` sets one. |
| `default=True` | Served at the root URL `/`. Home is the default for logged-in users; Login is the default when nobody is logged in. Only one page per menu can be default. |
| `visibility="hidden"` | Keeps the page out of the menu but still reachable with `st.page_link` / `st.switch_page`, e.g. a detail page. |
""")

st.markdown("##### Grouping pages into sections")
st.markdown("""
`st.navigation` accepts a **dict**: each key becomes a section heading in the sidebar and each value is the list of
pages under it. An empty key `""` gives a list with no heading (used for the login-only menu). Menus are composed
with ordinary Python, so `admin_pages()` reuses `standard_and_guest_pages()` and adds a **Settings** section:
""")
st.code("""def admin_pages() -> dict:
    return {
        **standard_and_guest_pages(),
        "Settings": [user_management_page],
    }""", language="python")

st.markdown("##### Your current menu")
role = get_current_user_type()
current = menu.pages_for_role(role)
st.caption(f"Generated live from `menu.pages_for_role({role!r})`:")
with st.container(border=True):
    for section, pages in current.items():
        st.markdown(f"**{section or '(no heading)'}**")
        st.markdown("\n".join(f"- {p.icon} {p.title}" for p in pages))

show_file("app_pages/menu.py", label="Current `app_pages/menu.py`")

# ------------------------------------------------------------------------ how to add a page
st.markdown("##### How to add a page")
with st.container(border=True):
    st.markdown("**1. Create the page file**, e.g. `app_pages/reports/sales_page.py`:")
    st.code('''import logging

import streamlit as st

from lib import icons
from lib.st_lib import page_header

LOG = logging.getLogger("sales_page")

page_header("Sales report", icons.CHART_ICON, "Monthly sales by region")

st.write("Page content goes here.")''', language="python")
    st.markdown("**2. Register it in `app_pages/menu.py`:**")
    st.code('''sales_page = st.Page("app_pages/reports/sales_page.py", title="Sales report", icon=icons.CHART_ICON)''',
            language="python")
    st.markdown("**3. Add it to the menu of every role that should see it**, e.g. a new section:")
    st.code('''def standard_and_guest_pages() -> dict:
    return {
        "Home": [home_page],
        "Reports": [sales_page],          # new section
        ...
    }''', language="python")
    st.markdown("**4. Add it to the smoke tests:** append the path to `SAMPLE_PAGES` (all roles) or "
                "`ADMIN_PAGES` in `tests/test_smoke.py`, then run `python -m pytest tests`.")

st.info("A page that is **not** in the current user's menu can't be opened, even by typing its URL: "
        "`st.navigation` only knows the pages it was given. Role-based menus are therefore also the access control "
        "for pages. For extra safety on sensitive pages, check the role at the top of the page too, e.g. "
        "`if not current_user_is_admin(): st.stop()`.", icon=icons.AUTH_ICON)

# ------------------------------------------------------------------------ links between pages
st.markdown("##### Moving between pages")
st.markdown("""
| Need | Use |
|---|---|
| A clickable link to another page | `st.page_link("app_pages/samples/data_page.py", label="Data", icon=...)` |
| Go to a page from code, e.g. after saving | `st.switch_page("app_pages/home/home_page.py")` |
| Pass values to the target page | `st.switch_page(page, query_params={"id": 42})`, then read `st.query_params` |
| Rebuild the menu after the role changes (login/logout) | `st.rerun()`; `app.py` then calls `pages_for_role` again |

Paths are the same ones used in `st.Page`, relative to the project root.
""")

st.markdown("##### Navigation options")
st.markdown("""
- **Top navigation:** change `position="sidebar"` to `position="top"` in `app.py` to put the menu in a header bar;
  sections become dropdowns. `"hidden"` hides the menu entirely (for wizard-style apps driven by `st.switch_page`).
- **Collapsed menu:** `expanded=False` (or a number) shows a "View more" button when the menu is long.
- **Page order** in the menu is the order in the lists in `menu.py`.
""")

with st.container(horizontal=True):
    st.page_link("app_pages/docs/overview_page.py", label="Previous: Overview", icon=icons.OVERVIEW_ICON)
    st.space("stretch")
    st.page_link("app_pages/docs/auth_page.py", label="Next: Users & roles", icon=icons.AUTH_ICON)
