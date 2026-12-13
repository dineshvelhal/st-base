"""Chat sample with a placeholder model. Replace generate_reply() to connect a real LLM."""
import logging
import time
from collections.abc import Iterator
from contextlib import contextmanager

import streamlit as st

from lib import icons
from lib.st_lib import page_header

LOG = logging.getLogger("chat_page")

HISTORY_KEY = "chat_history"

# Avatar image for each message role (st.chat_message accepts an image path).
AVATARS = {
    "user": "images/avatars/user.svg",
    "assistant": "images/avatars/ai.svg",
}

# Width of the message column vs. the empty column beside it.
MESSAGE_COLUMNS = [4, 1]

# User messages sit in containers keyed "user-msg-<n>". This rule puts their avatar on the right and
# right-aligns the text, like a typical chat app.
CHAT_CSS = """
<style>
[class*="st-key-user-msg-"] [data-testid="stChatMessage"] { flex-direction: row-reverse; }
[class*="st-key-user-msg-"] [data-testid="stChatMessageContent"] { text-align: right; }
</style>
"""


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


@contextmanager
def chat_bubble(role: str, index: int):
    """Show a chat message: assistant messages on the left, user messages on the right."""
    if role == "user":
        _, column = st.columns(MESSAGE_COLUMNS[::-1])
        with column, st.container(key=f"user-msg-{index}"), st.chat_message(role, avatar=AVATARS[role]):
            yield
    else:
        column, _ = st.columns(MESSAGE_COLUMNS)
        with column, st.chat_message(role, avatar=AVATARS[role]):
            yield


page_header("Chat", icons.CHAT_ICON, "A chat UI skeleton with streamed responses.")
st.html(CHAT_CSS)

history: list[dict] = st.session_state.setdefault(HISTORY_KEY, [])

with st.container(horizontal=True, horizontal_alignment="right"):
    if st.button("Clear chat", icon=icons.CLEAR_ICON, type="tertiary", disabled=not history):
        history.clear()
        st.rerun()

if not history:
    st.caption("Say hello to start the conversation.")

for i, message in enumerate(history):
    with chat_bubble(message["role"], i):
        st.markdown(message["content"])

if prompt := st.chat_input("Type a message"):
    history.append({"role": "user", "content": prompt})
    with chat_bubble("user", len(history) - 1):
        st.markdown(prompt)
    with chat_bubble("assistant", len(history)):
        reply = st.write_stream(generate_reply(history))
    history.append({"role": "assistant", "content": reply})
