"""Find playable lessons using YouTube search and a starter lesson library."""
import json
import re
from pathlib import Path

import requests
import streamlit as st

from ai_helpers import get_key

LIBRARY = json.loads(Path(__file__).with_name("video_library.json").read_text(encoding="utf-8-sig"))
STOP_WORDS = {"the", "and", "of", "in", "a", "an", "to", "class", "chapter"}


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP_WORDS


def library_matches(subject, topic):
    """Use curated lessons only when the requested topic matches a library topic."""
    normalized = " ".join(re.findall(r"[a-z0-9]+", topic.lower()))
    for group in LIBRARY:
        name = " ".join(re.findall(r"[a-z0-9]+", group["topic"].lower()))
        if group["subject"].lower() == subject.lower() and name in normalized:
            keywords = words(group["topic"])
            return [v for v in group["videos"] if keywords & words(v["title"])][:3]
    return []


def youtube_api_search(query):
    key = get_key("YOUTUBE_API_KEY")
    if not key:
        return []
    try:
        response = requests.get("https://www.googleapis.com/youtube/v3/search",
            params={"key": key, "part": "snippet", "type": "video", "safeSearch": "strict",
                    "videoEmbeddable": "true", "maxResults": 5, "q": query}, timeout=12)
        response.raise_for_status()
        return [{"id": item["id"]["videoId"], "title": item["snippet"]["title"],
                 "channel": item["snippet"]["channelTitle"]}
                for item in response.json().get("items", [])]
    except (requests.RequestException, KeyError, ValueError):
        return []


def public_search(query):
    """Search public YouTube metadata without downloading video files."""
    try:
        import yt_dlp
        options = {"quiet": True, "no_warnings": True, "extract_flat": True,
                   "skip_download": True, "socket_timeout": 10,
                   "retries": 0, "extractor_retries": 0}
        with yt_dlp.YoutubeDL(options) as downloader:
            result = downloader.extract_info("ytsearch5:" + query, download=False)
        return [{"id": item["id"], "title": item["title"],
                 "channel": item.get("channel") or item.get("uploader") or "YouTube lesson"}
                for item in (result or {}).get("entries", [])
                if item and re.fullmatch(r"[A-Za-z0-9_-]{11}", item.get("id", "")) and item.get("title")]
    except Exception:
        # Public search can be unavailable on some hosting networks.
        return []


@st.cache_data(ttl=3600, show_spinner=False, max_entries=200)
def find_videos(stream, subject, topic, style, confidence):
    query = f"Class 12 CBSE {subject} {topic} {style}"
    videos = youtube_api_search(query)
    if videos:
        return videos
    videos = library_matches(subject, topic)
    if videos:
        return videos
    return public_search(query)
