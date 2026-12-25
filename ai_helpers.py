"""Small helpers for Gemini and YouTube. API keys stay on the server."""
import os
import requests
import streamlit as st

STREAMS = ["Science", "Commerce", "Humanities", "Other / Multiple"]
FORMATS = ["CBSE board-pattern answer", "Step-by-step solution", "Concept explanation",
           "Quick solution", "Short notes", "Practice questions", "Revision summary"]
SUBJECTS = {
    "Science": ["Physics", "Chemistry", "Mathematics", "Biology", "Computer Science", "English"],
    "Commerce": ["Accountancy", "Business Studies", "Economics", "Mathematics", "English"],
    "Humanities": ["History", "Political Science", "Geography", "Psychology", "Sociology", "English"],
    "Other / Multiple": ["Other"]
}


def get_key(name):
    """Read a key from Streamlit secrets or the environment."""
    value = os.getenv(name)
    if value:
        return value
    try:
        return st.secrets.get(name, "")
    except FileNotFoundError:
        return ""


def ask_gemini(prompt, history=None):
    key = get_key("GEMINI_API_KEY")
    if not key:
        raise ValueError("Add GEMINI_API_KEY to your app secrets to enable AI answers.")
    model = get_key("GEMINI_MODEL") or "gemini-2.5-flash"
    contents = []
    for message in (history or [])[-8:]:
        role = "model" if message["role"] == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": message["content"]}]})
    contents.append({"role": "user", "parts": [{"text": prompt}]})
    payload = {
        "systemInstruction": {"parts": [{"text":
            "You are Sphura's academic tutor for school students. Help with school subjects, "
            "exam preparation and study skills. Politely redirect unrelated questions. "
            "Explain clearly, mention uncertainty, and encourage independent learning. "
            "For numerical problems show the formula, substitution, calculation and units. "
            "Use LaTeX for equations. Never invent citations or claim to predict exam questions."
        }]},
        "contents": contents,
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 2048}
    }
    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            headers={"x-goog-api-key": key}, json=payload, timeout=45)
        response.raise_for_status()
        parts = response.json()["candidates"][0]["content"]["parts"]
        answer = "\n".join(p["text"] for p in parts if "text" in p and not p.get("thought"))
        if not answer:
            raise ValueError("Empty response")
        return answer
    except (requests.RequestException, KeyError, IndexError, ValueError):
        raise RuntimeError("The AI service could not respond. Check the app configuration or try again later.")


def find_videos(stream, topic, style):
    """Return YouTube results and a search link, even if the API is unavailable."""
    from urllib.parse import urlencode
    query = f"Class 12 CBSE {stream} {topic} {style}"
    if get_key("GEMINI_API_KEY"):
        try:
            refined = ask_gemini(
                f"Create one concise YouTube search phrase for this lesson. "
                f"Class 12 CBSE, {stream}, topic: {topic}, preference: {style}. "
                "Return only the search phrase."
            )
            query = " ".join(refined.split())[:250] or query
        except (ValueError, RuntimeError):
            pass
    link = "https://www.youtube.com/results?" + urlencode({"search_query": query})
    key = get_key("YOUTUBE_API_KEY")
    if not key:
        return [], link
    try:
        response = requests.get("https://www.googleapis.com/youtube/v3/search",
            params={"key": key, "part": "snippet", "type": "video", "safeSearch": "strict",
                    "maxResults": 5, "q": query, "relevanceLanguage": "en"},
            timeout=15)
        response.raise_for_status()
        videos = [{"id": item["id"]["videoId"], "title": item["snippet"]["title"],
                   "channel": item["snippet"]["channelTitle"]}
                  for item in response.json().get("items", [])]
        return videos, link
    except (requests.RequestException, KeyError, ValueError):
        return [], link
