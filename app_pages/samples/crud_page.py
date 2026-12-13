"""Forms & CRUD sample: create, edit and delete records in a JSON file under workspace/."""
import datetime
import logging

import pandas as pd
import streamlit as st

from lib import icons
from lib.json_store import JsonStore
from lib.st_lib import confirm_dialog, page_header, show_error, show_warning, toast_success
from lib.user_lib import current_user_is_guest

LOG = logging.getLogger("crud_page")

STORE = JsonStore("sample_items.json")
STATUSES = ["Open", "In progress", "Done"]
read_only = current_user_is_guest()

page_header("Forms & CRUD", icons.CRUD_ICON, f"Records are stored in `{STORE.path}`.")
if read_only:
    show_warning("As a **guest user** you can view records but not change them.")


def item_form(form_key: str, item: dict | None = None) -> dict | None:
    """Render the add/edit form; returns the field values when submitted and valid."""
    item = item or {}
    with st.form(form_key, clear_on_submit=item == {}, border=False):
        title = st.text_input("Title *", value=item.get("title", ""))
        c1, c2 = st.columns(2)
        status = c1.selectbox("Status", STATUSES, index=STATUSES.index(item.get("status", "Open")))
        due = c2.date_input("Due date", value=datetime.date.fromisoformat(item["due"]) if item.get("due")
                            else datetime.date.today())
        description = st.text_area("Description", value=item.get("description", ""), height=90)
        submitted = st.form_submit_button("Save", type="primary", icon=icons.SAVE_ICON, disabled=read_only)
    if submitted:
        if not title.strip():
            show_error("Title is required.")
            return None
        return {"title": title.strip(), "status": status, "due": due.isoformat(), "description": description}
    return None


@st.dialog("Edit record", icon=icons.EDIT_ICON, width="medium")
def edit_dialog(item: dict):
    values = item_form(f"edit_form_{item['id']}", item)
    if values:
        STORE.update(item["id"], values)
        toast_success(f"Updated '{values['title']}'")
        st.rerun()


records = STORE.all()
list_col, form_col = st.columns([3, 2], gap="large")

with form_col:
    with st.container(border=True):
        st.markdown(f"##### {icons.ADD_ICON} New record")
        values = item_form("add_form")
        if values:
            new = STORE.add(values)
            toast_success(f"Added '{new['title']}'")
            st.rerun()

with list_col:
    status_filter = st.segmented_control("Status", STATUSES, selection_mode="multi", default=STATUSES,
                                         key="crud_status_filter", persist_state="session")
    shown = [r for r in records if r["status"] in status_filter]
    if not shown:
        st.caption("No records to show.")
    else:
        df = pd.DataFrame(shown)
        event = st.dataframe(
            df, hide_index=True, on_select="rerun", selection_mode="single-row",
            column_order=["title", "status", "due", "description"],
            column_config={
                "title": "Title",
                "status": st.column_config.SelectboxColumn("Status", options=STATUSES),
                "due": st.column_config.DateColumn("Due", format="DD MMM YYYY"),
                "description": st.column_config.TextColumn("Description", width="large"),
            },
        )
        rows = event.selection.rows
        selected = shown[rows[0]] if rows else None
        with st.container(horizontal=True):
            if st.button("Edit", icon=icons.EDIT_ICON, disabled=read_only or not selected):
                edit_dialog(selected)
            if st.button("Delete", icon=icons.DELETE_ICON, disabled=read_only or not selected):
                confirm_dialog("Delete record",
                               f"Delete **{selected['title']}**? This cannot be undone.",
                               on_confirm=lambda: STORE.delete(selected["id"]),
                               confirm_label="Delete", icon=icons.DELETE_ICON)
        st.caption("Select a row to edit or delete it.")
