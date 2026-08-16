"""
The Review Desk — AI Resume Analyzer
A Streamlit app that grades a resume using the Google Gemini API (free tier).

Setup:
    pip install streamlit google-generativeai python-docx PyPDF2 python-dotenv

Run:
    Put GEMINI_API_KEY=your-key-here in a .env file next to this script
    streamlit run app.py
"""

import json
import os

import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
import docx
import PyPDF2

load_dotenv()  # reads GEMINI_API_KEY from a .env file in this folder, if present

# ---------- Page setup ----------

st.set_page_config(page_title="The Review Desk — Resume Analyzer", page_icon="🖋️", layout="wide")

st.markdown(
    """
    <style>
    .main { background-color: #EDEEE4; }
    .stamp-box {
        border: 3px double #AA3A2C;
        border-radius: 50%;
        width: 130px; height: 130px;
        display: flex; flex-direction: column;
        align-items: center; justify-content: center;
        transform: rotate(-6deg);
        color: #AA3A2C;
        margin: auto;
        font-family: monospace;
    }
    .stamp-box .score { font-size: 2rem; font-weight: 700; }
    .stamp-box .label { font-size: 0.6rem; text-transform: uppercase; text-align: center; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🖋️ The Review Desk")
st.caption("Paste your resume or upload it. The reviewer grades it like a manuscript — score, rubric, and margin notes.")


# ---------- Helpers ----------

def extract_text_from_file(uploaded_file) -> str:
    """Extract plain text from an uploaded .docx, .pdf, or .txt file."""
    name = uploaded_file.name.lower()

    if name.endswith(".docx"):
        document = docx.Document(uploaded_file)
        return "\n".join(p.text for p in document.paragraphs)

    if name.endswith(".pdf"):
        reader = PyPDF2.PdfReader(uploaded_file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    if name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")

    raise ValueError("Unsupported file type. Use .docx, .pdf, or .txt.")


def build_schema(has_job_desc: bool) -> str:
    role_match_name = "Role Match" if has_job_desc else "Skills Presentation"
    return f"""{{
  "overall_score": <integer 0-100>,
  "grade_label": "<short 2-4 word grade phrase>",
  "summary": "<max 2 sentences, plain and direct>",
  "categories": [
    {{"name": "ATS Compatibility", "score": <0-100>, "note": "<max 12 words>"}},
    {{"name": "Impact & Metrics", "score": <0-100>, "note": "<max 12 words>"}},
    {{"name": "Clarity & Concision", "score": <0-100>, "note": "<max 12 words>"}},
    {{"name": "Structure & Formatting", "score": <0-100>, "note": "<max 12 words>"}},
    {{"name": "{role_match_name}", "score": <0-100>, "note": "<max 12 words>"}}
  ],
  "strengths": ["<short concrete strength 1>", "<short concrete strength 2>", "<short concrete strength 3>"],
  "improvements": [
    {{"issue": "<what is wrong, short>", "suggestion": "<concrete fix, short>", "severity": "high"}},
    {{"issue": "<what is wrong, short>", "suggestion": "<concrete fix, short>", "severity": "medium"}},
    {{"issue": "<what is wrong, short>", "suggestion": "<concrete fix, short>", "severity": "low"}}
  ],
  "missing_keywords": ["<term1>", "<term2>"]
}}"""


def review_resume(api_key: str, resume_text: str, job_desc: str) -> dict:
    """Call Gemini, ask for strict JSON, parse and return it."""
    has_job = bool(job_desc.strip())
    schema = build_schema(has_job)

    system_prompt = f"""You are a meticulous, direct, encouraging resume editor.
{"A target job description is provided — factor in keyword and requirement match." if has_job else "No job description was provided — judge general strength and skills presentation."}
Respond with ONLY a single valid JSON object matching this exact schema — no markdown fences, no preamble, no text before or after the JSON:
{schema}
Keep every field concise. Be specific and concrete, never generic filler."""

    user_content = f"RESUME:\n{resume_text}"
    if has_job:
        user_content += f"\n\nTARGET JOB DESCRIPTION:\n{job_desc}"

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        "gemini-3.5-flash",
        system_instruction=system_prompt,
        generation_config={
            "response_mime_type": "application/json",
            "temperature": 0.4,
            "max_output_tokens": 2048,
        },
    )
    response = model.generate_content(user_content)

    raw = response.text.strip()
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: pull out the outermost { ... } block in case there's stray text around it
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(raw[start:end + 1])
            except json.JSONDecodeError:
                pass
        # Still failed — surface the raw text so we can see what actually came back
        raise ValueError(f"RAW_RESPONSE::{raw}")


def score_color(score: int) -> str:
    if score >= 80:
        return "#3C6B4C"
    if score >= 50:
        return "#A8791F"
    return "#AA3A2C"


# ---------- Sidebar: API key ----------

with st.sidebar:
    st.subheader("Setup")

    # Look for a server-side key (local .env or Streamlit Cloud Secrets) but
    # never put it in the visible input — the box's reveal icon would expose it.
    server_key = os.environ.get("GEMINI_API_KEY", "")
    if not server_key:
        try:
            server_key = st.secrets.get("GEMINI_API_KEY", "")
        except Exception:
            server_key = ""

    if server_key:
        st.success("Using the built-in API key for this app.")
        user_key_input = st.text_input(
            "Or use your own Gemini API key instead (optional)",
            value="",
            type="password",
            help="Leave blank to use the app's built-in key.",
        )
        api_key_input = user_key_input.strip() or server_key
    else:
        api_key_input = st.text_input(
            "Gemini API key",
            value="",
            type="password",
            help="Get a free one at aistudio.google.com/api-keys.",
        )

    st.caption("Your key stays local to this session — it isn't stored anywhere.")


# ---------- Input area ----------

col1, col2 = st.columns(2)

with col1:
    st.subheader("Submit your draft")
    input_mode = st.radio("How will you provide the resume?", ["Paste text", "Upload file"], horizontal=True)

    resume_text = ""
    if input_mode == "Paste text":
        resume_text = st.text_area("Resume text", height=280, placeholder="Paste your resume here...")
    else:
        uploaded = st.file_uploader("Upload resume", type=["docx", "pdf", "txt"])
        if uploaded is not None:
            try:
                resume_text = extract_text_from_file(uploaded)
                st.success(f"Loaded {uploaded.name} ({len(resume_text.split())} words)")
            except Exception as e:
                st.error(f"Couldn't read that file: {e}")

    job_desc = st.text_area(
        "Target job description (optional)",
        height=140,
        placeholder="Paste the job posting for a tailored keyword/requirement match...",
    )

    submit = st.button("Send for review", type="primary", use_container_width=True)

with col2:
    st.subheader("Review report")
    result_placeholder = st.container()

    if submit:
        if not api_key_input.strip():
            st.error("Add your Gemini API key in the sidebar first.")
        elif not resume_text.strip():
            st.error("Add a resume first — paste it or upload a file.")
        else:
            with st.spinner("Reading the manuscript..."):
                try:
                    data = review_resume(api_key_input, resume_text, job_desc)
                    st.session_state["result"] = data
                except ValueError as e:
                    msg = str(e)
                    if msg.startswith("RAW_RESPONSE::"):
                        st.error("The reviewer's response couldn't be parsed. Here's what came back — try again:")
                        with st.expander("Show raw response (for debugging)"):
                            st.code(msg.replace("RAW_RESPONSE::", "", 1))
                    else:
                        st.error(f"Something went wrong: {e}")
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

    data = st.session_state.get("result")
    if data:
        with result_placeholder:
            c1, c2 = st.columns([1, 2])
            with c1:
                color = score_color(data["overall_score"])
                st.markdown(
                    f"""
                    <div class="stamp-box" style="border-color:{color}; color:{color};">
                        <div class="score">{data['overall_score']}</div>
                        <div style="font-size:0.6rem;">/ 100</div>
                        <div class="label">{data.get('grade_label','')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c2:
                st.write(data.get("summary", ""))

            st.markdown("---")
            st.markdown("**Rubric**")
            for cat in data.get("categories", []):
                st.write(f"**{cat['name']}** — {cat['score']}/100")
                st.progress(cat["score"] / 100)
                st.caption(cat.get("note", ""))

            st.markdown("---")
            st.markdown("**What's working**")
            for s in data.get("strengths", []):
                st.write(f"✅ {s}")

            st.markdown("---")
            st.markdown("**Margin notes**")
            severity_icon = {"high": "🔴", "medium": "🟡", "low": "⚪"}
            for i, imp in enumerate(data.get("improvements", []), start=1):
                icon = severity_icon.get(imp.get("severity", "low"), "⚪")
                st.markdown(f"{icon} **{imp.get('issue','')}**")
                st.caption(imp.get("suggestion", ""))

            if data.get("missing_keywords"):
                st.markdown("---")
                st.markdown("**Missing from the match**")
                st.write(" ".join(f"`{k}`" for k in data["missing_keywords"]))

            st.markdown("---")
            st.caption("Read this as a second opinion, not gospel — a person who knows the role will still catch things a model won't.")
    else:
        with result_placeholder:
            st.info("Your grade will appear here once you send a resume for review.")
