import os
from constants import OPENAI_API_KEY, VECTOR_STORE_ID, ASSISTANT_ID, STATEMENTS_DIR, OUT_DIR
import streamlit as st
from streamlit_lottie import st_lottie
from utils import does_file_have_pdf_extension, store_pdf_file, load_lottieurl
from app_utils import logger
from openai_client.uploader import VectorStoreUploader
from reporting.report_generator import ReportGenerator


lottie_file = load_lottieurl()

st.set_page_config(page_title="loan_gpt")
st_lottie(lottie_file, height=175, quality="medium")

st.title("**Loan Check: Business Loan Analysis**")

if "uploaded" not in st.session_state:
    st.session_state["uploaded"] = False
    st.session_state["filename"] = None
    st.session_state["initial_report_md"] = None

if "agent" not in st.session_state:
    st.session_state["agent"] = None
if "messages" not in st.session_state:
    st.session_state["messages"] = []


def reset():
    st.session_state["uploaded"] = False
    st.session_state["filename"] = None
    st.session_state["initial_report_md"] = None
    st.session_state["agent"] = None
    st.session_state["messages"] = []


if not OPENAI_API_KEY or not VECTOR_STORE_ID or not ASSISTANT_ID:
    st.error("OPENAI_API_KEY, VECTOR_STORE_ID, and ASSISTANT_ID must be set as environment variables.")
else:
    os.makedirs(STATEMENTS_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

if not st.session_state["uploaded"] and OPENAI_API_KEY and VECTOR_STORE_ID and ASSISTANT_ID:
    st.write("Upload a company report (PDF) to analyze and generate a comprehensive report.")
    input_file = st.file_uploader("Choose a PDF file")

    if input_file and does_file_have_pdf_extension(input_file):
        path = store_pdf_file(input_file, STATEMENTS_DIR)
        scs = st.success("File successfully uploaded")
        filename = input_file.name

        with st.spinner("Uploading to vector store and preparing analysis..."):
            logger.info(f"Preparing upload from: {STATEMENTS_DIR}")
            uploader = VectorStoreUploader(vector_store_id=VECTOR_STORE_ID, api_key=OPENAI_API_KEY)
            uploader.upload_local_folder(STATEMENTS_DIR)
        scs.empty()

        st.session_state["uploaded"] = True
        st.session_state["filename"] = filename

        st.rerun()

if st.session_state["uploaded"] and OPENAI_API_KEY and VECTOR_STORE_ID and ASSISTANT_ID:
    st.write("Here is the comprehensive analysis for the uploaded report:")
    st.button("Upload New PDF", on_click=reset)

    if not st.session_state["initial_report_md"]:
        with st.spinner("Generating report (this may take a few minutes)..."):
            generator = ReportGenerator(api_key=OPENAI_API_KEY, assistant_id=ASSISTANT_ID, vector_store_id=VECTOR_STORE_ID)
            company_name = os.path.splitext(st.session_state["filename"])[0]
            report_md = generator.generate_report(company_name)
            out_path = os.path.join(OUT_DIR, f"{company_name}-Full-Analysis.md")
            generator.write_report(out_path, report_md)
            st.session_state["initial_report_md"] = report_md
            st.session_state["messages"].append({"role": "assistant", "content": report_md})

    # Render chat history (report + Q&A) as chat messages
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"]) if msg["role"] == "assistant" else st.write(msg["content"])

    prompt = st.chat_input("Ask follow-up questions about the uploaded document")
    if prompt:
        # Echo user message
        st.session_state["messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        with st.spinner("Generating response..."):
            generator = ReportGenerator(api_key=OPENAI_API_KEY, assistant_id=ASSISTANT_ID, vector_store_id=VECTOR_STORE_ID)
            answer = generator.agent.ask(prompt)
        st.session_state["messages"].append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)
