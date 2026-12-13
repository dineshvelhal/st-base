"""Chat sample with a placeholder model. Replace generate_reply() to connect a real LLM."""
import logging
import time
from collections.abc import Iterator

import streamlit as st

from lib import icons
from lib.st_lib import page_header

LOG = logging.getLogger("chat_page")

HISTORY_KEY = "chat_history"


def generate_reply(history: list[dict]) -> Iterator[str]:
    """Yield the assistant reply in chunks.

    TODO: replace this echo stub with a real LLM call, for example with the Anthropic SDK:

        client = anthropic.Anthropic()
        with client.messages.stream(model="claude-sonnet-5-5", max_tokens=1024, messages=history) as stream:
            yield from stream.text_stream
    """
    prompt = history[-1]["content"]
    reply = (f"You said: “{prompt}”. This is a placeholder reply. "
             "Edit `generate_reply()` in `app_pages/samples/chat_page.py` to connect a real model.")
    for word in reply.split(" "):
        yield word + " "
        time.sleep(0.03)


page_header("Chat", icons.CHAT_ICON, "A chat UI skeleton with streamed responses.")

history: list[dict] = st.session_state.setdefault(HISTORY_KEY, [])

with st.container(horizontal=True, horizontal_alignment="right"):
    if st.button("Clear chat", icon=icons.CLEAR_ICON, type="tertiary", disabled=not history):
        history.clear()
        st.rerun()

if not history:
    st.caption("Say hello to start the conversation.")

for message in history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Type a message"):
    history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        reply = st.write_stream(generate_reply(history))
    history.append({"role": "assistant", "content": reply})
