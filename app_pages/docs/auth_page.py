"""Docs: login, roles, the user store and how pages use the current user."""
import streamlit as st

from lib import icons, settings, user_lib
from lib.st_lib import page_header

page_header("Users & roles", icons.AUTH_ICON, "How login works, what each role can do, and how to use it in pages.")

st.markdown("""
st-base ships with a simple **local login**: user accounts live in a TOML file on the server, passwords are stored
as salted hashes, and the logged-in user is kept in Streamlit's session state for the browser tab.
""")

st.markdown("##### Roles")
st.markdown("""
| Role | Menu | Typical use |
|---|---|---|
| **ADMIN** | Everything, plus **Settings → User Management** | Manage users and configuration. The app always keeps at least one admin. |
| **STANDARD** | Home, Samples, Docs | Normal users who can create and change data. |
| **GUEST** | Same menu as Standard | Read-only users. Pages check `current_user_is_guest()` and disable saving (see **Forms & CRUD**). |
| *(not logged in)* | Login only | |
""")

st.markdown("##### Login lifecycle")
st.mermaid_chart("""
sequenceDiagram
    actor U as User
    participant L as login_page.py
    participant UL as lib/user_lib.py
    participant F as secrets.toml
    participant A as app.py
    alt no admin exists yet
        L->>U: "Create admin account" form
        U->>L: username + password
        L->>UL: add_user(..., "ADMIN")
        UL->>F: write salted hash
    else normal login
        U->>L: username + password
        L->>UL: authenticate_user()
        UL->>F: read hash, verify
    end
    L->>UL: set_current_user(name, role)
    L->>A: st.rerun()
    A->>A: pages_for_role(role) builds the menu
""", alt="Sequence of the first-run and normal login flows")

st.markdown("##### Where users are stored")
st.markdown(f"""
- File: **`{settings.USERS_FILE}`**, set by `USERS_FILE` in `lib/settings.py`, or by the `APP_USERS_FILE`
  environment variable (the tests use this to work on a temporary file). It is git-ignored.
- One section per role: `[ADMIN_USERS]`, `[STANDARD_USERS]`, `[GUEST_USERS]`, mapping username → hash.
- Hash format: `pbkdf2_sha256$<iterations>$<salt>$<hash>`, using PBKDF2-SHA256 with {user_lib._HASH_ITERATIONS:,}
  iterations and a random salt per user. Checked in constant time with `hmac.compare_digest`.
- The file is read directly on each check (not through `st.secrets`), so changes made on the User Management page
  apply immediately.
""")
st.code("""[ADMIN_USERS]
admin = "pbkdf2_sha256$600000$9f1c...$4be2..."

[STANDARD_USERS]
asha = "pbkdf2_sha256$600000$...$..."

[GUEST_USERS]""", language="toml")
st.caption("To create a hash by hand: "
           "`python -c \"from lib.user_lib import hash_password; print(hash_password('secret-pass'))\"`")

st.markdown("##### Using the current user in a page")
st.code('''from lib.user_lib import (get_current_user_name, get_current_user_type,
                          current_user_is_admin, current_user_is_guest)

st.write(f"Hello {get_current_user_name()} ({get_current_user_type()})")

# Read-only for guests
read_only = current_user_is_guest()
st.button("Save", disabled=read_only)

# Hard stop for admin-only content
if not current_user_is_admin():
    st.error("Admins only")
    st.stop()''', language="python")
st.markdown("""
The current user is stored in `st.session_state["CURRENT_USER_NAME"]` and `["CURRENT_USER_TYPE"]`. Session state
belongs to one browser tab: refreshing the page starts a new session, so the user logs in again.
""")

st.markdown("##### Security notes")
with st.container(border=True):
    st.markdown("""
- Local login suits internal tools and prototypes. For company-wide apps, prefer single sign-on with
  Streamlit's built-in OIDC support (`st.login()`, `st.user`, `st.logout()`), configured under `[auth]` in
  `secrets.toml`. Keep `pages_for_role()` and map the identity provider's groups to roles.
- Serve the app over HTTPS in production so passwords aren't sent in clear text.
- Passwords must be at least `MIN_PASSWORD_LENGTH` = {n} characters (`lib/user_lib.py`).
- The last admin can't be removed, and admins can't remove themselves from the User Management page.
""".replace("{n}", str(user_lib.MIN_PASSWORD_LENGTH)))

with st.container(horizontal=True):
    st.page_link("app_pages/docs/navigation_page.py", label="Previous: Navigation & pages",
                 icon=icons.NAVIGATION_ICON)
    st.space("stretch")
    st.page_link("app_pages/docs/theming_page.py", label="Next: Theme & branding", icon=icons.THEME_ICON)
