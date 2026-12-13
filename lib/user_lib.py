"""Local user store and session helpers.

Users are kept in a TOML file (``settings.USERS_FILE``, by default ``.streamlit/secrets.toml``)
under three sections, one per role::

    [ADMIN_USERS]
    admin = "pbkdf2_sha256$600000$<salt hex>$<hash hex>"

    [STANDARD_USERS]
    [GUEST_USERS]

The file is read directly (not through ``st.secrets``) so changes made by the
User Management page are visible immediately.
"""
import hashlib
import hmac
import logging
import secrets
import tomllib
from typing import Literal

import streamlit as st
import tomli_w

from lib import settings

LOG = logging.getLogger(__name__)

USER_TYPE = Literal["ADMIN", "STANDARD", "GUEST"]
USER_TYPES: tuple[USER_TYPE, ...] = ("ADMIN", "STANDARD", "GUEST")
SECTION_MAP: dict[str, str] = {
    "ADMIN": "ADMIN_USERS",
    "STANDARD": "STANDARD_USERS",
    "GUEST": "GUEST_USERS",
}
MIN_PASSWORD_LENGTH = 8

_HASH_ALGO = "pbkdf2_sha256"
_HASH_ITERATIONS = 600_000

_SESSION_USER_NAME = "CURRENT_USER_NAME"
_SESSION_USER_TYPE = "CURRENT_USER_TYPE"


# ---------------------------------------------------------------- hashing

def hash_password(password: str, salt: str | None = None, iterations: int = _HASH_ITERATIONS) -> str:
    """Return a salted PBKDF2-SHA256 hash string: ``algo$iterations$salt$hash``."""
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), iterations)
    return f"{_HASH_ALGO}${iterations}${salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Check a password against a hash produced by :func:`hash_password`."""
    try:
        algo, iterations, salt, _ = stored_hash.split("$")
    except ValueError:
        return False
    if algo != _HASH_ALGO:
        return False
    return hmac.compare_digest(hash_password(password, salt, int(iterations)), stored_hash)


# ---------------------------------------------------------------- user store

def _load_store() -> dict:
    if settings.USERS_FILE.exists():
        with settings.USERS_FILE.open("rb") as f:
            return tomllib.load(f)
    return {}


def _save_store(data: dict) -> None:
    settings.USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with settings.USERS_FILE.open("wb") as f:
        tomli_w.dump(data, f)


def get_user_names(user_type: USER_TYPE) -> list[str]:
    """All user names of one role."""
    return list(_load_store().get(SECTION_MAP[user_type], {}).keys())


def get_all_user_names() -> list[str]:
    """All user names across every role, admins first."""
    store = _load_store()
    return [name for t in USER_TYPES for name in store.get(SECTION_MAP[t], {})]


def no_users_exist() -> bool:
    """True on first run, before any user (in particular an admin) has been created."""
    return not get_user_names("ADMIN")


def get_user_type(username: str) -> USER_TYPE | None:
    """Role of ``username`` ("ADMIN", "STANDARD" or "GUEST"), or None if the user doesn't exist."""
    store = _load_store()
    for t in USER_TYPES:
        if username in store.get(SECTION_MAP[t], {}):
            return t
    return None


def add_user(username: str, password: str, user_type: USER_TYPE) -> None:
    """Add a user. Raises ValueError on invalid input or duplicates."""
    username = username.strip()
    if not username:
        raise ValueError("Username cannot be empty")
    if username in get_all_user_names():
        raise ValueError(f"User '{username}' already exists")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters long")

    data = _load_store()
    data.setdefault(SECTION_MAP[user_type], {})[username] = hash_password(password)
    _save_store(data)
    LOG.info(f"Added {user_type} user '{username}'")


def remove_user(username: str) -> None:
    """Remove a user. Refuses to remove the last admin."""
    user_type = get_user_type(username)
    if user_type is None:
        raise ValueError(f"User '{username}' does not exist")
    if user_type == "ADMIN" and len(get_user_names("ADMIN")) == 1:
        raise ValueError("Cannot remove the last admin user")

    data = _load_store()
    section = SECTION_MAP[user_type]
    del data[section][username]
    _save_store(data)
    LOG.info(f"Removed {user_type} user '{username}'")


def authenticate_user(username: str, password: str) -> bool:
    """True if the user exists and the password matches the stored hash."""
    user_type = get_user_type(username)
    if user_type is None:
        return False
    stored = _load_store()[SECTION_MAP[user_type]][username]
    return verify_password(password, stored)


# ---------------------------------------------------------------- session

def set_current_user(username: str | None, user_type: USER_TYPE | None) -> None:
    """Mark a user as logged in for this browser session. Call st.rerun() afterwards to rebuild the menu."""
    st.session_state[_SESSION_USER_NAME] = username
    st.session_state[_SESSION_USER_TYPE] = user_type


def logout_current_user() -> None:
    """Clear the logged-in user from this session. Call st.rerun() afterwards to show the login page."""
    set_current_user(None, None)


def get_current_user_name() -> str | None:
    """Name of the logged-in user, or None."""
    return st.session_state.get(_SESSION_USER_NAME)


def get_current_user_type() -> USER_TYPE | None:
    """Role of the logged-in user, or None when nobody is logged in."""
    return st.session_state.get(_SESSION_USER_TYPE)


def no_user_logged_in() -> bool:
    """True when nobody is logged in in this session."""
    return get_current_user_name() is None


def current_user_is_admin() -> bool:
    """True if the logged-in user has the ADMIN role."""
    return get_current_user_type() == "ADMIN"


def current_user_is_standard() -> bool:
    """True if the logged-in user has the STANDARD role."""
    return get_current_user_type() == "STANDARD"


def current_user_is_guest() -> bool:
    """True if the logged-in user has the GUEST (read-only) role."""
    return get_current_user_type() == "GUEST"
