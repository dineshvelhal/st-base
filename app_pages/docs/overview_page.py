"""Docs: what st-base is, how it's organised, and how to start a new project from it."""
import streamlit as st

from lib import icons, settings
from lib.st_lib import page_header

page_header("Overview", icons.OVERVIEW_ICON, f"What {settings.APP_NAME} gives you and how the project is organised.")

st.markdown(f"""
**{settings.APP_NAME}** is a starting point for new Streamlit {st.__version__} apps. Instead of beginning from an
empty `app.py`, a new project starts with:

- **Multipage navigation** whose menu depends on the user's role.
- **Local login** with Admin, Standard and Guest roles and an admin page for managing users.
- **A branded theme**: light and dark modes, a dark sidebar, Google Fonts and a logo, all set in configuration.
- **Reusable helpers** for page headers, messages, confirmation dialogs, JSON storage and logging.
- **Showcase pages** demonstrating widgets, layout, data, charts and diagrams, with copyable code.
- **Smoke tests** that render every page for every role.
""")

st.markdown("##### How a request flows through the app")
st.mermaid_chart("""
flowchart LR
    R([Browser interaction]) --> A["app.py<br/>runs on every rerun"]
    A --> P["configure_page()<br/>title, icon, menu"]
    A --> S["configure_sidebar()<br/>logo, user box"]
    A --> M["pages_for_role()<br/>in menu.py"]
    M --> N["st.navigation()<br/>builds the menu"]
    N --> X["page.run()<br/>executes the selected page file"]
    X --> L["lib/ helpers"]
    L --> D[("workspace/ and<br/>secrets.toml")]
""", alt="Request flow: app.py configures the page and sidebar, builds the menu, then runs the selected page")
st.caption("Every user interaction reruns `app.py` from the top. Streamlit then runs only the selected page file.")

st.markdown("##### Project structure")
st.markdown("""
| Path | Purpose |
|---|---|
| `app.py` | Entry point. Sets up logging, page config and sidebar, then runs the selected page. |
| `app_pages/menu.py` | **The page registry.** Every `st.Page` and the menu each role sees. |
| `app_pages/home/` | Home and login pages. |
| `app_pages/docs/` | These documentation pages. |
| `app_pages/samples/` | Showcase pages; delete the ones a project doesn't need. |
| `app_pages/settings/` | Admin-only pages (User Management). |
| `lib/settings.py` | App name, version, logo paths, data locations, log format. |
| `lib/st_lib.py` | Page setup, sidebar, `page_header`, messages, `confirm_dialog`. |
| `lib/user_lib.py` | User store, password hashing, current-user helpers. |
| `lib/json_store.py` | Small JSON-file record store. |
| `lib/icons.py` | Material icon constants used across pages. |
| `lib/demo_lib.py`, `lib/docs_lib.py`, `lib/sample_data.py` | Support for the showcase and docs pages. |
| `.streamlit/config.toml` | Theme (colours, fonts), toolbar, static file serving. |
| `.streamlit/secrets.toml` | User accounts and other secrets. **Never committed.** |
| `static/` | Files served at `app/static/…` (for example `home.html`). |
| `images/` | Logo files shown with `st.logo`. |
| `workspace/` | Application data files. |
| `tests/` | AppTest smoke tests. |
""")

st.markdown("##### Start a new project from this baseline")
with st.container(border=True):
    st.markdown("""
1. Copy the folder, delete `.git`, run `git init`, then create a virtual environment and
   `pip install -r requirements-dev.txt`.
2. Set `APP_NAME`, `APP_VERSION`, `APP_ICON` and `APP_DESCRIPTION` in `lib/settings.py`.
3. Replace `images/logo.svg` and `images/logo_icon.svg` (the icon is also the browser tab icon).
4. Adjust colours and fonts in `.streamlit/config.toml` (see **Theme & branding**).
5. Replace `static/home.html` with your own landing content.
6. Remove the sample pages you don't need from `app_pages/samples/` **and** from `app_pages/menu.py`.
7. Add your own pages (see **Navigation & pages**).
8. Run `streamlit run app.py`; the first run asks you to create the admin account.
""")

with st.container(horizontal=True):
    st.page_link("app_pages/docs/navigation_page.py", label="Next: Navigation & pages", icon=icons.NAVIGATION_ICON)
