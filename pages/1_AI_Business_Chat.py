
import streamlit as st
import pandas as pd
from src.business_assistant import answer_business_question

st.set_page_config(
    page_title="AI Business Chat",
    page_icon="💬",
    layout="wide"
)

# Modern page styling
st.markdown("""

<style>
.stApp {
    background-color: #0f172a;
    color: #f8fafc;
}

header[data-testid="stHeader"] {
    background-color: #0f172a;
}

.chat-header {
    padding: 28px;
    border-radius: 18px;
    background: linear-gradient(135deg, #312e81, #7c3aed);
    margin-bottom: 24px;
}

.chat-header h1 {
    color: #ffffff !important;
}

.chat-header p {
    color: #e0e7ff !important;
}

h2, h3, p, label {
    color: #f1f5f9;
}

div[data-testid="stChatMessage"] {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 16px;
}

div[data-testid="stChatMessage"] p {
    color: #f8fafc !important;
}

div[data-testid="stChatInput"] {
    background-color: #1e293b;
}

div[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    background-color: #1e293b !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #cbd5e1 !important;
}

.stButton > button {
    background-color: #312e81;
    color: #ffffff !important;
    border: 1px solid #6366f1;
    border-radius: 10px;
}

.stButton > button:hover {
    background-color: #4338ca;
    border-color: #818cf8;
}
</style>

""", unsafe_allow_html=True)

st.markdown("""
<div class="chat-header">
    <h1>💬 AI Business Assistant</h1>
    <p>Ask questions about your sales, profit, products and regions.</p>
</div>
""", unsafe_allow_html=True)

# Dataset upload for this separate page
st.subheader("📂 Business Dataset")

uploaded_file = st.file_uploader(
    "Upload your CSV or Excel file",
    type=["csv", "xlsx"],
    key="business_chat_upload"
)

df = None

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        st.success(f"Dataset loaded: {len(df)} rows and {len(df.columns)} columns")

    except Exception as error:
        st.error(f"Could not read the file: {error}")

st.divider()

# Suggested questions
st.subheader("✨ Try asking")

suggestions = [
    "What are my total sales?",
    "What is my total profit?",
    "Which product generates the highest profit?",
    "Which region performs best?",
    "Summarize my business performance."
]

cols = st.columns(2)

for index, question in enumerate(suggestions):
    with cols[index % 2]:
        if st.button(question, use_container_width=True):
            st.session_state["business_chat_pending"] = question

# Chat history
if "business_chat_history" not in st.session_state:
    st.session_state["business_chat_history"] = []

for message in st.session_state["business_chat_history"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Process typed or suggested questions
typed_question = st.chat_input("Ask about your business...")

question = typed_question

if not question and "business_chat_pending" in st.session_state:
    question = st.session_state.pop("business_chat_pending")

if question:
    st.session_state["business_chat_history"].append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        if df is None:
            response = (
                "Please upload your business CSV or Excel file above "
                "so I can answer using your data."
            )
        else:
            response = answer_business_question(df, question)

        st.markdown(response)

    st.session_state["business_chat_history"].append({
        "role": "assistant",
        "content": response
    })
