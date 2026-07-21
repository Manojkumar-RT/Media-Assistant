import re
import whisper

whisper_model = whisper.load_model("base")


# ---------------------------------
# Parse timestamps
# ---------------------------------
def parse_timestamp(text: str):
    text = text.strip().lower()

    if re.match(r"^\d{1,2}:\d{2}$", text):
        m, s = text.split(":")
        return int(m) * 60 + int(s)

    if re.match(r"^\d{1,2}:\d{2}:\d{2}$", text):
        h, m, s = text.split(":")
        return int(h) * 3600 + int(m) * 60 + int(s)

    return 0


# ---------------------------------
# MP4 / Audio transcription
# ---------------------------------
def transcribe_video_file(path: str):
    result = whisper_model.transcribe(path)
    return result["text"]


# ---------------------------------
# Segment around timestamp
# ---------------------------------
def get_nearby_segment(text, seconds):
    approx = int((seconds / 15) * 120)

    start = max(0, approx - 250)
    end = min(len(text), approx + 250)

    return text[start:end]


# ---------------------------------
# Summary Prompt
# ---------------------------------
def build_summary_prompt(text):
    return f"""
Summarize this video clearly.

{text[:6000]}
"""