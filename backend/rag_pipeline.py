import faiss
import numpy as np
import os

from groq import Groq
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

embed_model = SentenceTransformer("all-MiniLM-L6-v2")

client = Groq(
    api_key="gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
)


# ---------------------------------
# Chunk text
# ---------------------------------
def chunk_text(text, size=700):
    chunks = []

    for i in range(0, len(text), size):
        chunks.append(text[i:i + size])

    return chunks


# ---------------------------------
# Build Vector Store
# ---------------------------------
def build_store(text):
    chunks = chunk_text(text)

    vectors = embed_model.encode(chunks)
    vectors = np.array(vectors).astype("float32")

    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)

    return {
        "chunks": chunks,
        "index": index
    }


# ---------------------------------
# Chat + RAG
# ---------------------------------
def query_rag(query, store, top_k=3):
    q = embed_model.encode([query]).astype("float32")

    _, ids = store["index"].search(q, top_k)
    chosen = ids[0].tolist()

    context = "\n".join(
        [store["chunks"][i] for i in chosen]
    )

    prompt = f"""
You are a helpful AI assistant.

Behave naturally like ChatGPT:
- Friendly
- Clear
- Smart
- Conversational

If context is useful, use it.
If not enough context, answer honestly.

Context:
{context}

User:
{query}
"""

    completion = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        stream=True
    )

    return completion, chosen


# ---------------------------------
# Direct Summarizer
# ---------------------------------
def summarize_text(text):
    prompt = f"""
Summarize clearly:

{text[:6000]}
"""

    result = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return result.choices[0].message.content
#model="openai/gpt-oss-20b",