"""Application entry point: `streamlit run app.py`."""
import streamlit as st

from app_pages.menu import pages_for_role
from lib.st_lib import configure_page, configure_sidebar, page_footer, setup_logging, track_page_switch
from lib.user_lib import get_current_user_type

setup_logging()
configure_page()
configure_sidebar()

page = st.navigation(pages_for_role(get_current_user_type()), position="sidebar", expanded=True)
track_page_switch(page.title)
page.run()
page_footer()
