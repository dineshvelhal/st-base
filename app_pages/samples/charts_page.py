"""Charts showcase, built on Apache ECharts via st.echarts_chart (bundled with Streamlit 1.68)."""
import logging

import pandas as pd
import streamlit as st

from lib import icons
from lib.demo_lib import demo, section_intro
from lib.sample_data import REGIONS, monthly_sales, product_mix, revenue_by_month, scatter_points
from lib.st_lib import page_header

LOG = logging.getLogger("charts_page")

page_header("Charts", icons.CHART_ICON,
            "Interactive charts powered by **Apache ECharts** through `st.echarts_chart`. Each card explains a chart "
            "type, shows it live, and has a **Show code** section with the exact code.")

with st.expander("How st.echarts_chart works: read this first", icon=icons.DOCS_ICON):
    st.markdown("""
- **ECharts ships with Streamlit** (version 6.1), so there's nothing extra to install. It is the recommended chart
  command for new apps and dashboards.
- **You pass an ECharts *option* object as a Python dict.** Anything in the
  [ECharts examples gallery](https://echarts.apache.org/examples/) or the
  [option reference](https://echarts.apache.org/en/option.html) translates directly: JSON keys become dict keys.
  A JSON string or a `pyecharts` chart also works.
- **Put data in `dataset.source` as a DataFrame**, not in lists inside `series.data`. The first column maps to the
  category axis and each remaining column becomes a series. This is faster, keeps column names as legend
  labels, and enables the **Show data** view. (Graph, sankey, tree, treemap and sunburst series take `series.data`.)
- **Theme aware by default.** `theme="streamlit"` applies this app's fonts and colours, including
  `chartCategoricalColors` from `config.toml`, in both light and dark mode. Pass `theme=None` for raw ECharts styling.
- **Selections**: `on_select="rerun"` turns a chart into an input widget that returns what the user clicked or
  brushed.
- **Accessibility**: always pass `alt=` with a short description for screen readers.
- Hover a chart to see Streamlit's toolbar: **Show data**, download and full screen.
""")

basic_tab, comp_tab, rel_tab, kpi_tab, inter_tab, native_tab = st.tabs(
    ["Basics", "Composition & flow", "Relationships", "KPIs & radar", "Interactivity", "Quick native charts"],
    key="charts_tab", bind="query-params")

# ======================================================================== basics
with basic_tab:
    section_intro("Bar, line and area charts cover most needs. All examples use a DataFrame in `dataset.source`.")

    def chart_bar():
        df = revenue_by_month()  # columns: month, East, North, South, West
        st.echarts_chart({
            "legend": {"top": 0},
            "tooltip": {"trigger": "axis"},
            "dataset": {"source": df},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value", "name": "Revenue (k$)"},
            "series": [{"type": "bar"}] * (len(df.columns) - 1),
        }, height=360, alt="Monthly revenue by region as grouped bars")

    demo("Grouped bar chart", "One `{\"type\": \"bar\"}` entry per data column. Series names and legend labels come "
         "from the DataFrame's column names automatically.", chart_bar, api=["st.echarts_chart", "dataset.source"])

    def chart_stacked():
        df = revenue_by_month()
        regions = df.columns[1:]
        st.echarts_chart({
            "legend": {"top": 0},
            "tooltip": {"trigger": "axis"},
            "dataset": {"source": df},
            "xAxis": {"type": "category", "boundaryGap": False},
            "yAxis": {"type": "value"},
            "series": [{"type": "line", "stack": "total", "areaStyle": {}, "smooth": True,
                        "emphasis": {"focus": "series"}} for _ in regions],
        }, height=360, alt="Stacked area chart of revenue by region")

    demo("Stacked area chart", "Give series the same `stack` name to stack them. `areaStyle: {}` fills the area, "
         "`smooth: true` curves the lines, and `emphasis.focus` highlights a series on hover.",
         chart_stacked, api=["stack", "areaStyle"])

    def chart_combo():
        df = monthly_sales().groupby("month", as_index=False)[["revenue", "orders"]].sum()
        df["month"] = df["month"].dt.strftime("%b")
        st.echarts_chart({
            "legend": {"top": 0},
            "tooltip": {"trigger": "axis"},
            "dataset": {"source": df},
            "xAxis": {"type": "category"},
            "yAxis": [{"type": "value", "name": "Revenue"}, {"type": "value", "name": "Orders"}],
            "series": [{"type": "bar", "name": "Revenue"},
                       {"type": "line", "name": "Orders", "yAxisIndex": 1, "smooth": True}],
        }, height=360, alt="Revenue bars with an orders line on a second axis")

    demo("Bar + line with two axes", "Mix series types freely. Pass a list of `yAxis` definitions and point a series "
         "at the second one with `yAxisIndex: 1` when two measures have different scales.",
         chart_combo, api=["yAxisIndex"])

    def chart_horizontal():
        df = product_mix().sort_values("revenue")
        st.echarts_chart({
            "tooltip": {},
            "dataset": {"source": df},
            "xAxis": {"type": "value"},
            "yAxis": {"type": "category"},
            "series": [{"type": "bar", "label": {"show": True, "position": "right"}}],
        }, height=260, alt="Revenue by product, horizontal bars")

    demo("Horizontal bars with labels", "Swap the axis types (`xAxis` value, `yAxis` category) for horizontal bars, "
         "which are easier to read when labels are long. `label.show` prints the values on the bars.",
         chart_horizontal, api=["label"])

