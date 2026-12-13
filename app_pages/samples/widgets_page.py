"""Widgets showcase: every common input in Streamlit 1.68, with explainers and the code that renders it."""
import datetime
import logging

import pandas as pd
import streamlit as st

from lib import icons
from lib.demo_lib import demo, section_intro
from lib.st_lib import page_header

LOG = logging.getLogger("widgets_page")

page_header("Widgets", icons.WIDGETS_ICON,
            "Widgets are how users give input to your app. Each card explains a widget, shows it live, "
            "and has a **Show code** section with the exact code that renders it.")

with st.expander("How widgets work: read this first", icon=icons.DOCS_ICON, expanded=False):
    st.markdown("""
- **Every interaction reruns your script** from top to bottom. A widget call such as
  `name = st.text_input("Name")` simply *returns the current value* on each run.
- **Keys identify widgets.** Pass `key="..."` to read or set the value through `st.session_state["..."]`,
  and to keep two identical widgets apart. Without a key, Streamlit derives an identity from the label and parameters.
- **Callbacks** (`on_change=`, `on_click=`) run *before* the rest of the script, which is the cleanest place to
  update session state in response to an input.
- **Forms** (`st.form`) batch several inputs so the app reruns once, on submit, instead of on every change.
- **Widget values are lost** when a widget stops being rendered (for example after a page switch), unless you use
  `persist_state=` or keep the value in `st.session_state` yourself.
""")

text_tab, choice_tab, range_tab, button_tab, media_tab, form_tab, state_tab = st.tabs(
    ["Text & numbers", "Choices", "Sliders & dates", "Buttons", "Files & media", "Forms", "State & URL"],
    key="widgets_tab", bind="query-params")

# ======================================================================== text & numbers
with text_tab:
    section_intro("Free-form input. Use the most specific `type` so browsers show the right keyboard, "
                  "autofill and validation.")

    def text_basics():
        name = st.text_input("Full name", placeholder="Jane Doe", max_chars=50, icon=icons.USER_ICON,
                             help="Shown on your profile.")
        st.write(f"Returned value: `{name!r}`")

    demo("Text input", "The basic single-line input. It returns a `str` and commits when the user presses "
         "**Enter** or leaves the field. Add `placeholder`, `help`, `max_chars` and a leading `icon` to guide users.",
         text_basics, api=["st.text_input"])

    def text_types():
        c1, c2, c3 = st.columns(3)
        c1.text_input("Email", type="email", key="w_email")
        c2.text_input("Website", type="url", key="w_url")
        c3.text_input("Phone", type="phone", key="w_phone")
        c1.text_input("Password", type="password", key="w_password")
        c2.text_input("Search", type="search", key="w_search")

    demo("Specialised text types", "`type=` sets the native HTML input type. **email** and **url** validate their "
         "format automatically; **phone** brings up a numeric keypad on mobile; **search** shows a search icon and "
         "commits when cleared; **password** masks the text.",
         text_types, api=["st.text_input(type=...)"],
         tip="Try typing an invalid email and pressing Enter: the value is rejected in the browser, "
             "so your Python code never sees it.")

    def text_validation():
        code = st.text_input("Employee ID", placeholder="EMP-1234", required=True, key="w_emp",
                             validate=(r"^EMP-\d{4}$", "Use the format EMP-1234."))
        st.write(f"Accepted value: `{code!r}`")

    demo("Required fields & validation", "`required=True` blocks empty values. `validate=` takes a regular "
         "expression, or a `(regex, message)` pair for a friendly error. Validation runs **in the browser**, so "
         "invalid input never reaches Python.",
         text_validation, api=["required", "validate"],
         tip="Client-side checks improve UX but are not security: re-validate anything you store or act on.")

    def text_live():
        cities = ["Amsterdam", "Berlin", "Chennai", "Delhi", "Lisbon", "London", "Madrid", "Mumbai", "Paris", "Pune"]
        query = st.text_input("Filter cities", type="search", live=True, key="w_live")
        st.write([c for c in cities if query.lower() in c.lower()])

    demo("Live input", "By default text commits on Enter or blur. `live=True` commits after a 250 ms pause in "
         "typing, which is ideal for search-as-you-type. Pass a duration such as `live=\"500ms\"` when each "
         "update is expensive.",
         text_live, api=["live"])

    def text_area_and_numbers():
        notes = st.text_area("Notes", height=110, max_chars=500, placeholder="Multi-line text…", key="w_notes")
        c1, c2 = st.columns(2)
        qty = c1.number_input("Quantity", min_value=0, max_value=100, value=5, step=1, key="w_qty")
        price = c2.number_input("Unit price", min_value=0.0, value=9.99, step=0.5, format="%.2f",
                                icon=":material/euro:", key="w_price")
        st.write(f"{len(notes)} characters · total = **{qty * price:,.2f}**")

    demo("Text area & number input", "`st.text_area` is for multi-line text; set `height` in pixels. "
         "`st.number_input` returns an `int` or `float` depending on the types you pass for `value`, `min_value` and "
         "`step`, and has +/- buttons.",
         text_area_and_numbers, api=["st.text_area", "st.number_input"],
         tip="Mixing int and float arguments in number_input raises an error; keep them the same type.")

