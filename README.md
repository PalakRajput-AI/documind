# DocuMind — AI-Powered Document Q&A Chatbot

![DocuMind answering a question with a page number](screenshot.png)

> Upload any document (PDF, DOCX, TXT) and chat with it using AI-powered semantic search — get answers with source snippets in plain English.

🔗 **Live Demo:** [https://chatbot-docai.streamlit.app](https://chatbot-docai.streamlit.app)

## Problem Statement
Professionals and students waste hours manually scanning through lengthy PDFs, reports, and research papers to find specific information. **DocuMind** solves this by letting users upload any document and ask questions in natural language — receiving answers with source snippets in seconds.

## Features
- 📄 Multi-format support — Upload PDF, DOCX, or TXT files
- 🔍 Hybrid search — Combines vector search (meaning) with BM25 keyword search (exact names, codes and numbers)
- 💬 Natural language Q&A — Ask questions the way you'd ask a person
- 🤖 Dual answer modes — Generative (AI-written, natural answers via Groq) and Extractive (100% local, no-API fallback)
- 📚 Source snippets — Every answer shows the retrieved parts of the document
- 📊 Live statistics — Track questions asked and document status
- ⚡ Fast retrieval — FAISS-powered vector search returns results in milliseconds
- 🆓 Free-tier architecture — Uses Groq's free API for generative answers, with a fully local extractive fallback if the API is ever unavailable

## Architecture
Document Upload → Text Chunking → Embedding Generation → FAISS Vector Store → User Question → FAISS Vector Search + BM25 Keyword Search → Reciprocal Rank Fusion → Generative or Extractive Answer

The system uses a Retrieval-Augmented Generation (RAG) style pipeline:
1. Documents are split into overlapping chunks for context preservation
2. Each chunk is converted into a 384-dimensional vector using Sentence Transformers
3. FAISS indexes these vectors for fast nearest-neighbor search
4. Each question is searched two ways, by meaning (FAISS) and by keywords (BM25), and the two rankings are joined with Reciprocal Rank Fusion
5. The most relevant chunks are passed to Groq's free LLM API (openai/gpt-oss-120b) to generate a natural, grounded answer
6. If the API is unavailable, the system automatically falls back to a local extractive method — ranking and returning the most relevant sentences directly from the document, with no external dependency

## Tech Stack
| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Embeddings | Sentence-Transformers (all-MiniLM-L6-v2) |
| Vector Search | FAISS (Facebook AI Similarity Search) |
| Keyword Search | BM25, written in Python |
| Generative LLM | Groq API (openai/gpt-oss-120b) — free tier |
| Document Parsing | pypdf, python-docx |
| Text Processing | LangChain Text Splitters |
| Language | Python 3.13 |
| Deployment | Streamlit Community Cloud |

## Project Structure
```
documind/
├── app/
│   └── main.py              # Streamlit UI
├── core/
│   ├── document_loader.py   # PDF/DOCX/TXT parsing
│   ├── chunker.py           # Text splitting logic
│   ├── embedder.py          # Sentence embedding generation
│   ├── vector_store.py      # FAISS index management
│   ├── hybrid_search.py     # BM25 search and joining the two rankings
│   └── rag_pipeline.py      # End-to-end RAG orchestration (generative + extractive)
├── tests/                   # Unit tests
├── eval_questions.py        # 50 test questions with page numbers
├── eval_retrieval.py        # Compares keyword, vector and hybrid search
├── run_eval.py              # Checks the final answers
├── owasp_llm_top10_2025.pdf # Test document
├── data/                    # Uploaded files & vector store (gitignored)
├── requirements.txt
└── README.md
```

## Run Locally
```
git clone https://github.com/PalakRajput-AI/documind.git
cd documind
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a .env file in the root folder with your free Groq API key:
```
GROQ_API_KEY=your_key_here
```

Then run:
```
streamlit run app/main.py
```

## Evaluation

Tested on the 45-page [OWASP Top 10 for LLM Applications 2025](https://genai.owasp.org), which splits into 139 chunks. There are 50 questions, each labelled with the PDF pages that contain the answer.

**Does the search find the right page?** Hit@k is the share of questions where a correct page is in the top k chunks. The app sends the top 6 chunks to the LLM.

| Search | Hit@1 | Hit@3 | Hit@6 |
|---|---|---|---|
| Keyword (BM25) | 74% | 86% | 94% |
| Vector (FAISS) | 72% | 86% | 90% |
| **Hybrid (both, joined with RRF)** | **74%** | **92%** | **98%** |

**Limitations:** this is one document and 50 questions, so one question is worth 2 points. A hit means a chunk from the right page was found, not that the final answer was correct.

- `python eval_retrieval.py` tests the search (no API key needed)
- `python run_eval.py` tests the final answers, plus 5 questions that are not in the document (needs a Groq key)
- `pytest` runs the unit tests (`pip install pytest`)

## What I Learned
- Designing an end-to-end RAG pipeline from scratch — document ingestion, chunking strategy, embedding generation, and retrieval
- Working with vector databases (FAISS) and understanding similarity search at scale
- Building a fallback-resilient system — generative answers via a free LLM API, with a 100% local extractive method as a safety net if the API fails
- Deploying a full-stack ML application end-to-end, from local development to live cloud hosting, including managing API secrets securely
- UI/UX design for AI products using Streamlit, including mode toggles for flexible answer generation

## Future Improvements
- Support for tables, images, and multi-document cross-referencing
- User authentication with per-user document libraries
- Caching frequent queries to reduce API calls further

## Credits
Test document: *OWASP Top 10 for LLM Applications 2025* by the OWASP Foundation, unchanged, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
