import streamlit as st

from agent import SupportChatbot
from database import (
    all_repairs,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import BOT_NAME, DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SpokewellTools

st.set_page_config(page_title=BOT_NAME)
st.title(BOT_NAME)

create_tables(DB_FILE)

if "bot" not in st.session_state:
    model = FallbackModel(
        OllamaModel(MODEL_NAME),
        KeywordModel(),
    )
    st.session_state.bot = SupportChatbot(
        BOT_NAME,
        INSTRUCTIONS,
        SpokewellTools(DB_FILE),
        model,
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("How can we help you?")

    if prompt:
        if st.session_state.bot.needs_human(prompt.lower()):
            st.warning("Please contact a staff member.")
        else:
            reply = st.session_state.bot.respond(prompt)

            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.rerun()

with staff_tab:
    st.header("Pending Change Requests")

    requests = waiting_requests(DB_FILE)

    if not requests:
        st.info("No pending requests.")

    for request in requests:
        number = request["number"]
        st.write(request)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Approve", key=f"approve_{number}"):
                approve_request(DB_FILE, number)
                st.rerun()

        with col2:
            if st.button("Reject", key=f"reject_{number}"):
                reject_request(DB_FILE, number)
                st.rerun()

    st.header("All Repairs")
    st.dataframe(all_repairs(DB_FILE))
