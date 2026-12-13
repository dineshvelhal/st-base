"""Layout showcase: arranging elements with columns, containers, grids, tabs, overlays and status elements."""
import logging
import time

import streamlit as st

from lib import icons
from lib.demo_lib import demo, section_intro
from lib.st_lib import page_header

LOG = logging.getLogger("layout_page")

page_header("Layout", icons.LAYOUT_ICON,
            "Layout elements decide *where* things go. Each card explains a layout tool, shows it live, and has a "
            "**Show code** section with the exact code.")

with st.expander("Choosing a layout: quick guide", icon=icons.DOCS_ICON):
    st.markdown("""
| You want… | Use |
|---|---|
| A fixed side-by-side split (form + preview, 2/3 + 1/3) | `st.columns` |
| A row of natural-width items (toolbar, buttons, badges) | `st.container(horizontal=True)` |
| Repeated cards that reflow with screen width | `st.grid` |
| A bordered or scrollable group of elements | `st.container(border=True, height=…)` |
| Alternative views of the same content | `st.tabs` / `st.segmented_control` |
| Optional detail the user can open | `st.expander` / `st.popover` |
| A focused task that blocks the page | `st.dialog` |
| Content that is being loaded or updated | `st.empty`, `st.skeleton`, `st.spinner`, `st.status` |

Layout elements nest freely: columns inside containers, containers inside tabs, and so on.
""")

cols_tab, cont_tab, grid_tab, tabs_tab, overlay_tab, progress_tab, spacing_tab = st.tabs(
    ["Columns", "Containers", "Grid", "Tabs & expanders", "Overlays", "Loading & progress", "Spacing & paging"],
    key="layout_tab", bind="query-params")


def card(label: str, value: str) -> None:
    """Small helper used by several demos below."""
    st.metric(label, value, border=True)


# ======================================================================== columns
with cols_tab:
    section_intro("`st.columns` splits the width into side-by-side areas. Pass a number for equal widths or a list "
                  "of ratios.")

    def columns_ratios():
        a, b, c = st.columns([2, 1, 1])
        a.info("**2** parts wide")
        b.info("**1** part")
        c.info("**1** part")

    demo("Ratios", "`st.columns([2, 1, 1])` gives the first column half the width. Write into a column with "
         "`with col:` or by calling methods on it (`col.write(...)`).",
         columns_ratios, api=["st.columns"])

    def columns_options():
        gap = st.segmented_control("gap", ["xsmall", "small", "medium", "large"], default="medium", key="l_gap",
                                   required=True)
        cols = st.columns(3, gap=gap, border=True, vertical_alignment="center", divider=False)
        cols[0].write("Short")
        cols[1].write("A much longer piece of text that wraps onto several lines to show vertical alignment.")
        cols[2].button("Centred", key="l_cbtn")

    demo("Gap, border & alignment", "`gap` sets the space between columns, `border=True` draws a card around each, "
         "and `vertical_alignment` lines up columns whose content has different heights.",
         columns_options, api=["gap", "border", "vertical_alignment"])

    def columns_divider():
        left, right = st.columns(2, divider=True)
        with left:
            st.markdown("**Before**")
            st.write("Legacy process with manual steps.")
        with right:
            st.markdown("**After**")
            st.write("Automated pipeline.")

    demo("Dividers", "`divider=True` draws a vertical rule between columns, which suits comparisons.",
         columns_divider, api=["divider"],
         tip="Columns stack vertically on narrow screens. Nest at most one level of columns inside columns.")

