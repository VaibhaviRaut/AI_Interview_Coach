import streamlit as st
from pydantic import ValidationError

from app.extract import extract_text
from app.schemas import CandidateInput

LABELS = {"resume": "Resume", "job_description": "Job description"}

st.title("AI Interview Coach")



def read_upload(label: str) -> str:
    file = st.file_uploader(label, type=["pdf", "docx"])
    if file is None:
        return ""
    try:
        text = extract_text(file.name, file.getvalue())
    except Exception:
        st.error("Could not read this file. Try another PDF or .docx.")
        return ""
    if not text.strip():
        st.warning("No text found. A scanned PDF won't work yet.")
    return text


def read_job_description() -> str:
    choice = st.radio("Job description", ["Paste text", "Upload file"], horizontal=True)
    if choice == "Paste text":
        return st.text_area("Paste the job description", height=250)
    return read_upload("Upload the job description")


def save_inputs(resume: str, job_description: str) -> None:
    try:
        data = CandidateInput(resume=resume, job_description=job_description)
    except ValidationError as error:
        st.session_state.pop("candidate", None)
        for issue in error.errors():
            st.error(f"{LABELS[issue['loc'][0]]}: {issue['msg']}")
    else:
        st.session_state["candidate"] = data
        st.success("Inputs saved. Ready for the next step.")


def main() -> None:
    st.title("AI Interview Coach")
    resume = read_upload("Upload your resume")
    job_description = read_job_description()
    if st.button("Continue"):
        save_inputs(resume, job_description)


if __name__ == "__main__":
    main()






# Verison 1 Code: 

# resume = read_upload("Upload your resume")

# jd_choice = st.radio("Job description", ["Paste text", "Upload file"], horizontal=True)
# if jd_choice == "Paste text":
#     job_description = st.text_area("Paste the job description", height=250)
# else:
#     job_description = read_upload("Upload the job description")

# if st.button("Continue"):
#     try:
#         data = CandidateInput(resume=resume, job_description=job_description)
#     except ValidationError as error:
#         st.session_state.pop("candidate", None)
#         for issue in error.errors():
#             st.error(f"{LABELS[issue['loc'][0]]}: {issue['msg']}")
#     else:
#         st.session_state["candidate"] = data
#         st.success("Inputs saved. Ready for the next step.")