# ======================================================================== choices
with choice_tab:
    section_intro("Pick from a set of options. Rule of thumb: **2–5 options → radio, pills or segmented control "
                  "(all visible)**; **more options → selectbox or multiselect (searchable dropdown)**.")

    def choice_dropdowns():
        c1, c2 = st.columns(2)
        country = c1.selectbox("Country", ["India", "Germany", "UK", "USA"], index=None,
                               placeholder="Choose a country", key="w_country")
        tags = c2.multiselect("Tags", ["python", "streamlit", "data", "ml", "ui"], default=["python"],
                              max_selections=3, key="w_tags")
        c1.selectbox("Colour (type to add your own)", ["Red", "Green", "Blue"], accept_new_options=True,
                     key="w_colour")
        st.write(f"country = `{country!r}` · tags = `{tags}`")

    demo("Selectbox & multiselect", "Dropdowns with fuzzy search. `index=None` starts with no selection (the value is "
         "`None`), `max_selections` caps a multiselect, and `accept_new_options=True` lets users type a value that "
         "isn't in the list.",
         choice_dropdowns, api=["st.selectbox", "st.multiselect"])

    def choice_visible():
        plan = st.radio("Plan", ["Free", "Pro", "Enterprise"], horizontal=True, key="w_plan",
                        captions=["For trying out", "For small teams", "SSO and audit logs"])
        view = st.segmented_control("View", ["Day", "Week", "Month"], default="Week", key="w_view")
        channels = st.pills("Notify me by", ["Email", "Chat", "SMS", "Phone"], selection_mode="multi",
                            default=["Email"], key="w_channels")
        st.write(f"plan = `{plan}` · view = `{view}` · channels = `{channels}`")

    demo("Radio, segmented control & pills", "All options stay visible. **Radio** suits a short list that needs "
         "captions. **Segmented control** reads like a toggle group, good for switching views. **Pills** are compact "
         "chips, good for filters; both support `selection_mode=\"multi\"`.",
         choice_visible, api=["st.radio", "st.segmented_control", "st.pills"],
         tip="Segmented control and pills return None when the user deselects; pass required=True to prevent that.")

    def choice_booleans():
        c1, c2 = st.columns(2)
        agree = c1.checkbox("I accept the terms", key="w_agree")
        dark = c2.toggle("Email notifications", value=True, key="w_notify")
        st.write(f"agree = `{agree}` · notifications = `{dark}`")

    demo("Checkbox & toggle", "Both return a `bool`. Use a **checkbox** for consent or for selecting items, and a "
         "**toggle** for a setting that takes effect immediately.",
         choice_booleans, api=["st.checkbox", "st.toggle"])

