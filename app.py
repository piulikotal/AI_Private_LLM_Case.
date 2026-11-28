
import sys
from pathlib import Path

import streamlit as st

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent
SRC_DIR = PROJECT_DIR / "src"

sys.path.insert(0, str(SRC_DIR))

# Import the grounded QA function
from grounded_qa import generate_grounded_answer


# Page configuration
st.set_page_config(
    page_title="NEET College Admission Assistant",
    page_icon="🎓",
    layout="wide"
)

# Application heading
st.title("🎓 NEET College Admission AI Assistant")

st.write(
    "Ask questions about college tuition fees and state bond information."
)

st.info(
    "Demo application: All college and admission information "
    "in this project is fictional sample data, not official information."
)

# Sidebar filters
st.sidebar.header("Search Filters")

college_options = [
    "All Colleges",
    "Sunrise Medical College",
    "Green Valley Medical College",
    "City Medical College",
    "National Medical College",
    "Riverbank Medical College",
    "Eastern Medical College"
]

session_options = [
    "All Sessions",
    "2025-26",
    "2026-27"
]

selected_college = st.sidebar.selectbox(
    "Select College",
    college_options
)

selected_session = st.sidebar.selectbox(
    "Select Academic Session",
    session_options
)

st.sidebar.divider()

st.sidebar.write("Supported languages:")
st.sidebar.write("- English")
st.sidebar.write("- Bengali")
st.sidebar.write("- Hindi")

if st.sidebar.button("Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()


# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# User question input
question = st.chat_input(
    "Ask your college admission question..."
)

if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Convert filter selections
    college_filter = (
        None if selected_college == "All Colleges"
        else selected_college
    )

    session_filter = (
        None if selected_session == "All Sessions"
        else selected_session
    )

    # Generate grounded answer
    with st.chat_message("assistant"):

        with st.spinner("Searching the available documents..."):

            try:
                answer = generate_grounded_answer(
                    question,
                    session=session_filter,
                    college=college_filter
                )

            except Exception as error:
                answer = (
                    "An error occurred while processing your question. "
                    "Please try again."
                )
                st.error(str(error))

        st.markdown(answer)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# Footer
st.divider()

st.caption(
    "NEET College Admission Assistant | "
    "Retrieval-Augmented Question Answering Demo"
)
