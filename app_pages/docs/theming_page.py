"""Docs: theme, colours, fonts, logo and app identity."""
import re
import tomllib
from pathlib import Path

import streamlit as st

from lib import icons, settings
from lib.docs_lib import show_file
from lib.st_lib import page_header

page_header("Theme & branding", icons.THEME_ICON, "Where the look of the app is defined and how to change it.")

st.markdown("""
The look of the app is defined almost entirely in **configuration**, not code: colours and fonts in
`.streamlit/config.toml`, and name and logo in `lib/settings.py`. If a `config.toml` change doesn't show up,
restart `streamlit run` and refresh the browser.
""")

config = tomllib.loads(Path(".streamlit/config.toml").read_text(encoding="utf-8"))
theme = config.get("theme", {})

# ------------------------------------------------------------------------ identity
st.markdown("##### App identity: `lib/settings.py`")
st.markdown(f"""
| Setting | Current value | Used for |
|---|---|---|
| `APP_NAME` | {settings.APP_NAME} | Browser tab title, About menu, headings |
| `APP_VERSION` | {settings.APP_VERSION} | Sidebar caption, About menu |
| `APP_ICON` | `{settings.APP_ICON}` | Browser tab icon: an image path, an emoji or `:material/name:` |
| `APP_DESCRIPTION` | {settings.APP_DESCRIPTION} | About menu |
| `APP_AUTHOR` | {settings.APP_AUTHOR} | About menu ("Developed by …") |
| `LOGO_IMAGE` / `LOGO_ICON_IMAGE` | `{settings.LOGO_IMAGE}`, `{settings.LOGO_ICON_IMAGE}` | `st.logo` in the sidebar, and the small icon when the sidebar is collapsed |
| `LOGO_SIZE` / `LOGO_ICON_SIZE` | `{settings.LOGO_SIZE}`, `{settings.LOGO_ICON_SIZE}` | Logo height in the open sidebar, and icon height when collapsed: `"small"` 20px, `"medium"` 24px, `"large"` 32px, or pixels (capped at about 48px) |
""")
st.markdown("The logo is drawn by `configure_sidebar()` in `lib/st_lib.py` with Streamlit's own `st.logo` "
            "(no CSS tricks).")

with st.container(horizontal=True, vertical_alignment="center", gap="medium", border=True):
    # Shown on the sidebar's navy so the light wordmark stays visible in light mode too.
    logo_svg = re.sub(r'\swidth="[^"]*"\s+height="[^"]*"', ' height="40"',
                      Path(settings.LOGO_IMAGE).read_text(encoding="utf-8"), count=1)
    st.html(f"<div style='background:#0F1B3D;padding:14px 18px;border-radius:10px;line-height:0'>{logo_svg}</div>",
            width="content")
    st.image(settings.LOGO_ICON_IMAGE, width=48)
    st.caption("**The st-base logo:** three stacked layers, a *base* to build on, in the app's blue-to-violet "
               "palette, with the name in JetBrains Mono Bold. The letters are converted to vector outlines, so "
               "the SVG renders the same everywhere without needing the font. The wordmark uses light text, "
               "made for the dark sidebar.")

# ------------------------------------------------------------------------ colours
st.markdown("##### Colours: light and dark modes")
st.markdown("""
`config.toml` defines **two complete palettes**: `[theme.light]` and `[theme.dark]`, each with its own
`[...sidebar]` overrides. Because both exist, Streamlit follows the user's system setting and offers a
**Light / Dark / System** picker in the ⋮ menu → *Settings*. (The menu is visible because `configure_page()` adds an
*About* item; `toolbarMode = "minimal"` would otherwise hide it.)
""")


def swatches(title: str, palette: dict) -> None:
    keys = ["primaryColor", "backgroundColor", "secondaryBackgroundColor", "textColor", "borderColor"]
    st.markdown(f"**{title}**")
    cells = "".join(
        f"<div style='display:flex;align-items:center;gap:8px;margin:2px 0'>"
        f"<span style='width:22px;height:22px;border-radius:5px;border:1px solid rgba(128,128,128,.4);"
        f"background:{palette[k]}'></span><code>{k} = {palette[k]}</code></div>"
        for k in keys if k in palette)
    st.html(cells)


light, dark = theme.get("light", {}), theme.get("dark", {})
c1, c2, c3, c4 = st.columns(4, border=True)
with c1:
    swatches("Light", light)
with c2:
    swatches("Light · sidebar", light.get("sidebar", {}))
with c3:
    swatches("Dark", dark)
with c4:
    swatches("Dark · sidebar", dark.get("sidebar", {}))

st.markdown("""
| Key | What it colours |
|---|---|
| `primaryColor` | Primary buttons, links, sliders, toggles, focus rings, selected items |
| `backgroundColor` | The page |
| `secondaryBackgroundColor` | Input boxes, selects, expanders, code blocks: the "control" colour |
| `textColor` | Body text and headings |
| `borderColor` | Borders of containers, widgets and dataframes |
| `dataframeHeaderBackgroundColor` | Dataframe header row |
| `chartCategoricalColors` | Series colours in `st.echarts_chart` and the native charts |
""")
st.caption(f"Detected theme of your browser right now: **{st.context.theme.type}** "
           "(`st.context.theme.type`). Use this if a page needs to adapt, e.g. to choose an image variant.")

st.markdown("**Chart palette** (`chartCategoricalColors`)")
st.html("<div style='display:flex;gap:6px'>" + "".join(
    f"<span title='{c}' style='width:36px;height:22px;border-radius:5px;background:{c}'></span>"
    for c in theme.get("chartCategoricalColors", [])) + "</div>")

# ------------------------------------------------------------------------ fonts
st.markdown("##### Fonts")
st.markdown(f"""
Fonts load straight from Google Fonts with Streamlit's `"<name>:<css url>"` form, so no font files are stored in the
project. Each value ends with a generic family as a fallback for offline use.

| Key | Font |
|---|---|
| `font` (body text) | **{theme.get('font', '').split(':')[0].strip("'")}** |
| `headingFont` (h1–h6) | **{theme.get('headingFont', '').split(':')[0].strip("'")}** |
| `codeFont` (code, `st.code`) | **{theme.get('codeFont', '').split(':')[0].strip("'")}** |

`baseFontSize`, `headingFontWeights` and `headingFontSizes` fine-tune sizes and weights. To switch fonts, pick a
family on [fonts.google.com](https://fonts.google.com), copy its CSS URL, and quote names that contain spaces:
""")
st.code("""headingFont = "'Space Grotesk':https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap, sans-serif"
font = "'IBM Plex Sans':https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap, sans-serif\"""",
        language="toml")

# ------------------------------------------------------------------------ smaller touches
st.markdown("##### Other places the look is set")
st.markdown("""
- **Page headings**: `page_header()` in `lib/st_lib.py` (icon, title, blue underline, caption). Change the
  `divider=` colour there to restyle every page at once.
- **Home page banner**: `static/home.html` (plain HTML and CSS, loaded with `st.html(Path(...))`).
- **Corners and borders**: `baseRadius`, `buttonRadius`, `showWidgetBorder` in `[theme]`.
- **Toolbar**: `[client] toolbarMode`. `"minimal"` hides developer options from viewers.
""")

show_file(".streamlit/config.toml", language="toml", label="Current `.streamlit/config.toml`")

with st.container(horizontal=True):
    st.page_link("app_pages/docs/auth_page.py", label="Previous: Users & roles", icon=icons.AUTH_ICON)
    st.space("stretch")
    st.page_link("app_pages/docs/helpers_page.py", label="Next: Helper reference", icon=icons.API_ICON)
