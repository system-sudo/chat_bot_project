import streamlit as st
import uuid

from azure_openai import get_movie_recommendation
from langfuse_service import log_recommendation


st.set_page_config(
    page_title="MovieBot",
    page_icon="🎬",
    layout="centered"
)

st.markdown(
    """
    <style>

    .block-container {
        max-width: 850px;
        padding-top: 2rem;
    }

    .movie-title {
        text-align: center;
        color: #E50914;
        font-size: 48px;
        font-weight: bold;
    }

    .movie-subtitle {
        text-align: center;
        color: #A0A0A0;
        margin-bottom: 25px;
    }

    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="movie-title">🎬 MovieBot</div>
    <div class="movie-subtitle">
        Discover your next favorite movie
    </div>
    """,
    unsafe_allow_html=True
)

# Session State Initialization

if "messages" not in st.session_state:
    st.session_state.messages = []

if "step" not in st.session_state:
    st.session_state.step = "actor"

if "actor" not in st.session_state:
    st.session_state.actor = ""

if "actress" not in st.session_state:
    st.session_state.actress = ""

if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
# Welcome Message

if len(st.session_state.messages) == 0:

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": (
                "👋 Welcome to MovieBot!\n\n"
                "Who is your favorite actor?"
            )
        }
    )

# Display Chat History

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input

user_input = st.chat_input(
    "Type your answer here..."
)

if user_input:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    # Actor Step

    if st.session_state.step == "actor":

        st.session_state.actor = user_input

        bot_reply = (
            f"🎬 Nice! You like **{user_input}**.\n\n"
            "Who is your favorite actress?"
        )

        st.session_state.step = "actress"

    # Actress Step

    elif st.session_state.step == "actress":

        st.session_state.actress = user_input

        with st.spinner("🍿 Finding the perfect movie..."):

            recommendation = get_movie_recommendation(
                actor=st.session_state.actor,
                actress=st.session_state.actress
            )

            try:

                log_recommendation(
                    actor=st.session_state.actor,
                    actress=st.session_state.actress,
                    recommendation=recommendation,
                    user_id=st.session_state.user_id,
                    session_id=st.session_state.session_id
                )

            except Exception as e:

                print(f"Langfuse Error: {e}")

        bot_reply = (
            f"{recommendation}\n\n"
            "🍿 Would you like another recommendation?\n\n"
            "Type **yes** to continue or **bye** to exit."
        )

        st.session_state.step = "another_movie"

    # Continue / Exit

    elif st.session_state.step == "another_movie":

        if user_input.lower() in [
            "bye",
            "exit",
            "quit",
            "no",
            "thanks",
            "thank you"
        ]:

            bot_reply = (
                "👋 Thanks for using MovieBot!\n\n"
                "Enjoy your movie night 🍿"
            )

            st.session_state.step = "ended"

        else:

            st.session_state.actor = ""
            st.session_state.actress = ""

            st.session_state.step = "actor"

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": (
                        "🎬 Great!\n\n"
                        "Who is your favorite actor?"
                    )
                }
            )

            st.rerun()

    else:

        bot_reply = (
            "👋 Thanks for using MovieBot!\n\n"
            "Refresh the page to start a new conversation."
        )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": bot_reply
        }
    )

    st.rerun()