# ======================================================================== containers
with cont_tab:
    section_intro("`st.container` groups elements. It's invisible by default, but can add a border, a fixed "
                  "height with scrolling, or a horizontal flow.")

    def container_border_scroll():
        c1, c2 = st.columns(2)
        with c1.container(border=True):
            st.markdown("**Bordered card**")
            st.write("Groups related content visually.")
        with c2.container(border=True, height=140):
            for i in range(1, 11):
                st.write(f"Log line {i}")

    demo("Border & scrolling", "`border=True` makes a card. Setting `height=` in pixels makes the container scroll "
         "when its content is taller, which suits logs, long lists and chat history.",
         container_border_scroll, api=["border", "height"])

    def container_horizontal():
        with st.container(horizontal=True, vertical_alignment="center", border=True):
            st.text_input("Search", placeholder="Search…", label_visibility="collapsed", width=240, key="l_search")
            st.button("Filter", icon=icons.FILTER_ICON, key="l_filter")
            st.space("stretch")
            st.badge("12 results")
            st.button("New", type="primary", icon=icons.ADD_ICON, key="l_new")

    demo("Horizontal toolbar", "`horizontal=True` places children in a row at their natural width, unlike columns, "
         "which divide the width evenly. `st.space(\"stretch\")` pushes the following items to the right edge.",
         container_horizontal, api=["horizontal=True", "st.space"])

    def container_alignment():
        align = st.segmented_control("horizontal_alignment", ["left", "center", "right", "distribute"],
                                     default="distribute", key="l_align", required=True)
        with st.container(horizontal=True, horizontal_alignment=align, border=True):
            for label in ["One", "Two", "Three"]:
                st.button(label, key=f"l_al_{label}")

    demo("Alignment", "`horizontal_alignment` places the row's items left, centre or right, or spreads them out "
         "with `distribute`. `gap` controls the spacing between them.",
         container_alignment, api=["horizontal_alignment", "gap"])

    def container_width():
        st.container(border=True, width=300).write("`width=300`: fixed width")
        st.container(border=True, width="content").write("`width=\"content\"`: as wide as its content")
        st.container(border=True).write("default `width=\"stretch\"`: fills the parent")

    demo("Width", "Most elements accept `width=`: `\"stretch\"` fills the parent, `\"content\"` shrinks to fit, and "
         "an integer sets pixels.", container_width, api=["width"])

# ======================================================================== grid
with grid_tab:
    section_intro("`st.grid` is a responsive grid for **repeated** items such as cards, KPIs or galleries. Each "
                  "direct child becomes a cell, and cells reflow as the window narrows.")

    def grid_auto():
        with st.grid(columns="auto", min_column_width=180, gap="small"):
            for name, value in [("Revenue", "$12.4k"), ("Users", "1,204"), ("Orders", "318"),
                                ("Churn", "2.1%"), ("NPS", "47"), ("Tickets", "23")]:
                card(name, value)

    demo("Auto columns", "`columns=\"auto\"` fits as many columns as there's room for, each at least "
         "`min_column_width` pixels. Resize the window to see the cards reflow.",
         grid_auto, api=["st.grid"])

    def grid_spans():
        with st.grid(columns=3, gap="small", border=True) as grid:
            with grid.cell(column_span="all"):
                st.markdown("**Header cell** spanning all columns")
            with grid.cell(column_span=2, row_span=2):
                st.write("Large cell: 2 columns × 2 rows")
                st.area_chart([3, 5, 2, 6, 4, 7], height=140)
            grid.write("Cell A")
            grid.write("Cell B")
            grid.write("Cell C")
            grid.write("Cell D")
            grid.write("Cell E")

    demo("Fixed columns & spanning cells", "With `columns=3` the grid always has three tracks. Use `grid.cell()` to "
         "group several elements into one cell, and `column_span` / `row_span` to make a cell larger (a dashboard "
         "\"bento\" layout).",
         grid_spans, api=["grid.cell", "column_span", "row_span"],
         tip="Keep section headings outside the grid: a heading inside it takes up a cell.")

