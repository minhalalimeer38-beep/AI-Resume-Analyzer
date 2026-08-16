# 🖋️ The Review Desk — AI Resume Analyzer

An AI-powered resume reviewer that grades a resume like an editor marking up a manuscript — an overall score, a category-by-category rubric, and specific, actionable margin notes. Optionally paste a target job description for a tailored keyword/role match.

Built with **Python**, **Streamlit**, and the **Google Gemini API**.

## Features

- 📄 Paste resume text or upload a **.docx**, **.pdf**, or **.txt** file
- 🎯 Optional job description input for a tailored role-match score and missing-keyword list
- 📊 Five-category rubric: ATS Compatibility, Impact & Metrics, Clarity & Concision, Structure & Formatting, and Role Match / Skills Presentation
- ✅ Concrete strengths and prioritized, actionable improvement notes (not generic filler)
- 🔒 API key never leaves your session — nothing is stored server-side

## Tech stack

| Layer | Tool |
|---|---|
| UI | [Streamlit](https://streamlit.io) |
| AI model | Google Gemini (`gemini-3.5-flash`) via [google-generativeai](https://pypi.org/project/google-generativeai/) |
| File parsing | `python-docx`, `PyPDF2` |
| Config | `python-dotenv` |

## Screenshot

*(Add a screenshot of the app here — drag an image into this README on GitHub, or reference `screenshot.png` in this repo.)*

## Getting started

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/review-desk.git
cd review-desk
pip install -r requirements.txt
```

### 2. Add your API key

Get a free Gemini API key at [aistudio.google.com/api-keys](https://aistudio.google.com/api-keys).

Copy the example env file and add your key:

```bash
cp .env.example .env
```

Edit `.env`:

```
GEMINI_API_KEY=your-key-here
```

### 3. Run

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Deploying

This app is ready for [Streamlit Community Cloud](https://streamlit.io/cloud):

1. Push this repo to GitHub (your `.env` is already git-ignored, so your key won't leak)
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect the repo
3. In the app's **Settings → Secrets**, add:
   ```
   GEMINI_API_KEY = "your-key-here"
   ```
4. Deploy — the app reads secrets automatically, no code changes needed

## Project structure

```
review-desk/
├── app.py                        # Main Streamlit app
├── requirements.txt              # Python dependencies
├── .env.example                  # Template for local env vars
├── .streamlit/secrets.toml.example  # Template for cloud secrets
└── .gitignore
```

## Notes

- This tool gives AI-generated suggestions, not a guarantee of interview success — it's meant as a second opinion, not a replacement for human review.
- Built as a learning project to practice Streamlit, API integration, and structured LLM outputs (JSON mode).

## License

MIT — free to use, modify, and learn from.
