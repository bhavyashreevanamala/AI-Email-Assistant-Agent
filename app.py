"""Streamlit interface for the AI Email Assistant Agent."""

import streamlit as st

from agent import process_request
from database import list_drafts, save_draft
from email_tools import InvalidModelResponse


st.set_page_config(page_title="AI Email Assistant", page_icon="✉️", layout="centered")
st.title("AI Email Assistant Agent")
st.write(
    "Create a professional email draft, suggest a reply, or classify a pasted message. "
    "Everything stays a draft: this app never sends email."
)

with st.sidebar:
    st.header("Local model")
    model_name = st.text_input("Ollama model name", value="llama3.2:3b")
    st.caption("Ollama must be running, and this model must already be downloaded.")

st.subheader("1. Tell the assistant what you need")
with st.form("request_form"):
    action_labels = {
        "Auto-detect": "auto",
        "Write a new email": "new_email",
        "Suggest a reply": "reply",
        "Categorize a message": "categorize",
    }
    selected_label = st.selectbox("Action", list(action_labels))
    instruction = st.text_area(
        "Instruction or pasted email",
        height=180,
        placeholder=(
            "Example: I am sick and need leave tomorrow. Write a polite email to my trainer."
        ),
    )
    generate_clicked = st.form_submit_button("Generate result", type="primary")

if generate_clicked:
    st.session_state.pop("assistant_result", None)
    st.session_state.pop("saved_message", None)
    try:
        result = process_request(
            instruction=instruction,
            requested_action=action_labels[selected_label],
            model_name=model_name.strip(),
        )
        st.session_state["assistant_result"] = {
            "action": result.action,
            "subject": result.subject,
            "body": result.body,
            "category": result.category,
            "reason": result.reason,
            "clarifying_question": result.clarifying_question,
            "request_text": instruction.strip(),
        }
        # Set widget values before Streamlit creates the edit controls below.
        st.session_state["edited_subject"] = result.subject
        st.session_state["edited_body"] = result.body
    except InvalidModelResponse as exc:
        st.error(f"The model returned a result that needs another try: {exc}")
    except ValueError as exc:
        st.warning(str(exc))
    except Exception as exc:
        st.error(
            "I could not get a usable response from Ollama. Check that Ollama is open, "
            "the model is downloaded, and the model name in the sidebar is correct."
        )
        with st.expander("Technical details"):
            st.code(str(exc))

result = st.session_state.get("assistant_result")
if result:
    st.subheader("2. Review the result")
    if result["clarifying_question"]:
        st.info(f"I need one more detail: {result['clarifying_question']}")
    elif result["action"] == "categorize":
        st.metric("Category", result["category"])
        st.write(result["reason"])
    else:
        with st.form("edit_draft_form"):
            st.text_input("Subject", key="edited_subject")
            st.text_area("Email body", height=220, key="edited_body")
            save_clicked = st.form_submit_button("Save edited draft")

        if save_clicked:
            try:
                draft_id = save_draft(
                    request_text=result["request_text"],
                    action=result["action"],
                    subject=st.session_state["edited_subject"],
                    body=st.session_state["edited_body"],
                )
                st.session_state["saved_message"] = f"Draft saved to history (#{draft_id})."
            except ValueError as exc:
                st.warning(str(exc))

    if st.session_state.get("saved_message"):
        st.success(st.session_state["saved_message"])

st.divider()
st.subheader("Saved drafts")
try:
    drafts = list_drafts()
    if not drafts:
        st.caption("Saved drafts will appear here. They are stored in a local SQLite file.")
    for draft in drafts:
        label = draft.subject or f"{draft.action.replace('_', ' ').title()} draft"
        with st.expander(f"{label} · {draft.created_at}"):
            st.caption(f"Saved draft #{draft.id} · {draft.action.replace('_', ' ').title()}")
            st.text_input("Subject", value=draft.subject, key=f"history_subject_{draft.id}")
            st.text_area("Email body", value=draft.body, height=140, key=f"history_body_{draft.id}")
            st.caption(f"Original request: {draft.request_text}")
except Exception as exc:
    st.error("Draft history could not be loaded. Check that this folder is writable.")
    with st.expander("Technical details"):
        st.code(str(exc))

st.caption("Review every draft before using it. Model responses may be inaccurate.")
