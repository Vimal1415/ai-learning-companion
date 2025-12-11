AI-Driven Quiz Generation & Weakness Detection System

This project is an intelligent learning assistant that transforms PDF study materials into interactive quizzes using Groq LLMs and a lightweight RAG (Retrieval-Augmented Generation) workflow. It automatically extracts text from uploaded PDFs, retrieves the most relevant content using embeddings, generates high-quality MCQs, and analyzes user responses to detect topic-wise weaknesses.

Built using FastAPI with fully asynchronous processing, the system offers fast response times, scalable design, and clean modular components — making it ideal for personalized learning, exam preparation, and AI-driven study tools.

🚀 Key Features
📄 1. PDF-to-Quiz Generation

Extracts text from any uploaded PDF.

Splits content into semantic chunks for better retrieval.

Creates structured quizzes using Groq Llama models.

🔍 2. RAG-Powered Question Generation

Embeddings + FAISS used to retrieve only the most relevant chunks.

Ensures MCQs reflect the core concepts inside the uploaded PDF.

Results in accurate, context-aligned questions.

🧠 3. AI-Generated MCQs

Each question includes:

4 options

Correct answer

Topic/skill tags

Difficulty label

Clean JSON format perfect for UI integration.

📊 4. Weakness Detection

Evaluates user answers and identifies:

Topics they struggle with

Patterns of incorrect choices

Areas needing revision

Designed for personalized, adaptive learning.

⚡ 5. Async FastAPI Backend

Fully asynchronous pipelines for:

PDF parsing

RAG retrieval

MCQ generation

Performance scoring

Enables fast and scalable quiz creation.

🛠 Tech Stack

Backend: FastAPI, Python, asyncio
AI/LLMs: Groq API (Llama 3 / Mixtral models)
RAG: FAISS, custom embedding pipeline
Parsing: PyPDF
Validation: Pydantic
Other Tools: NumPy, uuid, environment-based config

📘 How It Works (High-Level)
1. PDF Processing

User uploads a PDF → text extracted → split into manageable chunks.

2. Embedding & Indexing

Each chunk is converted into an embedding → stored in a FAISS vector index.

3. Retrieval

When generating MCQs, the system pulls the top-k relevant text chunks.

4. LLM Question Generation

Groq LLM creates:

Question

Options

Correct answer

Skill tags

Difficulty

5. Weakness Analysis

User submits answers → system compares with correct ones → identifies weak topics using tag frequency and incorrect pattern scoring.
