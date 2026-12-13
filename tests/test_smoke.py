"""Smoke tests: every page renders for each role without raising.

Run from the project root:  python -m pytest tests
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from lib import settings, user_lib

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT = 30

SAMPLE_PAGES = [
    "app_pages/home/home_page.py",
    "app_pages/docs/overview_page.py",
    "app_pages/docs/navigation_page.py",
    "app_pages/docs/auth_page.py",
    "app_pages/docs/theming_page.py",
    "app_pages/docs/helpers_page.py",
    "app_pages/docs/development_page.py",
    "app_pages/samples/widgets_page.py",
    "app_pages/samples/layout_page.py",
    "app_pages/samples/data_page.py",
    "app_pages/samples/charts_page.py",
    "app_pages/samples/diagrams_page.py",
    "app_pages/samples/crud_page.py",
    "app_pages/samples/chat_page.py",
]
ADMIN_PAGES = ["app_pages/settings/user_management_page.py"]


@pytest.fixture(autouse=True)
def temp_user_store(tmp_path, monkeypatch):
    """Isolate the user store and workspace so tests never touch real data."""
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(settings, "USERS_FILE", tmp_path / "users.toml")
    user_lib.add_user("admin", "admin-password", "ADMIN")
    user_lib.add_user("std", "std-password", "STANDARD")
    user_lib.add_user("guest", "guest-password", "GUEST")


def app_as(username: str | None, user_type: str | None) -> AppTest:
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=TIMEOUT)
    at.session_state["CURRENT_USER_NAME"] = username
    at.session_state["CURRENT_USER_TYPE"] = user_type
    return at.run()


def test_password_hashing():
    h = user_lib.hash_password("secret-pass")
    assert h.startswith("pbkdf2_sha256$")
    assert user_lib.verify_password("secret-pass", h)
    assert not user_lib.verify_password("wrong-pass", h)
    assert user_lib.hash_password("secret-pass") != h  # salted


def test_user_store():
    assert user_lib.authenticate_user("admin", "admin-password")
    assert not user_lib.authenticate_user("admin", "nope")
    assert user_lib.get_user_type("guest") == "GUEST"
    with pytest.raises(ValueError):
        user_lib.add_user("admin", "whatever123", "STANDARD")
    with pytest.raises(ValueError):
        user_lib.remove_user("admin")  # last admin
    user_lib.remove_user("std")
    assert user_lib.get_user_type("std") is None


def test_login_page_when_logged_out():
    at = app_as(None, None)
    assert not at.exception
    assert any("Login" in s.value for s in at.subheader)


def test_first_run_shows_create_admin(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "USERS_FILE", tmp_path / "empty.toml")
    at = app_as(None, None)
    assert not at.exception
    assert any("Create admin" in s.value for s in at.subheader)


def test_login_flow():
    at = app_as(None, None)
    at.text_input(key="login_username").input("admin")
    at.text_input(key="login_password").input("admin-password")
    at.button[0].click().run()
    assert at.session_state["CURRENT_USER_TYPE"] == "ADMIN"


@pytest.mark.parametrize("user,role", [("admin", "ADMIN"), ("std", "STANDARD"), ("guest", "GUEST")])
@pytest.mark.parametrize("page", SAMPLE_PAGES)
def test_sample_pages_render(user, role, page):
    at = app_as(user, role)
    at.switch_page(page).run()
    assert not at.exception, [e.value for e in at.exception]


def test_home_page_loads_html_file():
    at = app_as("std", "STANDARD")
    assert any("baseline for new Streamlit apps" in h.value for h in at.html)


@pytest.mark.parametrize("page", ["app_pages/samples/widgets_page.py", "app_pages/samples/layout_page.py",
                                  "app_pages/samples/data_page.py", "app_pages/samples/charts_page.py",
                                  "app_pages/samples/diagrams_page.py"])
def test_showcase_code_samples_are_extracted(page):
    """Each demo card shows its own source; make sure the extraction works under Streamlit's script runner."""
    at = app_as("std", "STANDARD")
    at.switch_page(page).run()
    code_blocks = [c.value for c in at.code if c.language == "python"]  # demo sources, not other code shown
    assert len(code_blocks) >= 10
    assert all("st." in c for c in code_blocks)
    # the demo function's own def line is stripped, so no block is indented at its first line
    assert all(not c.startswith((" ", "\t")) for c in code_blocks)


def test_helper_reference_is_complete():
    """Every public helper (including @st.cache_* ones) is listed and has a docstring."""
    at = app_as("std", "STANDARD")
    at.switch_page("app_pages/docs/helpers_page.py").run()
    signatures = " ".join(c.value for c in at.code)
    for name in ["setup_logging", "page_header", "confirm_dialog", "add_user", "JsonStore", "monthly_sales"]:
        assert name in signatures, name
    assert not [m for m in at.markdown if m.value == "_No docstring._"]


@pytest.mark.parametrize("page", ADMIN_PAGES)
def test_admin_pages_render(page):
    at = app_as("admin", "ADMIN")
    at.switch_page(page).run()
    assert not at.exception, [e.value for e in at.exception]
