# Project File Structure & File Reference

Complete file structure for Endee RAG Document Assistant:

```
Endee RAG Document Assistant/
├── README.md                          ← Main documentation (START HERE)
├── DEVELOPMENT.md                     ← Developer guide
├── .gitignore                         ← Git ignore rules
│
├── quickstart.bat                     ← Windows quick start script
├── quickstart.sh                      ← macOS/Linux quick start script
├── verify_setup.py                    ← Setup verification script
│
├── endee/                             ← Main application directory
│   │
│   ├── docker-compose.yml             ← Endee server Docker config
│   ├── requirements.txt               ← Python dependencies
│   ├── .env.example                   ← Configuration template
│   ├── .env                           ← Configuration (LOCAL - NOT in git)
│   │
│   ├── config.py                      ← Configuration management
│   │   └── Config class with environment validation
│   │
│   ├── endee_client.py                ← Endee API wrapper
│   │   ├── EndeeClient class
│   │   └── Methods: create_index, upsert_vectors, query, health_check
│   │
│   ├── embeddings.py                  ← Text-to-vector conversion
│   │   ├── EmbeddingGenerator class
│   │   └── Model: all-MiniLM-L6-v2 (384 dimensions)
│   │
│   ├── ingest.py                      ← Document ingestion pipeline
│   │   ├── DocumentProcessor: Load, chunk, prepare documents
│   │   ├── Ingester: Orchestrate complete pipeline
│   │   └── Main entry point for ingestion
│   │
│   ├── llm.py                         ← LLM provider integration
│   │   ├── BaseLLM: Abstract interface
│   │   ├── OpenAILLM: OpenAI implementation
│   │   ├── GeminiLLM: Google Gemini implementation
│   │   └── LLMFactory: Factory pattern for switching
│   │
│   ├── rag.py                         ← Main RAG pipeline
│   │   ├── RAGPipeline class
│   │   ├── Methods: retrieve, format_context, query
│   │   └── Full semantic search + LLM generation
│   │
│   └── app.py                         ← Streamlit web UI
│       ├── Streamlit application entry point
│       ├── Session state management
│       ├── Health checks
│       └── User interface
│
└── data/                              ← Data directory
    └── documents/                     ← Document storage
        ├── vector_databases.txt       ← Sample doc: Vector DB concepts
        ├── rag_guide.txt              ← Sample doc: RAG explanation
        └── endee_guide.txt            ← Sample doc: Endee guide
```

## File Relationships

```
┌─────────────────────────────────────────────────────────────┐
│ app.py (Streamlit UI)                                       │
│ Entry point for web interface                              │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ├─→ config.py (Configuration)
                 │   └─ Loads .env variables
                 │
                 ├─→ rag.py (RAG Pipeline)
                 │   ├─ embeddings.py (Generate query embeddings)
                 │   ├─ endee_client.py (Search vectors)
                 │   └─ llm.py (Generate answer)
                 │
                 └─→ endee_client.py (Health check)
                     └─ HTTP requests to Endee


┌─────────────────────────────────────────────────────────────┐
│ ingest.py (Document Ingestion)                              │
│ Entry point for loading documents                           │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ├─→ config.py (Configuration)
                 │
                 ├─→ DocumentProcessor
                 │   └─ Reads from ../data/documents/
                 │
                 ├─→ embeddings.py (Generate embeddings)
                 │   ├─ SentenceTransformers
                 │   └─ all-MiniLM-L6-v2 model
                 │
                 └─→ endee_client.py (Store vectors)
                     └─ HTTP requests to Endee


┌─────────────────────────────────────────────────────────────┐
│ Endee Server (Docker)                                       │
│ Listens on http://localhost:8080                           │
└─────────────────────────────────────────────────────────────┘

All Python modules connect to Endee via HTTP REST API
```

## Configuration Files

### .env (DO NOT COMMIT)
```
ENDEE_URL=http://localhost:8080
ENDEE_INDEX_NAME=documents
EMBEDDING_MODEL=all-MiniLM-L6-v2
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-3.5-turbo
TOP_K_CHUNKS=3
CHUNK_SIZE=500
CHUNK_OVERLAP=50
DEBUG=False
```

### docker-compose.yml
- Defines Endee container
- Exposes port 8080
- Mounts persistent volume for vector data
- Sets environment variables

### requirements.txt
```
sentence-transformers==2.2.2
requests==2.31.0
python-dotenv==1.0.0
streamlit==1.28.1
openai==1.3.9
google-generativeai==0.3.0
```

## Key Files for Each Task

### Starting the Application
1. `quickstart.bat` (Windows) or `quickstart.sh` (macOS/Linux)
2. `verify_setup.py` (Check prerequisites)
3. `docker-compose.yml` (Start Endee)

### Ingesting Documents
1. Place documents in `../data/documents/`
2. Run: `python ingest.py`
3. Uses: `config.py`, `embeddings.py`, `endee_client.py`

### Querying
1. Run: `streamlit run app.py`
2. Uses: `config.py`, `rag.py`, `llm.py`, `endee_client.py`

### Development
1. Read: `DEVELOPMENT.md` (Architecture guide)
2. Modify: Individual modules as needed
3. Test: Run verification script

## File Sizes (Approximate)

| File | Size | Purpose |
|------|------|---------|
| config.py | 1.5 KB | Configuration management |
| endee_client.py | 4.5 KB | HTTP client wrapper |
| embeddings.py | 1.5 KB | Embedding generation |
| ingest.py | 4.5 KB | Document processing |
| llm.py | 3.5 KB | LLM providers |
| rag.py | 3.5 KB | RAG pipeline |
| app.py | 5.5 KB | Streamlit UI |
| README.md | 20 KB | Main documentation |
| DEVELOPMENT.md | 12 KB | Developer guide |

**Total Python Code: ~28 KB** (Very compact!)

## File Edit Checklist

For common customizations:

- **Add new LLM provider**: Edit `llm.py` and `config.py`
- **Change embedding model**: Edit `config.py` (not recommended)
- **Add document types**: Edit `ingest.py` DocumentProcessor
- **Customize UI**: Edit `app.py`
- **Add features**: See `DEVELOPMENT.md`

## File Dependencies Summary

```
app.py
├── config.py
├── rag.py
│   ├── embeddings.py
│   ├── endee_client.py
│   └── llm.py
│       └── config.py
└── endee_client.py
    └── config.py

ingest.py
├── config.py
├── embeddings.py
│   └── config.py
└── endee_client.py
    └── config.py

verify_setup.py
└── (standalone, no imports)
```

## Important Notes

- **config.py** is imported by almost everything - centralized configuration
- **endee_client.py** is the only direct connection to Endee server
- **llm.py** abstracts LLM provider switching via factory pattern
- **rag.py** orchestrates the complete retrieval + generation flow
- **app.py** is the only Streamlit-dependent module
- **ingest.py** is standalone and can be run independently

## Version Control

Files to commit to git:
- All `.py` files (source code)
- `README.md`, `DEVELOPMENT.md` (documentation)
- `requirements.txt` (dependencies)
- `.env.example` (template)
- `.gitignore` (ignore rules)
- `docker-compose.yml` (container config)

Files to NOT commit:
- `.env` (contains secrets)
- `venv/` (virtual environment)
- `__pycache__/` (Python cache)
- `.streamlit/` (local config)
- `*.log` (logs)

---

This structure is designed to be:
- **Clean**: Each file has one clear purpose
- **Modular**: Easy to extend or modify
- **Maintainable**: Clear dependencies and organization
- **Interview-Ready**: Professional and well-organized
