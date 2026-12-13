"""Docs: reference for the lib/ helper modules, generated from the code's own signatures and docstrings."""
import streamlit as st

from lib import demo_lib, docs_lib, icons, json_store, sample_data, settings, st_lib, user_lib
from lib.docs_lib import api_reference, module_constants
from lib.st_lib import page_header

page_header("Helper reference", icons.API_ICON,
            "The shared code in `lib/`. Signatures and descriptions below are read from the source, so they always "
            "match the current code.")

st.markdown("""
Pages import from `lib/` instead of repeating code. Use these helpers in new pages so every page looks and behaves
the same: `page_header` for titles, `show_*` for messages, `confirm_dialog` for destructive actions.
""")

st_tab, user_tab, store_tab, settings_tab, icons_tab, demo_tab = st.tabs(
    ["st_lib", "user_lib", "json_store", "settings", "icons", "demo, docs & sample data"],
    key="helpers_tab", bind="query-params")

with st_tab:
    st.markdown("**`lib/st_lib.py`**: page setup, sidebar, messages, headings and dialogs.")
    st.code('''from lib.st_lib import page_header, show_success, confirm_dialog

page_header("Projects", icons.CRUD_ICON, "All active projects")
if st.button("Delete"):
    confirm_dialog("Delete project", "Delete **Apollo**?", on_confirm=lambda: store.delete(pid),
                   confirm_label="Delete")''', language="python")
    api_reference(st_lib)

with user_tab:
    st.markdown("**`lib/user_lib.py`**: user store, password hashing and current-user helpers. See also the "
                "**Users & roles** page.")
    api_reference(user_lib)

with store_tab:
    st.markdown("**`lib/json_store.py`**: a small record store over a JSON file in `workspace/`. Each record is a "
                "dict with an auto-generated `id`. Writes are atomic (write to a temp file, then rename).")
    st.code('''from lib.json_store import JsonStore

store = JsonStore("projects.json")          # -> workspace/projects.json
new = store.add({"name": "Apollo", "status": "Open"})
store.update(new["id"], {"status": "Done"})
for record in store.all():
    st.write(record)
store.delete(new["id"])''', language="python")
    st.caption("Fine for samples and small internal tools with few concurrent writers; switch to a database "
               "(for example with `st.connection`) as the app grows.")
    api_reference(json_store)

with settings_tab:
    st.markdown("**`lib/settings.py`**: constants to change first in a new project. Current values:")
    st.table({k: [str(v)] for k, v in module_constants(settings).items()}, hide_index=True)

with icons_tab:
    st.markdown("**`lib/icons.py`**: Material Symbols icon constants. Use them anywhere Streamlit accepts an icon "
                "(`icon=`, labels, markdown). Find more at "
                "[fonts.google.com/icons](https://fonts.google.com/icons?icon.style=Rounded) and add them as "
                "`NAME_ICON = \":material/icon_name:\"`.")
    with st.grid(columns="auto", min_column_width=210, gap="xsmall"):
        for name, value in module_constants(icons).items():
            st.markdown(f"{value} `{name}`")

with demo_tab:
    st.markdown("**`lib/demo_lib.py`**: the card used on the showcase pages (explainer, live demo, and the demo "
                "function's own source as *Show code*).")
    api_reference(demo_lib)
    st.divider()
    st.markdown("**`lib/docs_lib.py`**: used by these docs pages to show real files and generate this reference.")
    api_reference(docs_lib)
    st.divider()
    st.markdown("**`lib/sample_data.py`**: cached, deterministic datasets for the samples.")
    api_reference(sample_data)

with st.container(horizontal=True):
    st.page_link("app_pages/docs/theming_page.py", label="Previous: Theme & branding", icon=icons.THEME_ICON)
    st.space("stretch")
    st.page_link("app_pages/docs/development_page.py", label="Next: Development", icon=icons.TERMINAL_ICON)
