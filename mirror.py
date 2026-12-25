"""Personality Mirror based on the original 30-question reflection tool."""
import json
from pathlib import Path
import streamlit as st

DATA = json.loads(Path(__file__).with_name("mirror_data.json").read_text(encoding="utf-8"))
DIMENSIONS = ["Extraversion", "Agreeableness", "Conscientiousness",
              "Emotional stability", "Openness"]


def show_mirror():
    st.title("🪞 Personality Mirror")
    st.write("Reflect on your habits, strengths and areas for growth.")
    st.caption("This is a self-reflection exercise, not a psychological assessment or diagnosis.")
    st.info("Rate each statement from 1 (strongly disagree) to 5 (strongly agree).")
    with st.form("mirror_questions"):
        ratings = []
        for i, question in enumerate(DATA["questions"]):
            ratings.append(st.radio(f"{i + 1}. {question}", [1, 2, 3, 4, 5],
                                    index=None, horizontal=True, key=f"rating_{i}"))
        submitted = st.form_submit_button("Continue to reflection")
    if submitted:
        if any(value is None for value in ratings):
            st.warning("Please answer all 30 statements.")
        else:
            st.session_state.mirror_ratings = ratings
            st.session_state.pop("mirror_report", None)
    if "mirror_ratings" not in st.session_state:
        return
    st.subheader("Your reflection")
    with st.form("mirror_reflection"):
        choices = {}
        for key, category in DATA["categories"].items():
            choices[key] = st.multiselect(category["title"], category["words"],
                                          help=category["description"])
        thoughts = st.text_area("Additional thoughts (optional)")
        report = st.form_submit_button("Generate report")
    if report:
        if not any(choices.values()):
            st.warning("Choose at least one word to generate your report.")
        else:
            st.session_state.mirror_report = (choices, thoughts)
    if "mirror_report" in st.session_state:
        choices, thoughts = st.session_state.mirror_report
        ratings = st.session_state.mirror_ratings
        xp = sum(ratings) * 10
        level = next(name for threshold, name in [(1000, "Mastermind"), (750, "Visionary"),
                     (500, "Leader"), (250, "Strategist"), (100, "Thinker"), (0, "Explorer")]
                     if xp >= threshold)
        st.subheader("Your reflection report")
        st.write(f"**XP:** {xp} · **Level:** {level}")
        st.caption("XP and badges reward participation. They do not measure personality quality.")
        badges = [label for threshold, label in [(100, "Self-Aware"), (250, "Strategist"),
                  (500, "Leader"), (750, "Visionary"), (1000, "Mastermind")] if xp >= threshold]
        st.write("🏅 " + " · ".join(badges))
        for i, dimension in enumerate(DIMENSIONS):
            score = sum(ratings[i * 6:(i + 1) * 6])
            st.write(f"{dimension} · {score}/30")
            st.progress(score / 30)
        for key, words in choices.items():
            if words:
                st.write(f"**{DATA['categories'][key]['title']}**")
                for word in words:
                    st.write("- " + DATA["analysis"][key].get(word, word))
        if thoughts:
            st.write("**Your notes**")
            st.write(thoughts)
    if st.button("Reset reflection"):
        st.session_state.pop("mirror_ratings", None)
        st.session_state.pop("mirror_report", None)
        st.rerun()
