
import streamlit as st
import os
from groq import Groq
from pypdf import PdfReader
from docx import Document

# Page Configuration
st.set_page_config(
    page_title="HU KHAN - AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# Custom Styling
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.title {
    text-align: center;
    color: #2563eb;
    font-size: 42px;
    font-weight: bold;
}
.subtitle {
    text-align: center;
    color: #64748b;
    font-size: 18px;
}
.stButton>button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    width: 100%;
    height: 48px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# Application Header
st.markdown(
    '<div class="title">HU KHAN</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI Powered Resume Analyzer</div>',
    unsafe_allow_html=True
)

st.write("")
st.info(
    "Upload your resume and let AI analyze your "
    "skills, experience, ATS score and improvements."
)


# Groq API Configuration
def get_groq_client():
    api_key = st.secrets.get(
        "GROQ_API_KEY",
        os.getenv("GROQ_API_KEY")
    )

    if not api_key:
        raise ValueError(
            "Groq API key not found. "
            "Please configure GROQ_API_KEY."
        )

    return Groq(api_key=api_key)


# Extract text from PDF
def extract_pdf(file):
    reader = PdfReader(file)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# Extract text from DOCX
def extract_docx(file):
    document = Document(file)
    text = ""

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            text += " | ".join(
                cell.text for cell in row.cells
            ) + "\n"

    return text


# Extract text from TXT
def extract_txt(file):
    return file.getvalue().decode(
        "utf-8",
        errors="replace"
    )


# Resume Analyzer Function
def analyze_resume(resume_text, job_role):

    client = get_groq_client()

    prompt = f"""
You are a professional HR expert,
career consultant and ATS resume specialist.

Analyze the following resume carefully.

Target Job Role: {job_role}

RESUME:
{resume_text}

Provide a detailed analysis using these sections:

1. RESUME SCORE:
Give an estimated score out of 100.
Explain the score.

2. RESUME SUMMARY:
Give a short overview of the candidate.

3. STRENGTHS:
Identify the strongest points.

4. WEAKNESSES:
Identify mistakes and missing information.

5. ATS ANALYSIS:
Evaluate ATS readability, keywords and structure.

6. SKILLS ANALYSIS:
Identify technical and soft skills.

7. EXPERIENCE ANALYSIS:
Evaluate professional experience and achievements.

8. IMPROVEMENT SUGGESTIONS:
Give practical suggestions to improve the resume.

9. MISSING KEYWORDS:
Suggest relevant keywords for the target job role.
Do not claim the candidate has skills not shown
in the resume.

10. PROFESSIONAL SUMMARY:
Write an improved professional summary based
only on the candidate's actual experience.

11. FINAL RECOMMENDATION:
Explain how the candidate can improve their
chances of getting shortlisted.

Be professional, honest, detailed and helpful.
Do not invent candidate qualifications or experience.
Mention that the ATS score is an estimate, not a guarantee.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert AI Resume Analyzer."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.4,
        max_completion_tokens=3000
    )

    return response.choices[0].message.content


# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")

    st.write("**Application:** HU KHAN")
    st.write("**AI Provider:** Groq API")
    st.write("**Model:** openai/gpt-oss-20b")

    st.divider()

    st.write("Supported Formats:")
    st.write("- PDF")
    st.write("- DOCX")
    st.write("- TXT")

    st.divider()

    st.caption("Developed with Streamlit and Groq AI")


# Main Application
st.subheader("📄 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Choose your Resume",
    type=["pdf", "docx", "txt"]
)

job_role = st.text_input(
    "Target Job Role",
    placeholder="Example: Python Developer, Data Analyst..."
)

if uploaded_file:

    st.success(
        f"Uploaded Successfully: {uploaded_file.name}"
    )

    if st.button("🔍 Analyze My Resume"):

        if not job_role.strip():
            st.warning(
                "Please enter your target job role."
            )

        else:
            try:
                with st.spinner(
                    "AI is analyzing your resume..."
                ):

                    # Extract Resume Text
                    extension = uploaded_file.name.lower()

                    if extension.endswith(".pdf"):
                        resume_text = extract_pdf(uploaded_file)

                    elif extension.endswith(".docx"):
                        resume_text = extract_docx(uploaded_file)

                    else:
                        resume_text = extract_txt(uploaded_file)

                    if not resume_text.strip():
                        st.error(
                            "No readable text found. "
                            "Your PDF may be scanned. "
                            "Please upload a text-based PDF."
                        )

                    elif len(resume_text) > 40000:
                        st.error(
                            "Resume is too long. "
                            "Please upload a shorter resume."
                        )

                    else:
                        result = analyze_resume(
                            resume_text,
                            job_role
                        )

                        st.session_state["analysis"] = result

                if st.session_state.get("analysis"):
                    st.success(
                        "Resume Analysis Completed!"
                    )

            except Exception as e:
                st.error(f"Error: {str(e)}")


# Display Analysis
if st.session_state.get("analysis"):

    st.divider()

    st.subheader("📊 Your Resume Analysis")

    st.markdown(
        st.session_state["analysis"]
    )

    st.download_button(
        label="⬇️ Download Analysis",
        data=st.session_state["analysis"],
        file_name="HU_KHAN_Resume_Analysis.txt",
        mime="text/plain"
    )

    if st.button("🔄 Clear Analysis"):
        del st.session_state["analysis"]
        st.rerun()


# Footer
st.divider()

st.markdown(
    "<center>Made with ❤️ by HU KHAN | AI Resume Analyzer</center>",
    unsafe_allow_html=True
)