# ======================================================================== sliders & dates
with range_tab:
    section_intro("Numeric ranges and calendar values.")

    def range_sliders():
        temp = st.slider("Temperature (°C)", -10, 40, 21, key="w_temp")
        budget = st.slider("Budget range", 0, 10_000, (2_000, 6_000), step=500, format="$%d", key="w_budget")
        size = st.select_slider("T-shirt size", ["XS", "S", "M", "L", "XL"], value="M", key="w_size")
        st.write(f"temp = `{temp}` · budget = `{budget}` · size = `{size}`")

    demo("Sliders", "Pass a single `value` for one handle, or a tuple for a **range** (the return value is then a "
         "tuple too). `format` controls the label. `st.select_slider` slides over any ordered list, such as sizes "
         "or ratings.",
         range_sliders, api=["st.slider", "st.select_slider"])

    def range_dates():
        today = datetime.date.today()
        c1, c2 = st.columns(2)
        due = c1.date_input("Due date", today, min_value=today, format="DD/MM/YYYY", key="w_due")
        period = c2.date_input("Reporting period", (today - datetime.timedelta(days=30), today), key="w_period")
        alarm = c1.time_input("Reminder time", datetime.time(9, 0), step=datetime.timedelta(minutes=30),
                              key="w_time")
        meeting = c2.datetime_input("Meeting", datetime.datetime.combine(today, datetime.time(14, 0)),
                                    key="w_meeting")
        st.write(f"due = `{due}` · period = `{period}` · reminder = `{alarm}` · meeting = `{meeting}`")

    demo("Dates & times", "`st.date_input` returns a `date`, or a tuple when you pass a pair as the value (a range "
         "picker). `st.time_input` steps in 15-minute increments by default. `st.datetime_input` picks both in one "
         "control.",
         range_dates, api=["st.date_input", "st.time_input", "st.datetime_input"],
         tip="While the user is still picking a range, date_input may return a 1-tuple; check len() before unpacking.")

# ======================================================================== buttons
with button_tab:
    section_intro("Buttons trigger actions. `st.button` returns `True` only on the single run right after a "
                  "click, so put the action directly under the `if`, or use an `on_click` callback.")

    def button_styles():
        with st.container(horizontal=True):
            st.button("Primary", type="primary", icon=icons.CHECK_ICON, key="w_b1")
            st.button("Secondary", icon=icons.EDIT_ICON, key="w_b2")
            st.button("Tertiary", type="tertiary", key="w_b3")
            st.button("Disabled", disabled=True, key="w_b4")
            st.button("Icon right", icon=":material/arrow_forward:", icon_position="right", key="w_b5")

    demo("Button styles", "Use one **primary** button per area for the main action, **secondary** for the rest, and "
         "**tertiary** (text-only) for low-emphasis actions such as *Cancel* or *Clear*.",
         button_styles, api=["st.button(type=...)"])

    def button_callbacks():
        st.session_state.setdefault("w_clicks", 0)

        def increment(step: int):
            st.session_state["w_clicks"] += step

        with st.container(horizontal=True, vertical_alignment="center"):
            st.button("+1", on_click=increment, args=(1,), key="w_inc1")
            st.button("+10", on_click=increment, args=(10,), key="w_inc10")
            st.button("Save (Ctrl+S)", shortcut="Ctrl+S", icon=icons.KEYBOARD_ICON, key="w_save",
                      on_click=lambda: st.toast("Saved via shortcut!", icon=icons.SUCCESS_ICON))
            st.metric("Clicks", st.session_state["w_clicks"], width="content")

    demo("Callbacks & keyboard shortcuts", "`on_click` (with `args`/`kwargs`) runs **before** the script reruns, so "
         "the new state is already there when the page redraws. `shortcut=\"Ctrl+S\"` binds a keyboard shortcut "
         "to the button.",
         button_callbacks, api=["on_click", "shortcut"],
         tip="The keys C and R are reserved by Streamlit and can't be used in shortcuts.")

    def button_navigation():
        csv = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]}).to_csv(index=False)
        with st.container(horizontal=True):
            st.download_button("Download CSV", csv, file_name="example.csv", mime="text/csv",
                               icon=icons.DOWNLOAD_ICON, on_click="ignore", key="w_dl")
            st.link_button("Streamlit docs", "https://docs.streamlit.io", icon=icons.LINK_ICON)
            st.page_link("app_pages/samples/layout_page.py", label="Go to the Layout page", icon=icons.LAYOUT_ICON)
        action = st.menu_button("More actions", ["Duplicate", "Archive", "Delete"], icon=icons.MORE_ICON,
                                key="w_menu")
        if action:
            st.info(f"You chose **{action}**")

    demo("Download, links & menus", "`st.download_button` sends data to the browser; `on_click=\"ignore\"` avoids a "
         "rerun. `st.link_button` opens an external URL, and `st.page_link` moves to another page in this app. "
         "`st.menu_button` is a dropdown of actions that returns the chosen item once.",
         button_navigation, api=["st.download_button", "st.link_button", "st.page_link", "st.menu_button"])

    def button_feedback():
        c1, c2, c3 = st.columns(3)
        thumbs = c1.feedback("thumbs", key="w_thumbs")
        faces = c2.feedback("faces", key="w_faces")
        stars = c3.feedback("stars", key="w_stars")
        st.write(f"thumbs = `{thumbs}` · faces = `{faces}` · stars = `{stars}`")

    demo("Feedback", "A ready-made rating widget that returns the selected **index** (thumbs: 0–1, faces and stars: "
         "0–4) or `None`. Handy under chat answers or reports.",
         button_feedback, api=["st.feedback"])

