
import streamlit as st
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

API_KEY = st.secrets["YOUTUBE_API_KEY"]
ACCESS_CODES = [c.strip() for c in st.secrets.get("ACCESS_CODES", "").split(",") if c.strip()]
youtube = build("youtube", "v3", developerKey=API_KEY)

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_niche(keyword):
    search = youtube.search().list(
        q=keyword, part="id", type="video", maxResults=10
    ).execute()
    video_ids = [i["id"]["videoId"] for i in search.get("items", []) if "videoId" in i["id"]]
    if not video_ids:
        return 0, 0, []

    videos = youtube.videos().list(
        part="statistics,snippet", id=",".join(video_ids)
    ).execute()
    rows = [
        {"title": v["snippet"]["title"], "views": int(v["statistics"].get("viewCount", 0))}
        for v in videos["items"]
    ]
    views = [r["views"] for r in rows]
    avg = sum(views) // len(views) if views else 0
    competition = search["pageInfo"]["totalResults"]
    return avg, competition, rows

st.title("یوٹیوب نِش finder")
code = st.text_input("رسائی کوڈ (ادائیگی کے بعد ملے گا)", type="password")
paid = code.strip() in ACCESS_CODES
keyword = st.text_input("کی ورڈ لکھیں", "AI tools")

if st.button("اسکور دیکھیں"):
    if not keyword.strip():
        st.warning("براہِ کرم کی ورڈ لکھیں۔")
    else:
        try:
            avg, comp, rows = fetch_niche(keyword.strip())
        except HttpError:
            st.error("آج کا کوٹہ ختم ہو گیا ہے یا کوئی خرابی آئی ہے۔ کل دوبارہ کوشش کریں۔")
        else:
            st.write(f"اوسط ویوز: {avg}")
            if paid:
                st.write(f"مقابلہ (نتائج کی تعداد): {comp}")
                st.write("ویڈیوز کی تفصیل:")
                for r in rows:
                    st.write(f"- {r['title']} ({r['views']} ویوز)")
            else:
                st.info("مقابلہ اور تمام ویڈیوز کی تفصیل ادائیگی کے بعد ملے گی۔")
                st.write("کچھ ویڈیوز:")
                for r in rows[:3]:
                    st.write(f"- {r['title']}")