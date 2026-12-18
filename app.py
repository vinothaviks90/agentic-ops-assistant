"""Agentic Operations Assistant - Streamlit chat UI.
Run:  streamlit run app.py   (then open http://localhost:8501)"""
import streamlit as st

import agent

st.set_page_config(page_title="Ops Assistant", page_icon="🛠️")
st.title("🛠️ Agentic Operations Assistant")
st.caption(
    "Bedrock-powered · read-only in phase 1 · tools: S3 logs, CloudWatch, "
    "ServiceNow, AutoSys"
)

if "history" not in st.session_state:
    st.session_state.history = []  # Bedrock-format messages
if "display" not in st.session_state:
    st.session_state.display = []  # (role, text) pairs for rendering

for role, text in st.session_state.display:
    with st.chat_message(role):
        st.markdown(text)

if prompt := st.chat_input("Ask about logs, jobs, incidents..."):
    st.session_state.display.append(("user", prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.history.append(
        {"role": "user", "content": [{"text": prompt}]}
    )
    with st.chat_message("assistant"):
        with st.spinner("Checking systems..."):
            answer = agent.run_agent(st.session_state.history)
        st.markdown(answer)
    st.session_state.display.append(("assistant", answer))
