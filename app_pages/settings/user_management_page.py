import logging

import pandas as pd
import streamlit as st

from lib.icons import ADD_USER_ICON, REMOVE_USER_ICON, USERS_ICON
from lib.st_lib import confirm_dialog, page_header, show_error, toast_success
from lib.user_lib import (MIN_PASSWORD_LENGTH, USER_TYPES, add_user, get_all_user_names, get_current_user_name,
                          get_user_type, remove_user)

LOG = logging.getLogger("user_management_page")

page_header("User Management", USERS_ICON, "Add and remove users. Only admins can see this page.")

left, right = st.columns([3, 2], gap="large")

with left:
    st.markdown("##### Users")
    users = pd.DataFrame([{"User": u, "Role": get_user_type(u)} for u in get_all_user_names()])
    st.dataframe(users, hide_index=True)

with right:
    with st.container(border=True):
        st.markdown(f"##### {ADD_USER_ICON} Add user")
        with st.form("add_user_form", clear_on_submit=True, border=False):
            username = st.text_input("Username")
            password = st.text_input(f"Password (min {MIN_PASSWORD_LENGTH} characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            user_type = st.segmented_control("Role", USER_TYPES, default="STANDARD", required=True)
            if st.form_submit_button("Add user", type="primary", icon=ADD_USER_ICON):
                if password != confirm:
                    show_error("Passwords do not match.")
                else:
                    try:
                        add_user(username, password, user_type)
                        toast_success(f"User '{username}' added")
                        st.rerun()
                    except ValueError as e:
                        show_error(str(e))

    with st.container(border=True):
        st.markdown(f"##### {REMOVE_USER_ICON} Remove user")
        removable = [u for u in get_all_user_names() if u != get_current_user_name()]
        if not removable:
            st.caption("No other users to remove.")
        else:
            selected = st.selectbox("User", removable, format_func=lambda u: f"{u} ({get_user_type(u)})")
            if st.button("Remove user", icon=REMOVE_USER_ICON):
                confirm_dialog(
                    "Remove user",
                    f"Do you really want to **remove** user **{selected}**? This cannot be undone.",
                    on_confirm=lambda: remove_user(selected),
                    confirm_label="Remove",
                )
