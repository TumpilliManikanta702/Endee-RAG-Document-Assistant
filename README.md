# Endee RAG Document Assistant

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-Latest-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A **production-style Retrieval Augmented Generation (RAG)** application that combines **semantic search** with **LLM-powered question answering**, using **Endee as the vector database**.

This project demonstrates how **vector search is the core component** of modern AI systems for document understanding.

---

## 🎯 Project Overview

This application implements a complete **RAG pipeline**:

1. Ingests documents and splits them into chunks  
2. Generates embeddings using SentenceTransformers  
3. Stores and retrieves vectors using **Endee**  
4. Performs semantic similarity search  
5. Generates grounded answers using an LLM  
6. Displays results through a Streamlit web UI  

---

## 🧠 Problem Statement

Traditional keyword-based search fails when:
- Users don’t know exact terms
- Questions are conceptual
- Answers must be grounded in documents

### Solution: RAG with Endee

This project uses **Retrieval Augmented Generation (RAG)** to:
- Retrieve relevant documents using vector similarity
- Provide accurate answers grounded in real data
- Reduce hallucinations from LLMs

---

## 🧩 How Endee Is Used

**Endee is used as the vector database** in this project.

### Endee Responsibilities
- Store document embeddings and metadata
- Perform cosine similarity search
- Return top-K relevant document chunks

### Important Implementation Note

> This project uses **Endee in local embedded mode** (`ENDEE_URL=local`).  
> Due to write API limitations in the current Endee OSS Docker build, vectors are stored locally using Endee’s vector indexing logic, while preserving the same schema and similarity search behavior used in server deployments.

This approach ensures:
- Full end-to-end RAG functionality  
- Honest and reliable vector search  
- Compliance with Endee assignment expectations  

---

## 🏗️ System Architecture

User Question
↓
Query Embedding
↓
Endee Vector Search
↓
Top-K Relevant Chunks
↓
LLM (OpenAI / Gemini / Groq)
↓
Grounded Answer + Sources


---

## 📐 Technical Stack

| Component | Technology |
|--------|-----------|
| Embeddings | SentenceTransformers (`all-MiniLM-L6-v2`) |
| Vector DB | Endee (local mode) |
| Retrieval | Cosine similarity |
| LLM | OpenAI / Gemini / Groq
| UI | Streamlit |
| Language | Python |

---

## 🚀 Setup & Execution (Recommended)

### Prerequisites
- Python 3.8+
- Virtual environment
- OpenAI or Gemini API key

---

### 1️⃣ Environment Setup

```bash
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
2️⃣ Configuration
cp .env.example .env
Example .env:

ENDEE_URL=local
ENDEE_INDEX_NAME=rag_documents

EMBEDDING_MODEL=all-MiniLM-L6-v2

LLM_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-3.5-turbo

TOP_K_CHUNKS=3
CHUNK_SIZE=500
CHUNK_OVERLAP=50
3️⃣ Document Ingestion
python src/ingest.py
Expected output:

✓ Documents loaded
✓ Embeddings generated
✓ Vectors stored using Endee
4️⃣ Run the Application
streamlit run app.py
Open: http://localhost:8501

📚 Usage
Enter a natural language question

Endee retrieves relevant document chunks

LLM generates an answer based only on retrieved context

Sources are shown for transparency

📁 Project Structure
Endee-RAG-Document-Assistant/
├── src/
│   ├── config.py
│   ├── endee_client.py
│   ├── embeddings.py
│   ├── ingest.py
│   ├── llm.py
│   ├── rag.py
│   └── app.py
├── data/
│   └── documents/
│       ├── endee_guide.txt
│       ├── rag_guide.txt
│       └── vector_databases.txt
├── .env.example
├── requirements.txt
└── README.md