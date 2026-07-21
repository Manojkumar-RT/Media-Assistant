from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import re

from database import init_db, SessionLocal, Thread, Message
from utils import extract_pdf_text
from rag_pipeline import build_store, query_rag, summarize_text
from youtube_utils import get_transcript
from video_utils import (
    transcribe_video_file,
    parse_timestamp,
    get_nearby_segment
)

app = FastAPI()
init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

stores = []
current_thread_id = None
current_video_text = ""


# ---------------- Models ----------------
class YouTubeRequest(BaseModel):
    url: str


class RenameRequest(BaseModel):
    title: str


# ---------------- Home ----------------
@app.get("/")
def home():
    return {"message": "AI Media Assistant Backend Running 🚀"}


# ---------------- PDF Upload ----------------
@app.post("/upload/")
async def upload(file: UploadFile = File(...)):
    try:
        text = extract_pdf_text(file)
        stores.append(build_store(text))

        return {"message": "PDF uploaded successfully"}

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


# ---------------- MP4 Upload ----------------
@app.post("/upload_video/")
async def upload_video(file: UploadFile = File(...)):
    global current_video_text

    try:
        temp_name = f"temp_{file.filename}"

        with open(temp_name, "wb") as f:
            f.write(await file.read())

        current_video_text = transcribe_video_file(temp_name)
        stores.append(build_store(current_video_text))

        os.remove(temp_name)

        return {
            "message": "Video uploaded and analyzed successfully"
        }

    except Exception as e:
        return {"error": str(e)}


# ---------------- YouTube ----------------
@app.post("/youtube/")
async def youtube(data: YouTubeRequest):
    global current_video_text

    try:
        text = get_transcript(data.url)

        current_video_text = text
        stores.append(build_store(text))

        return {
            "message": "YouTube processed successfully"
        }

    except Exception as e:
        return {"error": str(e)}


# ---------------- Summaries ----------------
@app.get("/summarize_last/")
def summarize_last():
    if not stores:
        return {"error": "No source uploaded"}

    text = stores[-1]["chunks"]
    merged = "\n".join(text)

    summary = summarize_text(merged)

    return {"summary": summary}


@app.get("/summarize_video/")
def summarize_video():
    if not current_video_text:
        return {"error": "No video loaded"}

    summary = summarize_text(current_video_text)

    return {"summary": summary}


# ---------------- Timestamp ----------------
@app.get("/timestamp/")
def timestamp(time: str):
    if not current_video_text:
        return {"error": "No video loaded"}

    sec = parse_timestamp(time)
    segment = get_nearby_segment(current_video_text, sec)

    return {
        "time": time,
        "answer": segment
    }


# ---------------- New Thread ----------------
@app.post("/thread/new")
def new_thread():
    global current_thread_id

    db = SessionLocal()

    row = Thread(title="New Chat")
    db.add(row)
    db.commit()
    db.refresh(row)

    current_thread_id = row.id

    return {"thread_id": row.id}


# ---------------- Chat Stream ----------------
@app.get("/chat_stream/")
async def chat_stream(query: str):
    global current_thread_id

    db = SessionLocal()

    # Timestamp detection
    match = re.search(r"(\d{1,2}:\d{2})", query)
    if match and current_video_text:
        ts = match.group(1)
        sec = parse_timestamp(ts)
        segment = get_nearby_segment(current_video_text, sec)

        def instant():
            yield f"At {ts}, this part is discussed:\n\n{segment}"

        return StreamingResponse(
            instant(),
            media_type="text/plain"
        )

    if not stores:
        # general mode
        stores.append(build_store("General assistant mode"))

    if current_thread_id is None:
        row = Thread(title=query[:30])
        db.add(row)
        db.commit()
        db.refresh(row)

        current_thread_id = row.id

    db.add(Message(
        thread_id=current_thread_id,
        role="user",
        content=query
    ))
    db.commit()

    completion, ids = query_rag(query, stores[-1])

    def generate():
        full = ""

        for chunk in completion:
            token = chunk.choices[0].delta.content

            if token:
                full += token
                yield token

        cites = " ".join([f"[{i}]" for i in ids])
        yield f"\n\n{cites}"

        db.add(Message(
            thread_id=current_thread_id,
            role="bot",
            content=full + " " + cites
        ))
        db.commit()

    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )


# ---------------- Sources ----------------
@app.get("/sources/")
def sources():
    all_chunks = []

    for store in stores:
        all_chunks.extend(store["chunks"])

    return all_chunks


# ---------------- Threads ----------------
@app.get("/threads/")
def threads():
    db = SessionLocal()

    rows = db.query(Thread).order_by(Thread.id.desc()).all()

    return [
        {"id": r.id, "title": r.title}
        for r in rows
    ]


@app.get("/thread/{thread_id}")
def get_thread(thread_id: int):
    db = SessionLocal()

    rows = db.query(Message).filter(
        Message.thread_id == thread_id
    ).all()

    return [
        {
            "role": r.role,
            "content": r.content
        }
        for r in rows
    ]


@app.put("/thread/{thread_id}/rename")
def rename_thread(thread_id: int, data: RenameRequest):
    db = SessionLocal()

    row = db.query(Thread).filter(
        Thread.id == thread_id
    ).first()

    if not row:
        return {"error": "Not found"}

    row.title = data.title
    db.commit()

    return {"message": "Renamed"}


@app.delete("/thread/{thread_id}")
def delete_thread(thread_id: int):
    db = SessionLocal()

    row = db.query(Thread).filter(
        Thread.id == thread_id
    ).first()

    if row:
        db.delete(row)
        db.commit()

    return {"message": "Deleted"}