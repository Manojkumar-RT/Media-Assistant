import re
from youtube_transcript_api import YouTubeTranscriptApi
import yt_dlp


def get_video_id(url: str):
    patterns = [
        r"v=([a-zA-Z0-9_-]{11})",
        r"youtu\.be/([a-zA-Z0-9_-]{11})",
        r"shorts/([a-zA-Z0-9_-]{11})"
    ]

    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)

    return None


def transcript_api(video_id):
    api = YouTubeTranscriptApi()
    items = api.fetch(video_id)

    return " ".join([x.text for x in items])


def metadata_fallback(url):
    opts = {
        "quiet": True,
        "skip_download": True,
        "cookiesfrombrowser": ("chrome",)
    }

    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)

        title = info.get("title", "")
        desc = info.get("description", "")

        return f"{title}\n\n{desc}"


def get_transcript(url: str):
    video_id = get_video_id(url)

    if not video_id:
        raise Exception("Invalid YouTube URL")

    try:
        return transcript_api(video_id)
    except:
        pass

    try:
        return metadata_fallback(url)
    except:
        pass

    raise Exception(
        "Could not analyze this YouTube video."
    )