# ======================================================================== tabs & expanders
with tabs_tab:
    section_intro("Show one part of the content at a time, so pages stay short.")

    def tabs_demo():
        overview, details, history = st.tabs(["Overview", "Details", "History"], key="l_tabs", default="Details")
        overview.write("Summary of the record.")
        details.write("Full details. This tab opens first because of `default=\"Details\"`.")
        history.write("Change log.")
        st.caption(f"Active tab (via key): `{st.session_state.get('l_tabs')}`")

    demo("Tabs", "`st.tabs` returns one container per label. With `key=` the active tab is available in session "
         "state; `default=` chooses the tab that opens first, and `bind=\"query-params\"` keeps it in the URL (this "
         "page does that).",
         tabs_demo, api=["st.tabs"],
         tip="Every tab's content runs on each rerun, even hidden tabs; keep expensive work cached.")

    def expanders_demo():
        with st.expander("Default expander", icon=icons.DOCS_ICON):
            st.write("Bordered, with a background.")
        with st.expander("Compact expander", type="compact"):
            st.write("A minimal inline toggle, good for metadata or AI reasoning.")
        for i, step in enumerate(["Fetch data", "Validate", "Train model"], start=1):
            with st.expander(f"Step {i}: {step}", type="step", icon=icons.CHECK_ICON, expanded=i == 3):
                st.write(f"Output of step {i}.")

    demo("Expander styles", "`type=\"default\"` is a bordered box, `\"compact\"` an inline toggle (used for the **Show "
         "code** links on this page), and `\"step\"` draws a timeline. Consecutive step expanders link up, which "
         "suits pipelines and agent reasoning.",
         expanders_demo, api=["st.expander(type=...)"])

# ======================================================================== overlays
with overlay_tab:
    section_intro("Overlays appear above the page without taking up layout space.")

    def overlay_popover():
        with st.popover("Display options", icon=":material/tune:"):
            st.checkbox("Show archived", key="l_archived")
            st.slider("Rows per page", 5, 50, 10, key="l_rows")
        st.write(f"archived = `{st.session_state.get('l_archived')}` · rows = `{st.session_state.get('l_rows')}`")

    demo("Popover", "A button that opens a small floating panel, good for secondary settings or filters. Widgets "
         "inside work like any others.",
         overlay_popover, api=["st.popover"])

    def overlay_dialog():
        @st.dialog("Rename project", icon=icons.EDIT_ICON, width="small")
        def rename():
            new_name = st.text_input("New name", value=st.session_state.get("l_project", "Apollo"))
            if st.button("Save", type="primary", icon=icons.SAVE_ICON):
                st.session_state["l_project"] = new_name
                st.rerun()  # closes the dialog

        st.write(f"Project: **{st.session_state.get('l_project', 'Apollo')}**")
        if st.button("Rename…", icon=icons.EDIT_ICON, key="l_open_dialog"):
            rename()

    demo("Dialog", "A function decorated with `@st.dialog` opens a modal when called. Call `st.rerun()` inside it "
         "to close it. Use `width=\"small\" | \"medium\" | \"large\"` and `dismissible=False` to force a choice.",
         overlay_dialog, api=["st.dialog"],
         tip="Only one dialog can be open at a time. The app's confirm_dialog() helper in lib/st_lib.py wraps this.")

    def overlay_toast():
        with st.container(horizontal=True):
            if st.button("Short toast", key="l_t1"):
                st.toast("Saved", icon=icons.SUCCESS_ICON)
            if st.button("Long toast", key="l_t2"):
                st.toast("Report is being generated…", icon=icons.TIMER_ICON, duration="long")

    demo("Toast", "A notification in the corner that doesn't interrupt the user. It is still shown after "
         "`st.rerun()`, which makes it the right choice for \"saved\" confirmations.",
         overlay_toast, api=["st.toast"])

    def overlay_sidebar():
        st.write("This app's sidebar holds navigation, the current user and the version (see `configure_sidebar()`).")
        if st.toggle("Add a widget to the sidebar", key="l_sidebar"):
            st.sidebar.info("Hello from a page!")

    demo("Sidebar", "Anything can go in the sidebar with `st.sidebar.<element>` or `with st.sidebar:`. Keep it for "
         "global controls; page-specific options usually belong on the page.",
         overlay_sidebar, api=["st.sidebar"])

