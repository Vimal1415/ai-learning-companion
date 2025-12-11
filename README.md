# 🧠 AI-Driven Quiz Generation & Weakness Detection System

This project is an intelligent learning assistant that transforms PDF study materials into interactive quizzes using **Groq LLMs** and a lightweight **Retrieval-Augmented Generation (RAG)** workflow. It automatically extracts text from uploaded PDFs, retrieves the most relevant content using embeddings, generates high-quality Multiple-Choice Questions (MCQs), and analyzes user responses to detect topic-wise weaknesses.

Built using **FastAPI** with fully asynchronous processing, the system offers fast response times, a scalable design, and clean modular components — making it ideal for personalized learning, exam preparation, and AI-driven study tools.

---

## 🚀 Key Features

### 📄 1. PDF-to-Quiz Generation
* **Extracts text** from any uploaded PDF.
* **Splits content** into semantic chunks for better retrieval.
* Creates structured quizzes using **Groq Llama/Mixtral models**.

### 🔍 2. RAG-Powered Question Generation
* **Embeddings + FAISS** are used to retrieve only the most relevant text chunks (top-k retrieval).
* Ensures MCQs directly reflect the core concepts inside the uploaded PDF.
* Results in **accurate, context-aligned** questions, minimizing LLM hallucination.

### 🧠 3. AI-Generated MCQs
Each question is generated in a clean **JSON format** perfect for UI integration, and includes:
* The Question prompt
* **4 Options**
* **Correct Answer**
* **Topic/Skill Tags** (for weakness detection)
* **Difficulty Label** (Easy, Medium, Hard)

### 📊 4. Weakness Detection
Evaluates user answers against the correct answers and their associated tags to identify:
* **Topics/Skills** they struggle with (high-frequency incorrect tags).
* **Patterns** of incorrect choices.
* Areas needing immediate revision, supporting **personalized, adaptive learning**.

### ⚡ 5. Async FastAPI Backend
A robust, high-performance backend with **fully asynchronous pipelines** for:
* PDF parsing and chunking
* RAG retrieval and indexing
* MCQ generation (Leveraging Groq's high-speed inference)
* Performance scoring and analysis
This structure enables **fast and scalable** quiz creation and delivery.

---

## 🛠 Tech Stack

| Component | Tools/Technologies Used | Purpose |
| :--- | :--- | :--- |
| **Backend** | FastAPI, Python, `asyncio` | High-speed, scalable API framework |
| **AI/LLMs** | **Groq API** (Llama 3 / Mixtral models) | Fast, high-quality, on-demand MCQ generation |
| **RAG/Vector DB** | **FAISS**, custom embedding pipeline | Efficient vector search and relevant context retrieval |
| **Parsing** | `PyPDF` | Reliable PDF text extraction |
| **Validation** | `Pydantic` | Data modeling and strict schema enforcement |
| **Other Tools** | `NumPy`, `uuid`, `dotenv` config | Data manipulation, unique ID generation, environment management |

---

## 📘 How It Works (High-Level)

The system operates via a streamlined 5-stage pipeline, leveraging the RAG pattern for context-aware generation.



### 1. PDF Processing
* The user uploads a PDF file.
* Text is extracted from the PDF.
* The continuous text is then **split into manageable, semantic chunks**.

### 2. Embedding & Indexing
* Each text chunk is converted into a **high-dimensional embedding vector**.
* These vectors are stored in a **FAISS vector index** for rapid search.

### 3. Retrieval
* To generate questions, the system selects a specific topic/concept.
* It then uses the FAISS index to pull the **top-k relevant text chunks** as context.

### 4. LLM Question Generation
* The retrieved context is passed to the **Groq LLM** along with a system prompt and a desired output schema.
* The Groq LLM generates the **Question, Options, Correct Answer, Skill Tags, and Difficulty** in the required JSON format.

### 5. Weakness Analysis
* After the user submits their quiz answers, the system compares them with the correct answers.
* It aggregates the **tags** of all incorrectly answered questions to identify and quantify the user's **weakest topics**.
* This data is used to provide targeted feedback and suggest personalized study material.