# ======================================================================== composition & flow
with comp_tab:
    section_intro("Parts of a whole and flows between stages.")

    def chart_donut():
        df = product_mix()
        st.echarts_chart({
            "tooltip": {"trigger": "item", "formatter": "{b}: {c} ({d}%)"},
            "legend": {"bottom": 0},
            "dataset": {"source": df},
            "series": [{"type": "pie", "radius": ["45%", "70%"], "itemStyle": {"borderRadius": 6},
                        "label": {"formatter": "{b}\n{d}%"}}],
        }, height=340, alt="Donut chart of revenue share by product")

    demo("Pie / donut", "A two-value `radius` turns a pie into a donut. In `formatter`, `{b}` is the name, `{c}` the "
         "value and `{d}` the percentage.",
         chart_donut, api=["type: pie"],
         tip="Keep pies to about 6 slices; beyond that, a sorted bar chart is easier to compare.")

    def chart_treemap():
        st.echarts_chart({
            "tooltip": {},
            "series": [{
                "type": "treemap", "roam": False, "breadcrumb": {"show": False},
                "data": [
                    {"name": "Hardware", "children": [{"name": "Laptops", "value": 420},
                                                      {"name": "Phones", "value": 310},
                                                      {"name": "Tablets", "value": 160}]},
                    {"name": "Services", "children": [{"name": "Support", "value": 180},
                                                      {"name": "Training", "value": 90}]},
                    {"name": "Accessories", "value": 110},
                ],
            }],
        }, height=340, alt="Treemap of revenue by category and product")

    demo("Treemap", "Nested rectangles sized by value, good for hierarchical shares. Hierarchical series take "
         "`series.data` with `children` instead of a dataset.", chart_treemap, api=["type: treemap"])

    def chart_sankey():
        st.echarts_chart({
            "tooltip": {"trigger": "item"},
            "series": [{
                "type": "sankey", "emphasis": {"focus": "adjacency"},
                "data": [{"name": n} for n in ["Visits", "Sign-ups", "Bounced", "Trial", "Paid", "Churned"]],
                "links": [
                    {"source": "Visits", "target": "Sign-ups", "value": 400},
                    {"source": "Visits", "target": "Bounced", "value": 600},
                    {"source": "Sign-ups", "target": "Trial", "value": 300},
                    {"source": "Trial", "target": "Paid", "value": 180},
                    {"source": "Trial", "target": "Churned", "value": 120},
                ],
            }],
        }, height=340, alt="Sankey diagram of the sign-up funnel")

    demo("Sankey", "Shows how quantities flow between stages, such as funnels or budget allocation. Define `data` "
         "(nodes) and `links` (source, target, value).", chart_sankey, api=["type: sankey"])

    def chart_funnel():
        st.echarts_chart({
            "tooltip": {"trigger": "item"},
            "series": [{"type": "funnel", "sort": "descending", "label": {"position": "inside"},
                        "data": [{"name": "Visits", "value": 1000}, {"name": "Sign-ups", "value": 400},
                                 {"name": "Trial", "value": 300}, {"name": "Paid", "value": 180}]}],
        }, height=300, alt="Funnel from visits to paid customers")

    demo("Funnel", "A quick way to show conversion through ordered stages.", chart_funnel, api=["type: funnel"])

