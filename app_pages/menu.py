"""Page registry and role-based menus. Add new pages here."""
import streamlit as st

from lib import icons
from lib.user_lib import USER_TYPE

# ---------------------------------------------------------------- pages
# `help` is the tooltip shown when hovering the page in the navigation menu.
home_page = st.Page("app_pages/home/home_page.py", title="Home", icon=icons.HOME_ICON, default=True,
                    help="Welcome page with links to the samples and docs")
login_page = st.Page("app_pages/home/login_page.py", title="Login", icon=icons.LOGIN_ICON, default=True,
                     help="Sign in, or create the admin account on first run")

overview_page = st.Page("app_pages/docs/overview_page.py", title="Overview", icon=icons.OVERVIEW_ICON,
                        help="What st-base provides, project structure and how to start a new project")
navigation_doc_page = st.Page("app_pages/docs/navigation_page.py", title="Navigation & pages",
                              icon=icons.NAVIGATION_ICON,
                              help="How pages are registered, role-based menus and adding a page")
auth_doc_page = st.Page("app_pages/docs/auth_page.py", title="Users & roles", icon=icons.AUTH_ICON,
                        help="Login flow, roles, the user store and using the current user in pages")
theming_doc_page = st.Page("app_pages/docs/theming_page.py", title="Theme & branding", icon=icons.THEME_ICON,
                           help="Colours, light and dark modes, fonts, logo and app identity")
helpers_doc_page = st.Page("app_pages/docs/helpers_page.py", title="Helper reference", icon=icons.API_ICON,
                           help="Functions and classes in lib/, generated from the source")
development_doc_page = st.Page("app_pages/docs/development_page.py", title="Development", icon=icons.TERMINAL_ICON,
                               help="Running, testing, logging, conventions and deployment")

widgets_page = st.Page("app_pages/samples/widgets_page.py", title="Widgets", icon=icons.WIDGETS_ICON,
                       help="Inputs, buttons, files, forms and widget state, with code")
layout_page = st.Page("app_pages/samples/layout_page.py", title="Layout", icon=icons.LAYOUT_ICON,
                      help="Columns, containers, grid, tabs, overlays and loading states, with code")
data_page = st.Page("app_pages/samples/data_page.py", title="Data", icon=icons.TABLE_ICON,
                    help="Dataframes, column types, selections, editing, tables and metrics")
charts_page = st.Page("app_pages/samples/charts_page.py", title="Charts", icon=icons.CHART_ICON,
                      help="Interactive charts built with Apache ECharts (st.echarts_chart)")
diagrams_page = st.Page("app_pages/samples/diagrams_page.py", title="Diagrams", icon=icons.DIAGRAM_ICON,
                        help="Mermaid diagrams: flows, design, planning and data, with source")
crud_page = st.Page("app_pages/samples/crud_page.py", title="Forms & CRUD", icon=icons.CRUD_ICON,
                    help="Create, edit and delete records stored in a JSON file")
chat_page = st.Page("app_pages/samples/chat_page.py", title="Chat", icon=icons.CHAT_ICON,
                    help="Chat UI with streamed replies, ready to connect to an LLM")

user_management_page = st.Page("app_pages/settings/user_management_page.py", title="User Management",
                               icon=icons.USERS_ICON, help="Add and remove users (admins only)")


# ---------------------------------------------------------------- menus
def no_user_pages() -> dict:
    return {"": [login_page]}


def standard_and_guest_pages() -> dict:
    return {
        "Home": [home_page],
        "Samples": [widgets_page, layout_page, data_page, charts_page, diagrams_page, crud_page, chat_page],
        "Docs": [overview_page, navigation_doc_page, auth_doc_page, theming_doc_page, helpers_doc_page,
                 development_doc_page],
    }


def admin_pages() -> dict:
    return {
        **standard_and_guest_pages(),
        "Settings": [user_management_page],
    }


def pages_for_role(user_type: USER_TYPE | None) -> dict:
    """Menu for the logged-in user's role; login only when nobody is logged in."""
    if user_type == "ADMIN":
        return admin_pages()
    if user_type in ("STANDARD", "GUEST"):
        return standard_and_guest_pages()
    return no_user_pages()
