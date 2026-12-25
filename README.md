# 🌿 Sphura

A Streamlit learning and self-reflection website for Class 12 students.

## What is included

- **Study Assistant** — academic chat with subject, stream and answer format. Clear the chat at any time.
- **Video Finder** — search Science, Commerce and Humanities topics. Gemini can refine the search phrase, and YouTube supplies matching videos.
- **Personality Mirror** — 30 statements, five reflection dimensions, word selections, XP and badges. This is a reflection exercise, not a validated personality assessment.
- A green-and-white theme inspired by the original Sphura design.

## Project files

| File | Purpose |
| --- | --- |
| `app.py` | Main Streamlit pages and navigation |
| `ai_helpers.py` | Gemini and YouTube connections |
| `mirror.py` | Reflection form and report |
| `mirror_data.json` | Original questions, word banks and reflection descriptions |
| `.streamlit/config.toml` | Website colours |
| `requirements.txt` | Python packages |

## Run on your computer

Install Python 3.11 or newer. Open a terminal in this folder and run

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Streamlit opens the website in your browser.

## Add API keys

Create `.streamlit/secrets.toml` using `.streamlit/secrets.example.toml` as a guide.

    GEMINI_API_KEY = "your Gemini key"
    YOUTUBE_API_KEY = "your YouTube Data API v3 key"
    GEMINI_MODEL = "gemini-2.5-flash"

You can also set these as environment variables. Enable YouTube Data API v3 for the Google Cloud project used by your YouTube key. Check API availability, quotas and potential charges with your provider.

Without Gemini, the study assistant explains that a key is needed. Without YouTube access, the video finder still offers a matching search link. Student questions are sent to Gemini when submitted. Video topics may be sent to Gemini and YouTube. Tell students about these services and follow your school's privacy rules.

## Publish with GitHub and Streamlit Community Cloud

1. Create a GitHub repository and upload the **contents** of this folder. Include the `.streamlit` folder and `.gitignore`.
2. Open Streamlit Community Cloud and choose **Create app**.
3. Select your repository and branch. Set the entry point to `app.py`.
4. In the app's advanced settings, add the API keys in **Secrets** using the TOML example above.
5. Deploy. Test the assistant, video finder and mirror from the sidebar.

Do not upload `secrets.toml` or API keys to GitHub. The example file contains empty values. This project is separate from the existing Render site and must be deployed to become publicly available.

## References and testing

The interface and feature flow draw on the supplied Sphura code and project documentation, the existing Personality Mirror, and the public [Sphura repository](https://github.com/samriddhimitkari7-stack/Sphura). The Python implementation uses Streamlit and does not require the original Node or Flask server.

Run the included checks after installing dependencies

    python -m unittest discover -s tests

Then test a topic from each stream, an assistant answer format, and the mirror report in the browser. API calls require working keys and available quota. Video results are selected by YouTube relevance and should be checked for syllabus fit.