# ======================================================================== files & media
with media_tab:
    section_intro("Upload files and capture media. Uploaded files arrive as in-memory `UploadedFile` objects "
                  "that behave like files opened in binary mode.")

    def media_upload():
        files = st.file_uploader("Upload CSV files", type=["csv"], accept_multiple_files=True, key="w_files")
        for f in files:
            df = pd.read_csv(f)
            st.write(f"**{f.name}**: {len(df)} rows × {len(df.columns)} columns")
            st.dataframe(df.head(), height=150)

    demo("File uploader", "`type=` restricts extensions and `accept_multiple_files=True` returns a list. The default "
         "size limit is 200 MB per file; change it with `server.maxUploadSize` in `config.toml`, or per widget with "
         "`max_upload_size`.",
         media_upload, api=["st.file_uploader"])

    def media_capture():
        c1, c2 = st.columns(2)
        with c1:
            if st.toggle("Enable camera", key="w_cam_on", help="The browser asks for permission first."):
                photo = st.camera_input("Take a photo", key="w_cam")
                if photo:
                    st.image(photo, width=200)
        with c2:
            audio = st.audio_input("Record a voice note", key="w_audio")
            if audio:
                st.audio(audio)

    demo("Camera & audio", "`st.camera_input` takes a snapshot from the webcam and `st.audio_input` records from the "
         "microphone (16 kHz by default, a good fit for speech-to-text). Both return an `UploadedFile`.",
         media_capture, api=["st.camera_input", "st.audio_input"],
         tip="Put the camera behind a toggle, as here, so the browser doesn't ask for camera access on page load.")

    def media_colour():
        colour = st.color_picker("Brand colour", "#4F6BED", key="w_colour_pick")
        st.markdown(f"<div style='height:28px;width:120px;border-radius:6px;background:{colour}'></div>",
                    unsafe_allow_html=True)

    demo("Colour picker", "Returns a hex string such as `#4F6BED`.", media_colour, api=["st.color_picker"])