# ======================================================================== relationships
with rel_tab:
    section_intro("Correlation and patterns across two dimensions.")

    def chart_scatter():
        df = scatter_points()
        segments = df["segment"].unique().tolist()
        st.echarts_chart({
            "legend": {"top": 0},
            "tooltip": {"trigger": "item"},
            "dataset": [{"source": df}] + [
                {"transform": {"type": "filter", "config": {"dimension": "segment", "=": s}}} for s in segments],
            "xAxis": {"type": "value", "name": "Ad spend"},
            "yAxis": {"type": "value", "name": "Revenue"},
            "series": [{"type": "scatter", "name": s, "datasetIndex": i + 1,
                        "encode": {"x": "ad_spend", "y": "revenue"}} for i, s in enumerate(segments)],
        }, height=380, alt="Scatter plot of ad spend against revenue, coloured by segment")

    demo("Scatter by group", "Dataset `transform` filters split one DataFrame into a series per segment, all in the "
         "chart spec. `encode` maps named columns to the x and y axes.",
         chart_scatter, api=["transform", "encode"])

    def chart_heatmap():
        df = monthly_sales().copy()
        df["month"] = df["month"].dt.strftime("%b")
        months = df["month"].unique().tolist()
        data = [[months.index(m), REGIONS.index(r), int(v)] for m, r, v in df[["month", "region", "revenue"]].values]
        st.echarts_chart({
            "tooltip": {"position": "top"},
            "grid": {"top": 10, "bottom": 70},
            "xAxis": {"type": "category", "data": months},
            "yAxis": {"type": "category", "data": REGIONS},
            "visualMap": {"min": int(df.revenue.min()), "max": int(df.revenue.max()), "calculable": True,
                          "orient": "horizontal", "left": "center", "bottom": 0},
            "series": [{"type": "heatmap", "data": data, "label": {"show": True}}],
        }, height=340, alt="Heatmap of revenue by month and region")

    demo("Heatmap", "A grid of cells coloured by value. `visualMap` adds the colour scale and its draggable range "
         "filter. Heatmap data is a list of `[x index, y index, value]` triples.",
         chart_heatmap, api=["type: heatmap", "visualMap"])

    def chart_boxplot():
        revenue = scatter_points().groupby("segment")["revenue"]
        stats = pd.DataFrame({
            "min": revenue.min(), "Q1": revenue.quantile(0.25), "median": revenue.median(),
            "Q3": revenue.quantile(0.75), "max": revenue.max(),
        }).round(1).reset_index()  # columns: segment, min, Q1, median, Q3, max
        st.echarts_chart({
            "tooltip": {"trigger": "item"},
            "dataset": {"source": stats},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value", "name": "Revenue"},
            "series": [{"type": "boxplot", "encode": {"x": "segment",
                                                      "y": ["min", "Q1", "median", "Q3", "max"]}}],
        }, height=320, alt="Box plot of revenue distribution by segment")

    demo("Box plot", "Compares distributions: median, quartiles and range per group. Compute the five statistics "
         "with pandas, then `encode.y` maps the five columns, in order, to the whisker, box and median.",
         chart_boxplot, api=["type: boxplot", "encode"])

# ======================================================================== kpis & radar
with kpi_tab:
    section_intro("Single values against a target, and multi-dimensional profiles.")

    def chart_gauges():
        c1, c2 = st.columns(2)
        with c1:
            st.echarts_chart({
                "series": [{"type": "gauge", "progress": {"show": True, "width": 14},
                            "axisLine": {"lineStyle": {"width": 14}}, "detail": {"formatter": "{value}%"},
                            "data": [{"value": 72, "name": "Quota"}]}],
            }, height=280, alt="Gauge showing 72 percent of quota")
        with c2:
            st.echarts_chart({
                "series": [{"type": "gauge", "startAngle": 200, "endAngle": -20, "min": 0, "max": 100,
                            "axisLine": {"lineStyle": {"width": 18, "color": [[0.3, "#EF4444"], [0.7, "#EAB308"],
                                                                              [1, "#22C55E"]]}},
                            "pointer": {"itemStyle": {"color": "auto"}},
                            "detail": {"formatter": "{value}"},
                            "data": [{"value": 64, "name": "Health score"}]}],
            }, height=280, alt="Gauge with red, amber and green bands showing a score of 64")

    demo("Gauges", "Progress-style or banded gauges for a single KPI. `axisLine.lineStyle.color` takes "
         "`[fraction, colour]` stops for red, amber and green bands.", chart_gauges, api=["type: gauge"])

    def chart_radar():
        st.echarts_chart({
            "legend": {"bottom": 0},
            "tooltip": {},
            "radar": {"indicator": [{"name": n, "max": 10} for n in
                                    ["Speed", "Quality", "Cost", "Support", "Features", "Security"]]},
            "series": [{"type": "radar", "areaStyle": {"opacity": 0.2}, "data": [
                {"name": "Vendor A", "value": [8, 7, 5, 9, 6, 8]},
                {"name": "Vendor B", "value": [6, 9, 7, 6, 8, 7]},
            ]}],
        }, height=360, alt="Radar chart comparing two vendors on six criteria")

    demo("Radar", "Compares a few items across several criteria. Define the axes in `radar.indicator`, and give each "
         "item a `value` list in the same order.", chart_radar, api=["type: radar"])

