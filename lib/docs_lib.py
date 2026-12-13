"""Helpers for the documentation pages. Docs read the real source files and docstrings, so they can't drift."""
import inspect
from pathlib import Path
from types import ModuleType

import streamlit as st

from lib.icons import CODE_ICON


def show_file(path: str, language: str = "python", label: str | None = None, expanded: bool = False) -> None:
    """Show a project file's current content in an expander."""
    with st.expander(label or f"`{path}`", icon=CODE_ICON, expanded=expanded):
        st.code(Path(path).read_text(encoding="utf-8"), language=language, line_numbers=True)


def api_reference(module: ModuleType, exclude: tuple[str, ...] = ()) -> None:
    """List the public functions and classes defined in ``module`` with their signatures and docstrings."""
    members = []
    for name, obj in vars(module).items():
        target = getattr(obj, "__wrapped__", obj)  # unwrap @st.cache_data / @st.cache_resource
        if (not name.startswith("_") and name not in exclude
                and (inspect.isfunction(target) or inspect.isclass(target))
                and getattr(target, "__module__", None) == module.__name__):
            members.append((name, target))
    members.sort(key=lambda m: inspect.getsourcelines(m[1])[1])  # source order
    for name, obj in members:
        target = obj
        try:
            sig = str(inspect.signature(target))
        except (TypeError, ValueError):
            sig = "(...)"
        kind = "class" if inspect.isclass(obj) else "def"
        st.code(f"{kind} {name}{sig}", language="python")
        doc = inspect.getdoc(target)
        st.markdown(doc if doc else "_No docstring._")
        if inspect.isclass(obj):
            for m_name, method in inspect.getmembers(obj, inspect.isfunction):
                if not m_name.startswith("_"):
                    m_doc = (inspect.getdoc(method) or "").split("\n")[0]
                    st.markdown(f"- `{m_name}{inspect.signature(method)}`" + (f": {m_doc}" if m_doc else ""))
        st.space("xsmall")


def module_constants(module: ModuleType) -> dict:
    """Upper-case module-level constants, e.g. from lib.settings."""
    return {k: v for k, v in vars(module).items() if k.isupper()}
