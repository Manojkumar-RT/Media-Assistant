import os
import cv2
import yt_dlp

from PIL import Image
from transformers import BlipProcessor, BlipForConditionalGeneration

processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
vision_model = BlipForConditionalGeneration.from_pretrained(
    "Salesforce/blip-image-captioning-base"
)


def download_video(url):
    output = "video.mp4"

    ydl_opts = {
        "format": "mp4",
        "outtmpl": output,
        "quiet": True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return output


def extract_frames(video_path, interval=5):
    cap = cv2.VideoCapture(video_path)

    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps * interval)

    frames = []
    count = 0
    saved = 0

    while True:
        success, frame = cap.read()
        if not success:
            break

        if count % frame_interval == 0:
            frame_path = f"frame_{saved}.jpg"
            cv2.imwrite(frame_path, frame)
            frames.append(frame_path)
            saved += 1

        count += 1

    cap.release()
    return frames


def caption_image(image_path):
    image = Image.open(image_path).convert("RGB")

    inputs = processor(images=image, return_tensors="pt")
    output = vision_model.generate(**inputs)

    caption = processor.decode(output[0], skip_special_tokens=True)
    return caption


def analyze_video_frames(url):
    video_path = download_video(url)
    frames = extract_frames(video_path, interval=5)

    descriptions = []

    for i, frame in enumerate(frames):
        caption = caption_image(frame)
        descriptions.append(f"At {i*5}s: {caption}")

        os.remove(frame)

    if os.path.exists(video_path):
        os.remove(video_path)

    return "\n".join(descriptions)