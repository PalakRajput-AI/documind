# DOCUMIND - STREAMLIT APP
# Upload a document, ask questions, see the answer and its sources

import os
import re
import sys
import tempfile
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "core"))

from rag_pipeline import initialize_pipeline, process_document, ask_question

SAMPLE_PDF = ROOT / "owasp_llm_top10_2025.pdf"
SAMPLE_NAME = "OWASP Top 10 for LLM Applications 2025"
SAMPLE_QUESTIONS = [
    "Which CVE affected an LLM-powered email assistant?",
    "What are the three root causes of Excessive Agency?",
    "Which airline was sued because of its chatbot?",
]

# Label shown in the app -> mode used by the pipeline
ANSWER_MODES = {
    "Auto": "auto",
    "AI only": "generative",
    "Local only": "extractive",
}

USER_ICON = ":material/person:"
BOT_ICON = ":material/description:"


# PAGE SETUP

st.set_page_config(page_title="DocuMind", page_icon=BOT_ICON, layout="centered")

# Everything here belongs to one visitor and is not shared with others
defaults = {
    "store": None,          # search index and chunks
    "document_name": None,
    "is_sample": False,
    "chat_history": [],
    "file_id": None,        # last uploaded file, so it is processed only once
    "error": None,
    "next_question": None,  # set when a sample question is clicked
}
for key, value in defaults.items():
    st.session_state.setdefault(key, value)

state = st.session_state


# Loaded once and shared by all visitors, which saves memory
@st.cache_resource(show_spinner=False)
def get_model():
    return initialize_pipeline()


# HELPERS

def open_document(path, name, is_sample=False):
    """Reads a document and starts a new chat about it."""
    state.error = None
    try:
        with st.spinner(f"Reading {name}. The first time can take a minute."):
            store = process_document(str(path), get_model())
    except ValueError as error:
        state.error = str(error)
        return

    if not store:
        state.error = "This document could not be processed."
        return

    state.store = store
    state.document_name = name
    state.is_sample = is_sample
    state.chat_history = []


def open_upload(uploaded_file):
    """Saves the upload in a temporary folder that is deleted afterwards."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / os.path.basename(uploaded_file.name)
        path.write_bytes(uploaded_file.getvalue())
        open_document(path, uploaded_file.name)


def ask_later(question):
    state.next_question = question


def clear_chat():
    state.chat_history = []


def show_answer(answer, sources):
    # "$" would start a maths formula in Streamlit
    st.markdown(answer.replace("$", "\\$"))

    if sources:
        with st.expander(f"Sources ({len(sources)})"):
            for number, source in enumerate(sources, start=1):
                page = re.match(r"\[Page (\d+)\] ?", source["chunk"])
                text = source["chunk"][page.end():] if page else source["chunk"]
                label = f"Page {page.group(1)}" if page else f"Part {number}"
                with st.container(border=True):
                    st.markdown(f"**{label}**")
                    st.text(" ".join(text.split()))


# SIDEBAR

with st.sidebar:
    st.title("DocuMind")
    st.caption("Ask questions about your documents")

    uploaded_file = st.file_uploader(
        "Upload a document", type=["pdf", "docx", "txt"]
    )
    if uploaded_file and uploaded_file.file_id != state.file_id:
        state.file_id = uploaded_file.file_id
        open_upload(uploaded_file)

    mode_label = st.radio(
        "Answer mode",
        list(ANSWER_MODES),
        captions=[
            "AI answers, with local search as backup",
            "AI answers only",
            "Picks sentences from the document",
        ],
    )
    st.caption(
        "Auto and AI only send parts of your document to Groq. "
        "Local only does not."
    )

    if state.chat_history:
        st.button(
            "Clear chat", icon=":material/delete:",
            on_click=clear_chat, width="stretch"
        )

    st.divider()
    st.caption(
        "Built by Palak Rajput · "
        "[View code](https://github.com/PalakRajput-AI/documind)"
    )


# MAIN AREA

if state.error:
    st.error(state.error, icon=":material/error:")

if state.store is None:
    # Start screen
    st.title("Ask your documents anything")
    st.markdown(
        "Upload a PDF, Word or text file from the sidebar. "
        "You get an answer with the exact parts of the document it came from."
    )
    if st.button(
        "Try a sample document", type="primary", icon=":material/play_arrow:"
    ):
        open_document(SAMPLE_PDF, SAMPLE_NAME, is_sample=True)
        st.rerun()
    st.caption(f"The sample is {SAMPLE_NAME}, a 45-page security guide.")
    st.stop()


typed_question = st.chat_input("Ask a question about this document")
question = typed_question or state.next_question
state.next_question = None

st.subheader(state.document_name)
st.caption("Ready to search")

if not state.chat_history and not question:
    if state.is_sample:
        st.markdown("Try one of these questions, or type your own below.")
        for sample in SAMPLE_QUESTIONS:
            st.button(sample, on_click=ask_later, args=(sample,), width="stretch")
    else:
        st.markdown("Type your first question below.")

for chat in state.chat_history:
    with st.chat_message("user", avatar=USER_ICON):
        st.text(chat["question"])
    with st.chat_message("assistant", avatar=BOT_ICON):
        show_answer(chat["answer"], chat["sources"])

if question:
    with st.chat_message("user", avatar=USER_ICON):
        st.text(question)

    with st.chat_message("assistant", avatar=BOT_ICON):
        with st.spinner("Searching the document"):
            result = ask_question(
                question, get_model(), state.store, mode=ANSWER_MODES[mode_label]
            )
        answer = result["answer"] if result else "No answer found."
        sources = result["sources"] if result else []

    state.chat_history.append(
        {"question": question, "answer": answer, "sources": sources}
    )
    st.rerun()