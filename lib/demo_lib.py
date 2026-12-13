"""Helpers for the showcase pages: render a demo with its explainer text and its own source code."""
import inspect
import textwrap
from collections.abc import Callable

import streamlit as st

from lib.icons import CODE_ICON, TIP_ICON


def function_body(fn: Callable) -> str:
    """Source of ``fn`` without its decorator/def line, dedented. The code shown is the code that runs."""
    lines = inspect.getsource(fn).splitlines()
    start = next(i for i, line in enumerate(lines) if line.lstrip().startswith("def ")) + 1
    return textwrap.dedent("\n".join(lines[start:])).strip()


def demo(title: str, explainer: str, fn: Callable[[], None], *,
         api: list[str] | None = None, tip: str | None = None) -> None:
    """One self-contained demo card.

    Args:
        title: card heading.
        explainer: markdown text: what the element is for and when to use it.
        fn: function that renders the live demo; its body is also shown as the code sample.
        api: Streamlit commands used, shown as badges (e.g. ["st.text_input"]).
        tip: optional best-practice note shown below the demo.
    """
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center", gap="xsmall"):
            st.markdown(f"##### {title}")
            st.space("stretch")
            for name in api or []:
                st.badge(name, color="gray")
        st.markdown(explainer)
        fn()
        if tip:
            st.caption(f"{TIP_ICON} **Tip:** {tip}")
        with st.expander("Show code", icon=CODE_ICON, type="compact"):
            st.code(function_body(fn), language="python")


def section_intro(text: str) -> None:
    """Short introduction at the top of a tab."""
    st.markdown(text)
    st.space("xsmall")