# ======================================================================== forms
with form_tab:
    section_intro("Normally every widget change reruns the app. A **form** groups inputs so nothing runs until "
                  "the user clicks submit, which is better for multi-field entry and expensive processing.")

    def form_basic():
        with st.form("w_signup", clear_on_submit=True):
            st.markdown("**Sign up**")
            c1, c2 = st.columns(2)
            name = c1.text_input("Name", required=True)
            email = c2.text_input("Email", type="email", required=True)
            role = st.selectbox("Role", ["Developer", "Analyst", "Manager"])
            newsletter = st.checkbox("Subscribe to the newsletter")
            submitted = st.form_submit_button("Create account", type="primary", icon=icons.ADD_USER_ICON)
        if submitted:
            st.success(f"Created **{name}** ({email}), role {role}, newsletter: {newsletter}")

    demo("Form with submit", "Inside a form only `st.form_submit_button` can trigger a rerun. `required=True` fields "
         "block submission until they're filled, and `clear_on_submit=True` resets the inputs afterwards.",
         form_basic, api=["st.form", "st.form_submit_button"],
         tip="Handle the result after the `with st.form` block, using the submit button's return value.")

    def form_layout():
        with st.form("w_filters", border=True, width=520):
            with st.container(horizontal=True, vertical_alignment="bottom"):
                st.text_input("Keyword", key="w_kw")
                st.selectbox("Status", ["Any", "Open", "Closed"], key="w_status")
                applied = st.form_submit_button("Apply", icon=icons.FILTER_ICON)
        if applied:
            st.write(f"Filtering on `{st.session_state['w_kw']}` / `{st.session_state['w_status']}`")

    demo("Inline filter form", "Forms accept any layout inside, such as a horizontal container for a compact filter "
         "bar. `width=` limits how wide the form is.",
         form_layout, api=["st.form(width=...)"])

# ======================================================================== state & url
with state_tab:
    section_intro("Ways to keep and share widget values beyond a single run.")

    def state_session():
        st.text_input("Your name", key="w_state_name")
        if st.button("Reset name", key="w_reset"):
            del st.session_state["w_state_name"]
            st.rerun()
        st.write("session_state value:", st.session_state.get("w_state_name"))

    demo("Keys & session state", "A widget with `key=\"x\"` stores its value in `st.session_state[\"x\"]`. Read it "
         "anywhere, or delete it to reset the widget.",
         state_session, api=["key", "st.session_state"],
         tip="Don't set a widget's value through session_state *and* pass a default value; Streamlit warns about it.")

    def state_on_change():
        def unit_changed():
            st.toast(f"Units changed to {st.session_state['w_units']}")

        st.radio("Units", ["Metric", "Imperial"], horizontal=True, key="w_units", on_change=unit_changed)

    demo("on_change callbacks", "`on_change` runs when the user changes a widget, before the rerun. Use it for side "
         "effects such as notifications, recalculations or resetting dependent widgets.",
         state_on_change, api=["on_change"])

    def state_url():
        st.selectbox("Region", ["EMEA", "APAC", "Americas"], key="region", bind="query-params")
        st.pills("Products", ["Cloud", "Data", "AI"], selection_mode="multi", key="products", bind="query-params")
        st.caption(f"Current query params: `{dict(st.query_params)}`")

    demo("Values in the URL", "`bind=\"query-params\"` mirrors the value in the browser URL (the `key` becomes the "
         "parameter name). Bookmarks and shared links reopen the page in the same state. The tabs on this page use "
         "it too: look for `widgets_tab=` in the address bar.",
         state_url, api=["bind=\"query-params\""])

    def state_persist():
        st.text_area("Draft (kept across pages)", key="w_draft", persist_state="session", height=90)
        st.text_input("Scratch (cleared when you leave)", key="w_scratch")

    demo("Values that survive page switches", "Normally a widget's value is dropped when it isn't rendered, for example "
         "after visiting another page. `persist_state=\"session\"` keeps it for the whole session; `\"page\"` keeps it "
         "only while you stay on this page. Type in both fields, go to another page and come back.",
         state_persist, api=["persist_state"])
