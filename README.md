AI Media Assistant – Document & Video Understanding with RAG

An intelligent AI-powered Media Assistant that enables users to interact with PDF documents, YouTube videos, and uploaded video files through natural language conversations. The application leverages Retrieval-Augmented Generation (RAG), semantic search, and conversational AI to deliver accurate, context-aware responses with source attribution.

Overview

AI Media Assistant is a full-stack application that combines document processing, video transcription, semantic search, and Large Language Models (LLMs) to create an interactive knowledge assistant.

Users can upload documents, analyze YouTube videos, transcribe local video files, and ask questions in natural language. The system retrieves relevant information using vector embeddings before generating responses, ensuring more reliable and context-aware answers.

Features
  Document Intelligence
  Upload and analyze PDF documents
  OCR support for scanned PDFs and embedded images
  Automatic document summarization
  Semantic question answering
  Source-aware responses
Video Understanding
  Upload MP4 video files
  Automatic speech-to-text transcription using Whisper
  Video summarization
  Timestamp-based question answering
YouTube Analysis
  Analyze YouTube videos directly from their URL
  Fetch transcripts automatically
  Generate concise summaries
  Ask questions about video content
  Timestamp-aware responses
AI
  Conversational question answering
  Streaming AI responses
  Context-aware conversations
  Multi-thread chat support
Retrieval-Augmented Generation (RAG)
  Intelligent document chunking
  Semantic vector embeddings
  Fast similarity search using FAISS
  Context retrieval before response generation
Chat Management
  Conversation history
  Multiple chat threads
  Rename and delete conversations
  Persistent storage usi
System Architecture
                    User
                      │
                      ▼
           Frontend (HTML/CSS/JS)
                      │
              REST API Requests
                      │
                      ▼
               FastAPI Backend
                      │
      ┌───────────────┼────────────────┐
      │               │                │
      ▼               ▼                ▼
 PDF Processing   Video Processing   YouTube Processing
      │               │                │
      ▼               ▼                ▼
 OCR + Text      Whisper STT      Transcript API
 Extraction      Transcription     + yt-dlp
      │               │                │
      └───────────────┼────────────────┘
                      ▼
             Text Chunking
                      ▼
 Sentence Transformers Embeddings
                      ▼
            FAISS Vector Store
                      ▼
         Relevant Context Retrieval
                      ▼
              Groq LLM (Llama 3)
                      ▼
           Streaming AI Response

#Tech Stack
Frontend
HTML5
CSS3
JavaScript (ES6)
#Backend
Python
FastAPI
Uvicorn
AI & Machine Learning
Groq API (Llama 3)
Sentence Transformers
FAISS
#Document Processing
PyPDF
PyMuPDF (fitz)
pytesseract
#Video Processing
OpenAI Whisper
FFmpeg
#YouTube Integration
youtube-transcript-api
yt-dlp
#Database
SQLite
SQLAlchemy


ng SQLite
