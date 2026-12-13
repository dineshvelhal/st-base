"""Data showcase: dataframes, column configuration, selections, editing, static tables, metrics and JSON."""
import base64
import logging

import pandas as pd
import streamlit as st

from lib import icons
from lib.demo_lib import demo, section_intro
from lib.sample_data import employees, monthly_sales
from lib.st_lib import page_header

LOG = logging.getLogger("data_page")

page_header("Data", icons.TABLE_ICON,
            "Displaying and editing tabular data. Each card explains a feature, shows it live, and has a "
            "**Show code** section with the exact code.")

with st.expander("Which command should I use?", icon=icons.DOCS_ICON):
    st.markdown("""
| You want… | Use |
|---|---|
| An interactive grid: sort, search, resize, copy, download, full screen | `st.dataframe` |
| Users to change values, add or delete rows | `st.data_editor` |
| Rows, columns or cells to drive the rest of the app | `st.dataframe(on_select="rerun")` |
| Per-row action buttons | `st.column_config.ButtonColumn` |
| A small static table that prints nicely and shows every row | `st.table` |
| Headline numbers with change indicators | `st.metric` |
| Nested data from an API | `st.json` |

All of them accept pandas, Polars, PyArrow, NumPy, lists of dicts and more. Load data in a function decorated with
`@st.cache_data` so it isn't reloaded on every rerun.
""")

grid_tab, cols_tab, select_tab, edit_tab, static_tab = st.tabs(
    ["Dataframe", "Column types", "Selections & actions", "Editing", "Tables, metrics & JSON"],
    key="data_tab", bind="query-params")

# ======================================================================== dataframe basics
with grid_tab:
    section_intro("`st.dataframe` renders a fast, interactive grid that handles millions of rows. Hover it to see "
                  "the toolbar: search, download as CSV, and full screen.")

    def data_basic():
        df = monthly_sales()
        st.dataframe(df, hide_index=True, height=260)
        st.caption(f"{len(df)} rows. Click a header to sort; drag column edges to resize.")

    demo("Interactive grid", "Pass any DataFrame. `hide_index=True` drops the pandas index, and `height` (pixels) "
         "limits the visible rows, with scrolling for the rest.",
         data_basic, api=["st.dataframe"])

    def data_order_pin():
        df = employees()
        st.dataframe(
            df,
            hide_index=True,
            column_order=["name", "team", "salary", "rating", "joined", "active"],
            column_config={"name": st.column_config.TextColumn("Name", pinned=True),
                           "salary": st.column_config.NumberColumn("Salary", format="dollar", alignment="right")},
            row_height=38,
        )

    demo("Choose, order & pin columns", "`column_order` picks which columns appear and in what order. "
         "`pinned=True` keeps a column visible while scrolling sideways, `alignment` aligns cell text, and "
         "`row_height` sets the row height in pixels.",
         data_order_pin, api=["column_order", "pinned", "row_height"])

    def data_styler():
        sales = monthly_sales()
        df = sales.pivot_table(index="region", columns=sales["month"].dt.strftime("%m %b"), values="revenue")

        def colour(value: float) -> str:
            if value >= 110:
                return "background-color: rgba(34, 197, 94, 0.30)"
            if value < 60:
                return "background-color: rgba(239, 68, 68, 0.25)"
            return ""

        styled = (df.style.map(colour)
                  .highlight_max(axis=1, props="font-weight: bold; color: #2F6BFF")
                  .format("{:.0f}"))
        st.dataframe(styled)
        st.caption("Green ≥ 110, red < 60, blue bold = each region's best month.")

    demo("Conditional formatting", "A pandas `Styler` works directly in `st.dataframe`. `Styler.map` applies a CSS "
         "rule per cell from your own function, `highlight_max`/`highlight_min` mark extremes, and `format` sets the "
         "number format. (Colour gradients via `background_gradient` also work if you install matplotlib.)",
         data_styler, api=["pandas Styler"],
         tip="For very large tables, prefer column_config formats over a Styler, which is slower.")

