import streamlit as st
from googleapiclient.discovery import build

API_KEY = st.secrets["YOUTUBE_API_KEY"]
youtube = build("youtube", "v3", developerKey=API_KEY)

def score_niche(keyword):
    search = youtube.search().list(
        q=keyword, part="id", type="video", maxResults=10
    ).execute()
    video_ids = [i["id"]["videoId"] for i in search["items"]]

    videos = youtube.videos().list(
        part="statistics", id=",".join(video_ids)
    ).execute()
    views = [int(v["statistics"].get("viewCount", 0)) for v in videos["items"]]

    avg_views = sum(views) // len(views) if views else 0
    competition = search["pageInfo"]["totalResults"]
    return avg_views, competition

st.title("یوٹیوب نِش finder")
keyword = st.text_input("کی ورڈ لکھیں", "AI tools")

if st.button("اسکور دیکھیں"):
    avg, comp = score_niche(keyword)
    st.write(f"اوسط ویوز: {avg}")
    st.write(f"مقابلہ (نتائج کی تعداد): {comp}")
