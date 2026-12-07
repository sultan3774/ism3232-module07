# app.py
# Author: Sultan Ali

import streamlit as st

from agent import SupportChatbot
from database import (
    all_repairs,
    approve_request,
    create_tables,
    part_names,
    reject_request,
    repairs_by_status,
    set_part_stock,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import BOT_NAME, DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import SpokewellTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    st.markdown(text.replace("$", "\\$"))


st.set_page_config(page_title=BOT_NAME)
st.title("Spokewell Bike Repair")

create_tables(DB_FILE)

choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])

st.sidebar.caption(
    "If Ollama is not running, keyword rules answer instead. "
    "They can look things up but cannot file a pickup change."
)

if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot(
        BOT_NAME,
        INSTRUCTIONS,
        SpokewellTools(DB_FILE),
        KeywordModel(),
    )

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    prompt = st.chat_input(
        "Ask Spoke about a repair, a part, or a pickup change"
    )

    if prompt:
        with st.spinner("Spoke is thinking..."):
            if bot.needs_human(prompt):
                reply = bot.respond(prompt)
                bot.history.append(
                    {
                        "role": "user",
                        "content": "[Sensitive message hidden]",
                    }
                )
                bot.history.append(
                    {
                        "role": "assistant",
                        "content": reply,
                    }
                )
            else:
                bot.respond(prompt)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.header("Pending Change Requests")

    requests = waiting_requests(DB_FILE)

    if not requests:
        st.info("No pending requests.")

    for request in requests:
        number = request["number"]

        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['ticket_id']} to {request['new_value']}"
        )

        if approve_col.button("Approve", key=f"approve_{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject_{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.header("All Repairs")
    st.dataframe(all_repairs(DB_FILE))

    st.header("Repairs by Status")
    st.dataframe(repairs_by_status(DB_FILE))

    st.header("Update Part Stock")

    with st.form("restock"):
        name = st.selectbox("Part", part_names(DB_FILE))
        stock = st.number_input("New stock", min_value=0, step=1)

        if st.form_submit_button("Save"):
            set_part_stock(DB_FILE, name, int(stock))
            st.session_state.notice = f"The {name} now has {int(stock)} in stock."
            st.rerun()