# ======================================================================== column types
with cols_tab:
    section_intro("`column_config` controls how each column is displayed (and edited): labels, formats, widths, "
                  "help tooltips, and special cell types such as progress bars, links and sparklines.")

    def data_column_types():
        df = employees()
        st.dataframe(
            df,
            hide_index=True,
            column_config={
                "name": st.column_config.TextColumn("Name", help="Employee name", pinned=True),
                "team": st.column_config.TextColumn("Team", width="small"),
                "joined": st.column_config.DateColumn("Joined", format="MMM YYYY"),
                "salary": st.column_config.NumberColumn("Salary", format="dollar"),
                "rating": st.column_config.NumberColumn("Rating", format="%d ⭐"),
                "utilisation": st.column_config.ProgressColumn("Utilisation", min_value=0, max_value=1,
                                                               format="percent"),
                "active": st.column_config.CheckboxColumn("Active"),
                "weekly_commits": st.column_config.BarChartColumn("Commits (8 wks)", y_min=0, y_max=30),
                "skills": st.column_config.ListColumn("Skills"),
                "profile": st.column_config.LinkColumn("Profile", display_text="Open ↗"),
            },
        )

    demo("Column type gallery", "One table with the most useful column types: **Text**, **Date**, **Number** with "
         "formats (`dollar`, `percent`, printf-style `%d`), **Progress**, **Checkbox**, **BarChart** sparklines "
         "from lists, **List** chips and **Link** with custom display text.",
         data_column_types, api=["st.column_config"])

    def data_more_types():
        def dot(colour: str) -> str:  # tiny inline SVG as a data URI, so no network access is needed
            svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24'><circle cx='12' cy='12' r='10' " \
                  f"fill='{colour}'/></svg>"
            return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()

        df = pd.DataFrame({
            "trend": [[3, 5, 4, 6, 8], [8, 6, 5, 4, 2], [2, 3, 3, 4, 3]],
            "status": [":green-badge[On track]", ":orange-badge[At risk]", ":red-badge[Blocked]"],
            "notes": ["**Bold** and *italic*", "Has a [link](https://streamlit.io)", "`inline code`"],
            "icon": [dot("#22C55E"), dot("#F97316"), dot("#EF4444")],
        })
        st.dataframe(
            df,
            hide_index=True,
            column_config={
                "trend": st.column_config.LineChartColumn("Trend", y_min=0, y_max=10),
                "status": st.column_config.MarkdownColumn("Status"),
                "notes": st.column_config.MarkdownColumn("Notes", width="medium"),
                "icon": st.column_config.ImageColumn("Icon", width="small"),
            },
        )

    demo("Sparklines, Markdown & images", "**LineChart** draws a sparkline from a list per cell. **Markdown** "
         "renders formatting, links and coloured badges (`:green-badge[...]`). **Image** shows a picture from a URL "
         "or a data URI (used here, so the demo works offline).",
         data_more_types, api=["LineChartColumn", "MarkdownColumn", "ImageColumn"])

# ======================================================================== selections & actions
with select_tab:
    section_intro("With `on_select=\"rerun\"`, a dataframe becomes an input: what the user selects is returned to "
                  "Python, so a table can drive details, charts or actions.")

    def data_row_select():
        df = employees()[["name", "team", "salary", "rating"]]
        event = st.dataframe(df, hide_index=True, on_select="rerun", selection_mode="multi-row",
                             key="data_rows", height=230)
        picked = df.iloc[event.selection.rows]
        if picked.empty:
            st.caption("Tick rows to compare them.")
        else:
            c1, c2 = st.columns(2)
            c1.metric("Selected", len(picked))
            c2.metric("Average salary", f"${picked.salary.mean():,.0f}")

    demo("Row selection", "Checkboxes appear on the left. `event.selection.rows` holds the positions of the selected "
         "rows; use `df.iloc[...]` to get them.", data_row_select, api=["on_select", "selection.rows"])

    def data_modes():
        mode = st.segmented_control("selection_mode", ["single-row-required", "multi-column", "single-cell",
                                                       "multi-cell"], default="single-cell", required=True,
                                    key="data_mode")
        df = employees()[["name", "team", "salary", "rating"]]
        event = st.dataframe(df, hide_index=True, on_select="rerun", selection_mode=mode,
                             key=f"data_mode_{mode}", height=200)
        st.json(event.selection, expanded=True)

    demo("Selection modes", "Besides rows you can select **columns**, a **single cell** or a **range of cells**. "
         "`single-row-required` always keeps exactly one row selected, like a radio button. The returned "
         "`selection` object is shown below the table.",
         data_modes, api=["selection_mode"],
         tip="Column selection disables sorting by clicking headers.")

    def data_button_column():
        df = employees()[["name", "team"]].head(5).copy()
        df["actions"] = [[":material/visibility: View", ":material/mail: Email"]] * len(df)

        def on_action():
            click = st.session_state["data_action"]
            st.toast(f"{click['label'].split(': ')[-1]} → {df.iloc[click['row']]['name']}", icon=icons.CHECK_ICON)

        st.dataframe(df, hide_index=True, key="data_actions_table", column_config={
            "actions": st.column_config.ButtonColumn("Actions", on_click=on_action, key="data_action"),
        })

    demo("Per-row action buttons", "`ButtonColumn` puts clickable buttons in each cell; a list per cell becomes a "
         "small action menu. The callback reads `st.session_state[key]` for the clicked `row` and `label`.",
         data_button_column, api=["ButtonColumn"])

