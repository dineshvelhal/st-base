"""Common Streamlit helpers: page setup, sidebar, messages, headings and dialogs."""
import logging
from collections.abc import Callable

import streamlit as st

from lib import settings
from lib.icons import ERROR_ICON, INFO_ICON, LOGOUT_ICON, SUCCESS_ICON, WARNING_ICON, CHECK_ICON, CANCEL_ICON
from lib.user_lib import get_current_user_name, get_current_user_type, logout_current_user, no_user_logged_in

LOG = logging.getLogger(__name__)


@st.cache_resource
def setup_logging() -> None:
    """Configure logging once per process (cache_resource stops it re-running on every rerun)."""
    logging.basicConfig(level=settings.LOG_LEVEL, format=settings.LOG_FORMAT,
                        handlers=[logging.StreamHandler()], force=True)
    LOG.info(f"{settings.APP_NAME} v{settings.APP_VERSION} starting")


def configure_page() -> None:
    """Page title, icon, layout and the top-right menu. Must be the first Streamlit call of each run.

    With ``client.toolbarMode = "minimal"`` the top-right menu is only shown when it has items set here.
    Having the "About" item keeps the menu visible, and with it Streamlit's built-in Light/Dark/System
    theme picker (Settings), which switches instantly without losing the session.
    """
    st.set_page_config(
        page_title=settings.APP_NAME,
        page_icon=settings.APP_ICON,
        layout="wide",
        menu_items={"About": f"**{settings.APP_NAME}** v{settings.APP_VERSION}\n\n{settings.APP_DESCRIPTION}"
                             f"\n\nDeveloped by **{settings.APP_AUTHOR}**"},
    )


def configure_sidebar() -> None:
    """App logo (native st.logo) plus the current-user box and version in the sidebar."""
    st.logo(settings.LOGO_IMAGE, icon_image=settings.LOGO_ICON_IMAGE, size=settings.LOGO_SIZE,
            icon_size=settings.LOGO_ICON_SIZE)

    with st.sidebar:
        if not no_user_logged_in():
            with st.container(horizontal=True, horizontal_alignment="distribute",
                              vertical_alignment="center", border=True):
                st.badge(f"{get_current_user_name()} · {get_current_user_type().title()}", color="primary")
                if st.button("Logout", icon=LOGOUT_ICON, type="tertiary"):
                    LOG.info(f"User '{get_current_user_name()}' logged out")
                    logout_current_user()
                    st.rerun()
        st.caption(f"Version {settings.APP_VERSION}")


def page_footer() -> None:
    """Author credit pinned to the bottom of the window with st.bottom (called from app.py after the page runs).

    The name links to ``settings.APP_AUTHOR_URL`` when it is set. Nothing is shown without an author.
    st.bottom is shared with st.chat_input, so on a chat page the credit sits beside the message box.
    """
    if not settings.APP_AUTHOR:
        return
    author = settings.APP_AUTHOR
    if settings.APP_AUTHOR_URL:
        author = f"[{author}]({settings.APP_AUTHOR_URL})"
    # Streamlit paints the theme's page colour on the first child of .stBottom. Layering a translucent
    # tint over it (instead of replacing it) gives a distinct band in both light and dark mode, and it
    # stays right when the user switches theme (st.context.theme can lag behind a theme switch).
    st.html("""<style>
      .stBottom > div {
        background-image: linear-gradient(rgba(128, 138, 160, 0.12), rgba(128, 138, 160, 0.12));
        border-top: 1px solid rgba(128, 138, 160, 0.25);
      }
      /* Streamlit pads the bottom area 1rem above and 2rem below; halve its height for a one-line footer. */
      [data-testid="stBottomBlockContainer"] {
        padding-top: 0.5rem;
        padding-bottom: 0.5rem;
      }
    </style>""")
    with st.bottom:
        with st.container(horizontal=True, horizontal_alignment="center"):
            st.caption(f"Developed by {author}")


def track_page_switch(page_title: str) -> None:
    """Log when the user moves to another page (replaces affirm's per-page set_current_page)."""
    previous = st.session_state.get("current_page")
    if previous != page_title:
        LOG.info(f"Page switch: [{previous}] -> [{page_title}]")
        st.session_state["current_page"] = page_title


# ---------------------------------------------------------------- messages

def show_info(message: str) -> None:
    """Blue info box with the standard icon; also logged at INFO level."""
    st.info(message, icon=INFO_ICON)
    LOG.info(message)


def show_warning(message: str) -> None:
    """Yellow warning box with the standard icon; also logged at WARNING level."""
    st.warning(message, icon=WARNING_ICON)
    LOG.warning(message)


def show_error(message: str) -> None:
    """Red error box with the standard icon; also logged at ERROR level."""
    st.error(message, icon=ERROR_ICON)
    LOG.error(message)


def show_success(message: str) -> None:
    """Green success box with the standard icon. Disappears on st.rerun(); use toast_success() then."""
    st.success(message, icon=SUCCESS_ICON)
    LOG.info(message)


def toast_success(message: str) -> None:
    """Non-blocking success message that survives an st.rerun()."""
    st.toast(message, icon=SUCCESS_ICON)
    LOG.info(message)


# ---------------------------------------------------------------- headings

def page_header(title: str, icon: str, caption: str | None = None) -> None:
    """Standard page heading used by every page."""
    st.subheader(f"{icon} {title}", divider="blue")
    if caption:
        st.caption(caption)


def h4(text: str) -> None:
    """Level-4 markdown heading, for sections within a page."""
    st.markdown(f"#### {text}")


def h5(text: str) -> None:
    """Level-5 markdown heading, for sub-sections and card titles."""
    st.markdown(f"##### {text}")


def h6(text: str) -> None:
    """Level-6 markdown heading, for small labels."""
    st.markdown(f"###### {text}")


# ---------------------------------------------------------------- dialogs

def confirm_dialog(title: str, message: str, on_confirm: Callable[[], None],
                   confirm_label: str = "Yes", icon: str = WARNING_ICON) -> None:
    """Open a modal Yes/No dialog; ``on_confirm`` runs only when the user clicks Yes."""

    def _body():
        st.markdown(message)
        with st.container(horizontal=True, horizontal_alignment="right"):
            no_clicked = st.button("No", icon=CANCEL_ICON, type="secondary")
            yes_clicked = st.button(confirm_label, icon=CHECK_ICON, type="primary")
        if yes_clicked:
            try:
                on_confirm()
            except Exception as e:  # keep the dialog open and show what went wrong
                show_error(str(e))
                return
            st.rerun()
        elif no_clicked:
            st.rerun()

    st.dialog(title, icon=icon, dismissible=True)(_body)()
