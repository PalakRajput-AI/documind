# DocuMind: AI Document Q&A Chatbot

Upload a PDF, DOCX or TXT file, ask questions in plain English, and get answers with their sources. If the answer is not in the document, it is told to say so.

**🚀 Live demo:** https://chatbot-docai.streamlit.app

![DocuMind gives an answer with its page number, and says it doesn't know when the answer is not in the document](screenshot.png)

## Results

Hybrid search finds the right page in the top 6 results for **98%** of test questions, up from **92%** with vector search alone.

| Search | Hit@1 | Hit@3 | Hit@6 |
|---|---|---|---|
| Keyword (BM25) | 74% | 88% | 94% |
| Vector (FAISS) | 74% | 88% | 92% |
| **Hybrid (both)** | **76%** | **94%** | **98%** |

Hit@k is the share of questions where a chunk from a correct page is in the top k results. The app sends the top 6 chunks to the LLM.

**Test set:** 50 questions on the 45-page OWASP Top 10 for LLM Applications 2025 (139 chunks), each labelled with the pages that contain the answer.

**Limits of this test:** it covers one document, and one question is worth 2 points. It checks the search, not the final answer.

## Features

- **Hybrid search:** FAISS finds text with a similar meaning, and BM25 finds exact names, codes and numbers
- **Sources:** every answer shows the document chunks it was based on, with page numbers for PDFs
- **Two answer modes:** AI-written answers through Groq, or sentences picked from the document without any API
- **Automatic fallback:** in Auto mode, the app switches to the local method if the API fails
- **Separate sessions:** each visitor's document is kept apart from other visitors' documents

## How It Works

```mermaid
flowchart TD
    A[Upload document] --> B[Split into chunks]
    B --> C[Create embeddings and FAISS index]
    Q[Ask a question] --> D[FAISS: search by meaning]
    Q --> E[BM25: search by keywords]
    C --> D
    B --> E
    D --> F[Join rankings with RRF]
    E --> F
    F --> G[Top 6 chunks]
    G --> H[LLM writes the answer]
```

Reciprocal Rank Fusion (RRF) joins the two searches by rank instead of score, because FAISS distances and BM25 scores are on different scales.

## Tech Stack

| Part | Technology |
|---|---|
| App | Streamlit |
| Embeddings | Sentence-Transformers (all-MiniLM-L6-v2) |
| Vector search | FAISS |
| Keyword search | BM25, written in Python |
| LLM | GPT-OSS 120B through the Groq API |
| Text splitting | LangChain Text Splitters |
| File reading | pypdf, python-docx |
| Testing | pytest |

## Run Locally

```
git clone https://github.com/PalakRajput-AI/documind.git
cd documind
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On Mac or Linux, use `source venv/bin/activate` instead.

Create a `.env` file with your free Groq API key:

```
GROQ_API_KEY=your_key_here
```

Start the app:

```
streamlit run app/main.py
```

## Run the Tests

| Command | What it does |
|---|---|
| `python eval_retrieval.py` | Compares the three searches (no API key needed) |
| `python run_eval.py` | Checks the final answers, including 5 questions that are not in the document |
| `python -m pytest` | Runs the unit tests (first run `pip install pytest`) |

## Project Structure

```
documind/
├── app/main.py              # Streamlit app
├── core/
│   ├── document_loader.py   # Reads PDF, DOCX and TXT files
│   ├── chunker.py           # Splits text into chunks
│   ├── embedder.py          # Creates embeddings
│   ├── vector_store.py      # FAISS index
│   ├── hybrid_search.py     # BM25 and RRF
│   └── rag_pipeline.py      # Connects all the steps
├── tests/                   # Unit tests
├── eval_questions.py        # Test questions with page labels
├── eval_retrieval.py        # Search evaluation
├── run_eval.py              # Answer evaluation
└── owasp_llm_top10_2025.pdf # Test document
```

## What I Learned

- **A high score can hide a weak test.** My first test document had only 3 chunks, so the LLM saw the whole document every time and the search was never tested.
- **Vector search can miss exact names.** For a question about the "Proof Pudding" attack, the right page was 13th with FAISS alone and 2nd with hybrid search.
- **Test labels need checking too.** One question was missing a correct page, and fixing it changed the vector search score from 90% to 92%.

## Limitations

- Scanned PDFs are not supported, because there is no OCR
- Each question is answered on its own, so follow-up questions don't use earlier ones
- Only one document can be used at a time

## Next Steps

- Search again with a reworded question when the first results are weak, using LangGraph
- Test on more documents

## Credits

Test document: *OWASP Top 10 for LLM Applications 2025* by the [OWASP Foundation](https://genai.owasp.org), unchanged, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Author

**Palak Rajput** · [GitHub](https://github.com/PalakRajput-AI) · [LinkedIn](https://www.linkedin.com/in/palak-rajput-ai-pal2005)