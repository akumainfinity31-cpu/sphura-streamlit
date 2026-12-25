"""Sphura home, academic tutor and video finder."""
import html
import streamlit as st
from ai_helpers import STREAMS, SUBJECTS, FORMATS
from local_tutor import ask_study
from video_finder import find_videos
from mirror import show_mirror

st.set_page_config(page_title="Sphura", page_icon="🌿", layout="wide")
def go_to(page_name):
    st.session_state.page = page_name

st.sidebar.title("🌿 Sphura")
page = st.sidebar.radio("Explore", ["Home", "Study Assistant", "Video Finder", "Personality Mirror"], key="page")
st.sidebar.caption("Learning and self-reflection for students")

if page == "Home":
    st.title("🌿 Welcome to Sphura")
    st.write("A calm space for Class 12 learning and self-discovery.")
    a, b, c = st.columns(3)
    with a:
        st.subheader("📚 Study Assistant")
        st.write("Ask academic questions and choose your answer format.")
        st.button("Start studying", on_click=go_to, args=("Study Assistant",), use_container_width=True)
    with b:
        st.subheader("▶️ Video Finder")
        st.write("Find lessons for Science, Commerce and Humanities.")
        st.button("Find videos", on_click=go_to, args=("Video Finder",), use_container_width=True)
    with c:
        st.subheader("🪞 Personality Mirror")
        st.write("Reflect on your strengths and growth areas.")
        st.button("Open the mirror", on_click=go_to, args=("Personality Mirror",), use_container_width=True)
    st.caption("Choose a tool above to begin.")

elif page == "Study Assistant":
    st.title("📚 Study Assistant")
    st.caption("Free local AI · No API key needed. Small-model answers may contain mistakes. Check important answers with your textbook.")
    stream = st.selectbox("Stream", STREAMS)
    subject = st.selectbox("Subject", SUBJECTS[stream] + ["Other subject"])
    if subject == "Other subject":
        subject = st.text_input("Enter subject name", max_chars=80) or "General"
    topic = st.text_input("Topic or chapter", placeholder="e.g. National income", max_chars=160)
    answer_type = st.selectbox("Answer format", FORMATS)
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    question = st.chat_input("Write your academic question", max_chars=2000)
    if question:
        prompt = f"Class 12 CBSE | {stream} | {subject} | {topic or 'General'} | {answer_type}\nQuestion: {question}"
        try:
            with st.spinner("Preparing your study response..."):
                answer = ask_study(prompt, st.session_state.messages)
            st.session_state.messages.extend([
                {"role": "user", "content": f"{question}\n\n{stream} · {answer_type}"},
                {"role": "assistant", "content": answer}
            ])
            st.rerun()
        except (ValueError, RuntimeError) as error:
            st.warning(str(error))

elif page == "Video Finder":
    st.title("▶️ Video Finder")
    st.write("Search for Class 12 lessons by stream, subject and topic.")
    stream = st.selectbox("Stream", STREAMS)
    subject = st.selectbox("Subject", SUBJECTS[stream] + ["Other subject"])
    if subject == "Other subject":
        subject = st.text_input("Enter subject name", max_chars=80) or "General"
    with st.form("video_search"):
        topic = st.text_input("Topic or chapter", placeholder="e.g. Electromagnetic induction", max_chars=160)
        style = st.selectbox("Learning preference", ["Concept explanation", "One shot revision", "Numericals", "Practice questions"])
        confidence = st.selectbox("How familiar is this topic?", ["New to me", "Need some help", "Ready for revision"])
        search = st.form_submit_button("Find videos")
    if search:
        if not topic.strip():
            st.warning("Enter a subject and topic first.")
        else:
            with st.spinner("Finding lessons..."):
                videos = find_videos(stream, subject, topic.strip(), style, confidence)
            st.session_state.video_results = (videos, f"{subject} · {topic.strip()}")
    if "video_results" in st.session_state:
        videos, searched_topic = st.session_state.video_results
        st.subheader(f"Recommended lessons · {searched_topic}")
        if not videos:
            st.info("No matching videos could be loaded right now. Try a more specific topic or try again later.")
        for video in videos:
            url = f"https://www.youtube.com/watch?v={video['id']}"
            with st.container(border=True):
                st.markdown(f"**{html.unescape(video['title'])}**")
                st.caption(html.unescape(video.get("channel", "YouTube lesson")))
                st.video(url)
                st.link_button("Watch on YouTube ↗", url)

else:
    show_mirror()
