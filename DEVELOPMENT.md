# Endee RAG Document Assistant - Development Guide

## Project Architecture

This document provides insights into the project architecture for developers.

## Code Organization

### Core Modules

```
Module Chain:
config.py → endee_client.py, embeddings.py, llm.py
                    ↓
                 ingest.py → [Endee Server]
                    ↓
                  rag.py ← query input
                    ↓
                  app.py → [Streamlit UI]
```

## Module Dependencies

### config.py
- **Role**: Configuration management
- **Imports**: os, dotenv
- **Exports**: Config class with validation
- **Key Methods**: validate()

### endee_client.py
- **Role**: HTTP client for Endee API
- **Depends on**: config.py
- **Key Methods**: create_index(), upsert_vectors(), query(), health_check()
- **Error Handling**: Graceful failures with print messages

### embeddings.py
- **Role**: Text-to-vector conversion
- **Depends on**: config.py, sentence-transformers library
- **Key Methods**: encode(), encode_single()
- **Model**: all-MiniLM-L6-v2 (384 dimensions)

### ingest.py
- **Role**: Load documents, create embeddings, store in Endee
- **Depends on**: config.py, endee_client.py, embeddings.py
- **Key Classes**: 
  - DocumentProcessor: Handles chunking
  - Ingester: Orchestrates the pipeline
- **Process**: Load → Chunk → Embed → Upsert

### llm.py
- **Role**: LLM provider abstraction
- **Depends on**: config.py, openai/google-generativeai libraries
- **Key Classes**:
  - BaseLLM: Abstract interface
  - OpenAILLM: OpenAI implementation
  - GeminiLLM: Google Gemini implementation
  - LLMFactory: Factory pattern for creation
- **Pattern**: Factory + Strategy for provider switching

### rag.py
- **Role**: Main RAG pipeline orchestration
- **Depends on**: embeddings.py, endee_client.py, llm.py
- **Key Class**: RAGPipeline
- **Methods**:
  - retrieve(): Get relevant documents
  - format_context(): Prepare context for LLM
  - query(): Full RAG pipeline
  - query_with_streaming(): Generator for streaming

### app.py
- **Role**: Streamlit web interface
- **Depends on**: rag.py, config.py, endee_client.py
- **Key Functions**:
  - initialize_session_state(): Setup
  - check_endee_health(): Status check
  - main(): UI logic

## Design Patterns Used

### Factory Pattern (llm.py)
```python
class LLMFactory:
    @staticmethod
    def create_llm() -> BaseLLM:
        if provider == "openai":
            return OpenAILLM()
        elif provider == "gemini":
            return GeminiLLM()
```

**Benefit**: Easy to add new LLM providers without changing existing code

### Strategy Pattern (llm.py)
```python
class BaseLLM(ABC):
    @abstractmethod
    def generate(self, prompt: str, context: str) -> str:
        pass
```

**Benefit**: Different implementations can be swapped easily

### Dependency Injection (via config.py)
```python
def __init__(self, url: str = None):
    self.url = url or Config.ENDEE_URL
```

**Benefit**: Easy to test with different configurations

## Adding New Features

### Add a New LLM Provider

1. In `llm.py`, create a new class extending `BaseLLM`:
```python
class AwsBedrockLLM(BaseLLM):
    def generate(self, prompt: str, context: str = None) -> str:
        # Implementation
        pass
```

2. Add to `LLMFactory.create_llm()`:
```python
elif provider == "bedrock":
    return AwsBedrockLLM()
```

3. Add config in `.env`:
```
LLM_PROVIDER=bedrock
BEDROCK_API_KEY=...
```

### Add Document Type Support

1. Modify `DocumentProcessor.load_documents()` in `ingest.py`:
```python
elif filename.endswith(".pdf"):
    # Use pdf library to extract text
    documents[filename] = extract_pdf_text(filepath)
```

2. Add library to `requirements.txt`:
```
PyPDF2==3.0.1
```

### Add Metadata Filtering

1. Extend `EndeeClient.query()` to support filters:
```python
def query(self, query_vector, top_k=5, filter=None):
    payload = {
        "vector": query_vector,
        "top_k": top_k,
        "filter": filter  # Add filter support
    }
```

