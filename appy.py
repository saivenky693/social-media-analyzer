import streamlit as st
import pandas as pd
import json
import os
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Social Media Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Social Media Post Performance Analyzer")
st.write("Analyze your social media posts and generate new AI ideas!")

# Upload CSV
uploaded_file = st.file_uploader(
    "Upload your social_posts.csv file",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)

        required = [
            "post_id", "platform", "post_type",
            "posted_at", "caption", "likes",
            "comments", "shares"
        ]

        if df.empty:
            st.error("CSV file is empty.")
            st.stop()

        missing = [col for col in required if col not in df.columns]

        if missing:
            st.error(f"Missing columns: {missing}")
            st.stop()

        df["posted_at"] = pd.to_datetime(
            df["posted_at"], errors="coerce"
        )

        for col in ["likes", "comments", "shares"]:
            df[col] = pd.to_numeric(
                df[col], errors="coerce"
            ).fillna(0)

        df = df.dropna(subset=["posted_at"])

        if df.empty:
            st.error("No valid posting dates found.")
            st.stop()

        # Calculate engagement
        df["engagement"] = (
            df["likes"] + df["comments"] + df["shares"]
        )

        df["day"] = df["posted_at"].dt.day_name()
        df["hour"] = df["posted_at"].dt.hour

        st.success("CSV uploaded successfully!")

        st.subheader("📋 Dataset Preview")
        st.dataframe(df.head(10), use_container_width=True)

        # Summary
        st.subheader("📈 Performance Summary")

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Posts", len(df))
        c2.metric("Total Likes", int(df["likes"].sum()))
        c3.metric(
            "Average Engagement",
            round(df["engagement"].mean(), 2)
        )

        # Best post type
        st.subheader("🏆 Engagement by Post Type")

        type_data = df.groupby(
            "post_type"
        )["engagement"].mean()

        st.bar_chart(type_data)

        # Best day
        st.subheader("📅 Engagement by Day")

        day_data = df.groupby(
            "day"
        )["engagement"].mean()

        st.bar_chart(day_data)

        # Best hour
        st.subheader("⏰ Engagement by Hour")

        hour_data = df.groupby(
            "hour"
        )["engagement"].mean().sort_index()

        st.bar_chart(hour_data)

        best_day = day_data.idxmax()
        best_hour = int(hour_data.idxmax())

        best_time = f"{best_day}, {best_hour:02d}:00"

        st.success(f"Best posting time: {best_time}")

        # Top 10 posts
        st.subheader("🔥 Top 10 Posts")

        top_posts = df.nlargest(10, "engagement")

        st.dataframe(
            top_posts[
                ["platform", "post_type", "caption", "engagement"]
            ],
            use_container_width=True
        )

        # Caption patterns
        captions = top_posts["caption"].fillna("").astype(str)

        avg_length = captions.str.len().mean()
        hashtag_count = captions.str.count("#").mean()
        question_count = captions.str.contains(
            r"\?", regex=True
        ).sum()

        st.subheader("✍️ Caption Patterns")

        st.write("Average caption length:", round(avg_length, 2))
        st.write("Average hashtags:", round(hashtag_count, 2))
        st.write("Captions with questions:", int(question_count))

        # Groq AI
        st.subheader("🤖 AI Post Ideas")

        if st.button("Generate 5 Post Ideas"):

            api_key = os.getenv("GROQ_API_KEY")

            try:
                if not api_key:
                    api_key = st.secrets["GROQ_API_KEY"]
            except Exception:
                pass

            if not api_key:
                st.error(
                    "Groq API key not found. Add it to your .env file."
                )
                st.stop()

            client = Groq(api_key=api_key)

            sample = top_posts[
                ["platform", "post_type", "caption"]
            ].to_dict(orient="records")

            prompt = f"""
You are a social media content expert.

Analyze these top 10 posts:
{json.dumps(sample)}

Average caption length: {avg_length:.0f}
Average hashtags: {hashtag_count:.1f}
Captions with questions: {question_count}

The computed best posting time is:
{best_time}

Generate exactly 5 NEW post ideas in a similar style.
Do not copy existing captions word for word.

Every idea MUST use this exact best_time:
{best_time}

Return ONLY valid JSON in this format:
[
  {{
    "platform": "Instagram",
    "post_type": "Image",
    "caption": "New caption here",
    "best_time": "{best_time}"
  }}
]
"""

            with st.spinner("Generating ideas..."):

                try:
                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        temperature=0.7
                    )

                    result = response.choices[0].message.content

                    result = re.sub(
                        r"^```(?:json)?\s*|\s*```$",
                        "",
                        result.strip()
                    )

                    ideas = json.loads(result)

                    if not isinstance(ideas, list) or len(ideas) != 5:
                        raise ValueError(
                            "AI must return exactly 5 ideas."
                        )

                    for idea in ideas:
                        if idea.get("best_time") != best_time:
                            raise ValueError(
                                "AI returned an incorrect best_time."
                            )

                    st.success("5 AI ideas generated successfully!")

                    for i, idea in enumerate(ideas, 1):
                        st.markdown(f"### Idea {i}")
                        st.write("Platform:", idea["platform"])
                        st.write("Post type:", idea["post_type"])
                        st.write("Caption:")
                        st.code(idea["caption"])
                        st.write("Best time:", idea["best_time"])

                except Exception as e:
                    st.error(f"AI error: {e}")

    except Exception as e:
        st.error(f"Unable to process CSV: {e}")

else:
    st.info("Please upload your social_posts.csv file to begin.")