import logging

import streamlit as st

from lib import settings
from lib.icons import ADMIN_ICON, LOGIN_ICON
from lib.st_lib import page_header, show_error, show_info
from lib.user_lib import (MIN_PASSWORD_LENGTH, add_user, authenticate_user, get_user_type, no_users_exist,
                          set_current_user)

LOG = logging.getLogger("login_page")


def first_run_setup():
    """Shown once, while the user store has no admin: create the first admin account."""
    page_header("Create admin account", ADMIN_ICON, f"First run of {settings.APP_NAME}: no users exist yet.")
    show_info(f"The account is stored in `{settings.USERS_FILE}`, which is excluded from git.")
    with st.form("create_admin_form", width=420):
        username = st.text_input("Admin username", value="admin")
        password = st.text_input(f"Password (min {MIN_PASSWORD_LENGTH} characters)", type="password")
        confirm = st.text_input("Confirm password", type="password")
        if st.form_submit_button("Create admin", type="primary", icon=ADMIN_ICON):
            if password != confirm:
                show_error("Passwords do not match.")
                return
            try:
                add_user(username, password, "ADMIN")
            except ValueError as e:
                show_error(str(e))
                return
            set_current_user(username.strip(), "ADMIN")
            st.rerun()


def login_form():
    page_header("Login", LOGIN_ICON, f"Sign in to {settings.APP_NAME}")
    with st.form("login_form", width=420, enter_to_submit=True):
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        if st.form_submit_button("Login", type="primary", icon=LOGIN_ICON):
            if authenticate_user(username, password):
                LOG.info(f"User '{username}' logged in")
                set_current_user(username, get_user_type(username))
                st.rerun()
            else:
                show_error("Invalid username or password")


if no_users_exist():
    first_run_setup()
else:
    login_form()
