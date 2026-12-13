"""Docs: running, testing, logging, dependencies and deployment."""
import streamlit as st

from lib import icons, settings
from lib.st_lib import page_header

page_header("Development", icons.TERMINAL_ICON, "Running the app, tests, logging and deployment.")

st.markdown("##### Run locally")
st.code("""python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
streamlit run app.py                 # or .\\run.ps1 (port 8000) / ./run.sh""", language="powershell")
st.markdown("""
Streamlit reloads when you save a page file; click **Rerun** or press **R** in the browser if it asks. On the first
run with no users, the login page asks you to create the admin account.
""")

st.markdown("##### Dependencies")
st.markdown(f"""
- `requirements.txt`: runtime packages (Streamlit {st.__version__}, `tomli-w`). Pin exact versions.
- `requirements-dev.txt`: adds `pytest`; it includes `requirements.txt`.
- Add a package: `pip install <name>`, then add `<name> == <version>` to `requirements.txt`.
""")

st.markdown("##### Tests")
st.markdown("""
`tests/test_smoke.py` uses Streamlit's **AppTest**, which runs the app without a browser:

- Every page in `SAMPLE_PAGES` is rendered for the Admin, Standard and Guest roles, and `ADMIN_PAGES` for Admin.
  A test fails if a page raises an exception.
- Login, first-run admin creation, password hashing and the user store are tested directly.
- Each test uses a temporary users file, so real accounts are never touched.

**When you add a page, add its path to `SAMPLE_PAGES` or `ADMIN_PAGES`.**
""")
st.code("python -m pytest tests -q", language="powershell")
st.markdown("Pattern for testing your own page's behaviour:")
st.code('''from streamlit.testing.v1 import AppTest

at = AppTest.from_file("app.py")
at.session_state["CURRENT_USER_NAME"] = "admin"
at.session_state["CURRENT_USER_TYPE"] = "ADMIN"
at.run()
at.switch_page("app_pages/reports/sales_page.py").run()

at.text_input(key="search").input("north").run()
assert not at.exception
assert "North" in at.markdown[0].value''', language="python")
st.caption("AppTest checks logic, not appearance: charts, diagrams and the theme still need a look in the browser.")

st.markdown("##### Logging")
st.markdown(f"""
- Configured once per process by `setup_logging()` (`lib/st_lib.py`) with `LOG_LEVEL = "{settings.LOG_LEVEL}"`
  and `LOG_FORMAT` from `lib/settings.py`. Output goes to the terminal running Streamlit.
- Each page creates its own logger: `LOG = logging.getLogger("sales_page")`.
- `app.py` logs every page switch, and the `show_*` message helpers log what they display.
""")

st.markdown("##### Conventions")
st.markdown("""
- One page per file, named `<name>_page.py`, in a folder per menu section.
- Start every page with `page_header(...)`, and take icons from `lib/icons.py`.
- Keep logic in `lib/`, and keep pages focused on layout and interaction.
- Load data in functions decorated with `@st.cache_data` (data) or `@st.cache_resource` (clients, connections).
- Give widgets explicit `key=`s when other code reads or resets them.
- Store secrets in `.streamlit/secrets.toml` (git-ignored) and read them with `st.secrets`.
""")

st.markdown("##### Deployment checklist")
with st.container(border=True):
    st.markdown(f"""
- Set `APP_VERSION` in `lib/settings.py`.
- Provide `.streamlit/secrets.toml` on the server (it isn't in git), or let the first run create the admin.
- Make `{settings.WORKSPACE}/` and the users file writable and persistent (for example a mounted volume in Docker).
- Serve over HTTPS behind a reverse proxy; `run.sh` binds to `0.0.0.0:8000`.
- Keep `[client] toolbarMode = "minimal"` so viewers don't see developer options.
""")

with st.container(horizontal=True):
    st.page_link("app_pages/docs/helpers_page.py", label="Previous: Helper reference", icon=icons.API_ICON)