# ======================================================================== editing
with edit_tab:
    section_intro("`st.data_editor` is a dataframe the user can edit. It returns the edited data on every rerun, "
                  "in the same type you passed in.")

    def data_editor_basic():
        df = pd.DataFrame({
            "task": ["Write docs", "Fix login bug", "Design theme"],
            "owner": ["Asha", "Ben", "Chloé"],
            "priority": ["High", "Critical", "Medium"],
            "estimate_h": [4, 2, 6],
            "done": [False, True, False],
        })
        edited = st.data_editor(
            df,
            num_rows="dynamic",
            hide_index=True,
            key="data_editor_tasks",
            column_config={
                "task": st.column_config.TextColumn("Task", required=True, max_chars=60),
                "owner": st.column_config.SelectboxColumn("Owner", options=["Asha", "Ben", "Chloé", "Dev"]),
                "priority": st.column_config.SelectboxColumn("Priority", options=["Low", "Medium", "High",
                                                                                  "Critical"], required=True),
                "estimate_h": st.column_config.NumberColumn("Estimate (h)", min_value=0, max_value=40, step=1),
                "done": st.column_config.CheckboxColumn("Done", default=False),
            },
        )
        st.caption(f"{len(edited)} tasks · {edited.estimate_h.sum():.0f} hours · "
                   f"{int(edited.done.sum())} done")

    demo("Editable table with validation", "Double-click a cell to edit. `num_rows=\"dynamic\"` lets users add and "
         "delete rows. Column configs validate input: `required`, `min_value`/`max_value`, `max_chars`, and "
         "**Selectbox** columns limit values to a list.",
         data_editor_basic, api=["st.data_editor", "num_rows", "SelectboxColumn"])

    def data_editor_changes():
        df = pd.DataFrame({"product": ["Laptop", "Phone", "Tablet"], "price": [1200, 800, 450],
                           "stock": [5, 12, 7]})
        st.data_editor(df, key="data_editor_delta", hide_index=True, disabled=["product"])
        st.caption("Only the changes, from `st.session_state[key]`:")
        st.json(st.session_state.get("data_editor_delta", {}), expanded=True)

    demo("Tracking changes", "The editor's `key` in session state holds just the delta: `edited_rows`, `added_rows` "
         "and `deleted_rows`. That's ideal for saving only what changed to a database. `disabled=[...]` makes "
         "columns read-only.",
         data_editor_changes, api=["key", "disabled"],
         tip="Edit a price above and watch the change appear in the JSON.")

# ======================================================================== static tables, metrics, json
with static_tab:
    section_intro("Lighter-weight ways to present data.")

    def data_table():
        df = monthly_sales().groupby("region", as_index=False)[["revenue", "orders"]].sum()
        df["avg order"] = (df.revenue * 1000 / df.orders).round(2)
        c1, c2 = st.columns(2)
        c1.table(df, hide_index=True)
        c2.table(df, hide_index=True, border="horizontal")

    demo("Static table", "`st.table` shows every row with no scrolling, sorting or toolbar, which suits small "
         "summaries and printing. `border=\"horizontal\"` gives a lighter, report-style look.",
         data_table, api=["st.table"])

    def data_metrics():
        by_month = monthly_sales().groupby("month")[["revenue", "orders"]].sum()
        rev, orders = by_month.revenue.tolist(), by_month.orders.tolist()
        with st.grid(columns="auto", min_column_width=190, gap="small"):
            st.metric("Revenue (k$)", f"{rev[-1]:,}", rev[-1] - rev[-2], chart_data=rev, chart_type="area",
                      border=True)
            st.metric("Orders", f"{orders[-1]:,}", orders[-1] - orders[-2], chart_data=orders, chart_type="bar",
                      border=True)
            st.metric("Churn", "2.1%", "-0.3%", delta_color="inverse", border=True,
                      help="Lower is better, so a decrease shows in green.")
            st.metric("Uptime", "99.98%", "0.00%", delta_color="off", border=True)

    demo("Metrics", "`st.metric` shows a value with a change indicator. `chart_data` adds a sparkline, "
         "`delta_color=\"inverse\"` is for measures where lower is better, and `\"off\"` greys the delta out.",
         data_metrics, api=["st.metric", "chart_data", "delta_color"])

    def data_json():
        payload = {"user": {"id": 42, "name": "Asha", "roles": ["admin", "editor"]},
                   "settings": {"theme": "dark", "notifications": {"email": True, "sms": False}},
                   "last_login": "2026-12-12T09:30:00Z"}
        st.json(payload, expanded=2)

    demo("JSON viewer", "A collapsible tree for nested data, such as API responses. `expanded=2` opens two levels; "
         "`True` or `False` opens or closes everything.", data_json, api=["st.json"])

    def data_export():
        df = employees()[["name", "team", "salary"]]
        with st.container(horizontal=True):
            st.download_button("CSV", df.to_csv(index=False), "employees.csv", "text/csv",
                               icon=icons.DOWNLOAD_ICON, on_click="ignore")
            st.download_button("JSON", df.to_json(orient="records", indent=2), "employees.json",
                               "application/json", icon=icons.DOWNLOAD_ICON, on_click="ignore")

    demo("Export", "`st.dataframe` already has a CSV download in its toolbar. Use `st.download_button` for other "
         "formats or for pre-filtered data.", data_export, api=["st.download_button"])