# ======================================================================== interactivity
with inter_tab:
    section_intro("Zooming, toolboxes, and charts that act as inputs to the rest of the app.")

    def chart_zoom():
        dates = pd.date_range("2026-01-01", periods=180, freq="D")
        df = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"),
                           "visitors": (1000 + pd.Series(range(180)).apply(lambda i: (i * 37) % 400)).values})
        st.echarts_chart({
            "tooltip": {"trigger": "axis"},
            "toolbox": {"left": 0, "feature": {"magicType": {"type": ["line", "bar"]}, "restore": {}}},
            "dataZoom": [{"type": "inside"}, {"type": "slider"}],
            "dataset": {"source": df},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value"},
            "series": [{"type": "line", "showSymbol": False}],
        }, height=380, alt="Daily visitors over six months with a zoom slider")

    demo("Zoom slider & toolbox", "`dataZoom` adds a range slider plus wheel/pinch zoom (`inside`). The ECharts "
         "`toolbox` adds in-chart buttons, here to switch between line and bar. Set `toolbox.left` so it doesn't "
         "overlap Streamlit's own hover toolbar on the right.",
         chart_zoom, api=["dataZoom", "toolbox"])

    def chart_select():
        df = product_mix()
        event = st.echarts_chart({
            "tooltip": {},
            "dataset": {"source": df},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value"},
            "series": [{"type": "bar", "selectedMode": "multiple"}],
        }, key="chart_select", on_select="rerun", height=300, alt="Clickable bars of revenue by product")
        rows = [i for group in event.selection.selected for i in group["data_indices"]]
        st.caption("Click bars to select them; the selected rows are returned to Python:")
        st.dataframe(df.iloc[rows] if rows else df.iloc[0:0], hide_index=True)

    demo("Click to select", "With `on_select=\"rerun\"` and `selectedMode` on a series, clicking points reruns the app "
         "and returns their row indices, so a chart can filter a table or drive another chart.",
         chart_select, api=["on_select", "selectedMode"])

    def chart_brush():
        df = scatter_points()
        event = st.echarts_chart({
            "brush": {"xAxisIndex": "all", "toolbox": ["rect", "clear"]},
            "toolbox": {"left": 0},
            "tooltip": {},
            "dataset": {"source": df[["ad_spend", "revenue"]]},
            "xAxis": {"type": "value", "name": "Ad spend"},
            "yAxis": {"type": "value", "name": "Revenue"},
            "series": [{"type": "scatter"}],
        }, key="chart_brush", on_select="rerun", height=340, alt="Scatter plot with box selection")
        rows = [i for group in event.selection.selected for i in group["data_indices"]]
        st.caption(f"Use the box tool (top left) to draw a selection: **{len(rows)} points** selected.")

    demo("Brush (box) selection", "Add a `brush` component to let users draw a region. The selected points come back "
         "the same way as clicks. Target an axis (`xAxisIndex: \"all\"`) so the region survives resizing.",
         chart_brush, api=["brush"])

# ======================================================================== native
with native_tab:
    section_intro("For a quick look at a DataFrame without writing a spec, Streamlit's one-line chart commands "
                  "(built on Vega-Lite) are often enough. Switch to `st.echarts_chart` when you need control.")

    def chart_native():
        df = monthly_sales().pivot_table(index="month", columns="region", values="revenue")
        c1, c2 = st.columns(2)
        c1.line_chart(df, height=250)
        c2.bar_chart(df, height=250, stack=True)
        c1.area_chart(df, height=250)
        c2.scatter_chart(scatter_points(), x="ad_spend", y="revenue", color="segment", height=250)

    demo("Line, bar, area & scatter in one line each", "Pass a wide DataFrame (index on the x-axis, one column per "
         "series) or name the `x`, `y` and `color` columns. They follow the app theme too.",
         chart_native, api=["st.line_chart", "st.bar_chart", "st.area_chart", "st.scatter_chart"])
