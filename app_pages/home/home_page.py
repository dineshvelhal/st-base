import logging
from pathlib import Path

import streamlit as st

from lib import settings
from lib.icons import (HOME_ICON, WIDGETS_ICON, LAYOUT_ICON, TABLE_ICON, CHART_ICON, DIAGRAM_ICON, CRUD_ICON,
                       CHAT_ICON, OVERVIEW_ICON, NAVIGATION_ICON, THEME_ICON)
from lib.st_lib import page_header
from lib.user_lib import get_current_user_name

LOG = logging.getLogger("home_page")

page_header(f"Welcome to {settings.APP_NAME}", HOME_ICON, f"Signed in as {get_current_user_name()}")

# Streamlit 1.68 needs a Path object to load a local file; a plain string is treated as HTML.
st.html(Path("static/home.html"))

st.space("small")
st.markdown("##### Explore the samples")
with st.grid(columns="auto", min_column_width=220, gap="medium", border=True):
    st.page_link("app_pages/samples/widgets_page.py", label="Widgets", icon=WIDGETS_ICON)
    st.page_link("app_pages/samples/layout_page.py", label="Layout", icon=LAYOUT_ICON)
    st.page_link("app_pages/samples/data_page.py", label="Data", icon=TABLE_ICON)
    st.page_link("app_pages/samples/charts_page.py", label="Charts (ECharts)", icon=CHART_ICON)
    st.page_link("app_pages/samples/diagrams_page.py", label="Diagrams (Mermaid)", icon=DIAGRAM_ICON)
    st.page_link("app_pages/samples/crud_page.py", label="Forms & CRUD", icon=CRUD_ICON)
    st.page_link("app_pages/samples/chat_page.py", label="Chat", icon=CHAT_ICON)

st.space("small")
st.markdown("##### Read the docs")
with st.grid(columns="auto", min_column_width=220, gap="medium", border=True):
    st.page_link("app_pages/docs/overview_page.py", label="Overview", icon=OVERVIEW_ICON)
    st.page_link("app_pages/docs/navigation_page.py", label="Navigation & pages", icon=NAVIGATION_ICON)
    st.page_link("app_pages/docs/theming_page.py", label="Theme & branding", icon=THEME_ICON)