# ======================================================================== loading & progress
with progress_tab:
    section_intro("Give feedback while something slow happens. Click the buttons to see each one in action.")

    def progress_spinner_bar():
        if st.button("Run with spinner + progress", key="l_run1", icon=":material/play_arrow:"):
            bar = st.progress(0, text="Starting…")
            with st.spinner("Crunching numbers…", show_time=True):
                for pct in range(0, 101, 20):
                    time.sleep(0.2)
                    bar.progress(pct, text=f"{pct}% done")
            st.success("Finished")

    demo("Spinner & progress bar", "`st.spinner` shows activity while a block runs (`show_time=True` adds a timer). "
         "`st.progress` shows how much is done; update it by calling `.progress()` again.",
         progress_spinner_bar, api=["st.spinner", "st.progress"])

    def progress_status():
        if st.button("Run pipeline", key="l_run2", icon=":material/play_arrow:"):
            with st.status("Running pipeline…", expanded=True) as status:
                for step in ["Downloading data", "Cleaning", "Building report"]:
                    st.write(f"{step}…")
                    time.sleep(0.4)
                status.update(label="Pipeline complete", state="complete", expanded=False)

    demo("Status container", "`st.status` is an expander with a running, complete or error state: ideal for multi-step "
         "jobs where users want to see progress details.",
         progress_status, api=["st.status"])

    def progress_placeholders():
        if st.button("Load data", key="l_run3", icon=":material/play_arrow:"):
            with st.skeleton(height=120):
                time.sleep(1.2)
                st.dataframe({"city": ["Pune", "Lisbon"], "temp": [29, 18]})
        slot = st.empty()
        if st.button("Count down", key="l_run4"):
            for n in range(3, 0, -1):
                slot.markdown(f"### {n}")
                time.sleep(0.4)
            slot.success("Go!")

    demo("Skeleton & empty placeholders", "`st.skeleton` reserves space with an animated shimmer until the content is "
         "drawn, which avoids the page jumping. `st.empty()` is a single slot whose content you replace, which is useful for "
         "countdowns and live values.",
         progress_placeholders, api=["st.skeleton", "st.empty"])

# ======================================================================== spacing & paging
with spacing_tab:
    section_intro("Small tools for rhythm and long content.")

    def spacing_space_divider():
        with st.container(horizontal=True, vertical_alignment="bottom"):
            st.text_input("Labelled input", key="l_lab")
            st.button("Misaligned", key="l_mis")
        with st.container(horizontal=True, vertical_alignment="bottom"):
            st.text_input("Labelled input", key="l_lab2")
            with st.container(width="content"):
                st.space("small")
                st.button("Aligned with st.space", key="l_al")
        st.divider()
        st.caption("Above: `st.divider()`. Sizes for `st.space`: xxsmall · xsmall · small · medium · large · xlarge · "
                   "xxlarge · stretch · int pixels.")

    demo("Space & divider", "`st.space(size)` adds vertical space (or horizontal space in a horizontal container). "
         "`\"small\"` equals a widget label's height, the classic trick for lining a button up with a labelled input. "
         "`st.divider()` draws a horizontal rule.",
         spacing_space_divider, api=["st.space", "st.divider"])

    def spacing_pagination():
        items = [f"Record #{i:03d}" for i in range(1, 58)]
        per_page = 6
        page = st.pagination(num_pages=-(-len(items) // per_page), key="l_page", max_visible_pages=5)
        with st.grid(columns="auto", min_column_width=150, gap="xsmall"):
            for item in items[(page - 1) * per_page: page * per_page]:
                st.container(border=True).write(item)
        st.caption(f"Page {page}")

    demo("Pagination", "`st.pagination` returns the selected page number (starting at 1). Use it to split long lists "
         "or tables instead of rendering everything at once.",
         spacing_pagination, api=["st.pagination"])