2. Update `RAGPipeline.retrieve()` to use filters

## Testing Strategy

### Unit Test Example

```python
# test_embeddings.py
def test_embedding_dimension():
    gen = EmbeddingGenerator()
    embedding = gen.encode_single("Test")
    assert len(embedding) == 384

def test_encode_multiple():
    gen = EmbeddingGenerator()
    embeddings = gen.encode(["text1", "text2"])
    assert len(embeddings) == 2
```

### Integration Test Example

```python
# test_rag.py
def test_full_rag_pipeline():
    rag = RAGPipeline()
    result = rag.query("Test query")
    
    assert "query" in result
    assert "answer" in result
    assert "context" in result
    assert len(result["answer"]) > 0
```

## Performance Considerations

### Embedding Generation
- SentenceTransformers is CPU-efficient
- Consider GPU acceleration for large batches
- Current model (all-MiniLM-L6-v2) is small (22MB)

### Vector Search
- Endee handles this efficiently
- Response time: 5-20ms typical
- Scale: Millions of vectors supported

### LLM Generation
- OpenAI: Typically 1-3 seconds
- Gemini: Typically 1-2 seconds
- Consider streaming for better UX

### Optimization Tips

```python
# Batch embeddings (faster than one-by-one)
embeddings = generator.encode(texts)  # All at once

# Reduce context size if slow
# Edit config: TOP_K_CHUNKS=1

# Use cheaper models
# OPENAI_MODEL=gpt-3.5-turbo (cheaper than gpt-4)
```

## Debugging Tips

### Enable Debug Mode
```env
DEBUG=True
```

### Check Component Health

```python
# Test Endee
client = EndeeClient()
print(client.health_check())

# Test Embeddings
from embeddings import EmbeddingGenerator
gen = EmbeddingGenerator()
print(len(gen.encode_single("test")))

# Test RAG
from rag import RAGPipeline
rag = RAGPipeline()
result = rag.query("test")
print(result)
```

### Enable Request Logging

Add to `endee_client.py`:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
requests_log = logging.getLogger("requests.packages.urllib3")
requests_log.setLevel(logging.DEBUG)
requests_log.propagate = True
```

## Common Issues & Solutions

### ModuleNotFoundError
```bash
pip install -r requirements.txt
```

### Endee Connection Failed
```bash
docker-compose up -d
curl http://localhost:8080/health
```

### API Key Issues
```bash
# Check .env file
cat .env

# Ensure no quotes around keys
OPENAI_API_KEY=sk-... (not OPENAI_API_KEY="sk-...")
```

### Out of Memory
```bash
# Reduce chunk size
CHUNK_SIZE=250

# Process documents in smaller batches
# Modify ingest.py to batch upserts
```

## Code Quality

### Style Guide
- Follow PEP 8
- Use type hints where possible
- Add docstrings to all classes and methods
- Maximum line length: 100 characters

### Example:
```python
def query(self, query: str) -> Dict[str, Any]:
    """
    Full RAG query: retrieve and generate
    
    Args:
        query: User query
        
    Returns:
        Dictionary with query, context, and generated answer
    """
```

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes
git add .
git commit -m "Add new feature"

# Push to remote
git push origin feature/new-feature

# Create pull request
```

## Deployment Checklist

- [ ] .env file properly configured
- [ ] All dependencies installed
- [ ] API keys secured (not in git)
- [ ] Endee running in Docker
- [ ] Documents ingested
- [ ] Streamlit app tested locally
- [ ] README updated
- [ ] Code reviewed
- [ ] Tests pass
- [ ] Performance validated

## Future Enhancements

1. **Caching**: Add Redis for query result caching
2. **Monitoring**: Add Prometheus metrics
3. **Logging**: Structured logging with JSON output
4. **Testing**: Full test suite with coverage
5. **CI/CD**: GitHub Actions for automated testing
6. **Documentation**: API documentation with Swagger
7. **Performance**: Add query result streaming
8. **Security**: Implement API authentication

---

This guide should help developers understand and extend the project effectively.
