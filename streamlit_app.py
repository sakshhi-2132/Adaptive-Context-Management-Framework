
import streamlit as st

from conversation_manager import save_conversation
from memory_manager import get_memories
from context_selector import select_context
from ai_model import generate_ai_response


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Adaptive Context Management",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Adaptive Context Management")
st.caption("Intelligent Long-Term Memory Chatbot")


# ---------------------------------
# SESSION INITIALIZATION
# ---------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------------------------
# SIDEBAR
# ---------------------------------

with st.sidebar:

    st.header("Conversation")

    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("📂 Upload Documents")

    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

    if uploaded_file:
        st.info("PDF processing will be implemented in the next phase.")

    st.divider()

    st.subheader("🧠 Memory Management")

    try:
        memories = get_memories()

        st.metric("Stored Memories", len(memories))

        with st.expander("View Saved Memories"):

            if memories:
                for memory in memories:

                    st.write(f"**ID:** {memory[0]}")
                    st.write(memory[1])
                    st.write(f"Importance: {memory[2]}")
                    st.divider()

            else:
                st.info("No memories stored yet.")

    except Exception as e:
        st.error(f"Memory error: {e}")

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ---------------------------------
# DISPLAY CHAT HISTORY
# ---------------------------------

st.subheader("Chat with AI")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# ---------------------------------
# USER INPUT
# ---------------------------------

user_input = st.chat_input("Ask something...")


if user_input:

    # Display user question
    with st.chat_message("user"):
        st.write(user_input)

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    try:

        # STEP 1: Retrieve and select relevant memories
        selected_memories, tokens_used = select_context(
            user_input,
            token_budget=100,
            top_k=10
        )

        # STEP 2: Prepare context for AI
        context = "\n".join(
            [
                item["memory"]
                for item in selected_memories
            ]
        )

        # STEP 3: Generate AI response
        with st.spinner("Thinking and retrieving memories..."):

            response = generate_ai_response(
                user_input,
                context
            )

        # STEP 4: Save conversation and extract memories
        save_conversation(
            user_input,
            response
        )

        # STEP 5: Display AI response
        with st.chat_message("assistant"):

            st.write(response)

            with st.expander("🔍 Retrieved Context Details"):

                if selected_memories:

                    for item in selected_memories:

                        st.write("Memory:", item["memory"])
                        st.write(
                            "Relevance:",
                            item["similarity"]
                        )
                        st.write(
                            "Importance:",
                            item["importance"]
                        )
                        st.write(
                            "Priority:",
                            item["priority"]
                        )
                        st.divider()

                else:
                    st.info("No relevant memories retrieved.")

                st.write("Tokens used:", tokens_used)
                st.write("Token budget:", 100)

        # Store AI response in session
        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

    except Exception as e:

        st.error(f"Error generating response: {e}")

        st.info(
            "Please check your API key, database and backend files."
        )
