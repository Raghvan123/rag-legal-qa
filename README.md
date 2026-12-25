# Domain-Specific Question Answering over Indian Law (RAG)

A retrieval-augmented generation (RAG) system that answers questions about three Indian Acts
and shows the section and page behind each answer. It is a student project and not legal advice.

**Acts covered:** Consumer Protection Act 2019, Information Technology Act 2000, Right to Information Act 2005.

## Status
- [x] Data collection and cleaning
- [x] Baseline RAG pipeline
- [x] Evaluation set (40 questions)
- [x] Experiments (11 retrieval configurations)
- [x] Error analysis and improvement (cross-encoder re-ranker)
- [x] Demo app
- [x] Report

## How it works
1. **Extraction:** PDF text is extracted page by page with PyMuPDF; headers, footers and page numbers are removed and page numbers are kept.
2. **Chunking:** each Act is split at section headings (so a chunk never mixes two provisions), then into 300-word windows with 40-word overlap: 332 chunks, each tagged with Act, section, title and page.
3. **Embedding and index:** chunks are embedded with `BAAI/bge-small-en-v1.5` and stored in a FAISS inner-product index.
4. **Retrieval and re-ranking:** the 20 nearest chunks are re-ordered by the cross-encoder `cross-encoder/ms-marco-MiniLM-L-6-v2`; the top 5 are kept.
5. **Answer:** `openai/gpt-oss-120b` (via the Groq API, temperature 0) answers only from those passages and cites sections, or replies "I could not find this in the provided documents."

## Tools and models
| Task | Tool / model |
|---|---|
| PDF extraction | PyMuPDF |
| Embeddings | sentence-transformers: bge-small-en-v1.5 (main), all-MiniLM-L6-v2 (comparison) |
| Vector search | faiss-cpu, numpy |
| Re-ranking | sentence-transformers CrossEncoder: ms-marco-MiniLM-L-6-v2 |
| Answer generation | Groq API (OpenAI-compatible), openai/gpt-oss-120b |
| Demo | Streamlit |
| Evaluation | custom scripts in `src/` |

## Evaluation
40 questions in `eval/questions.csv`: 25 simple, 10 multi-part, 5 out of scope. Each has a reference answer, Act, section and page.
Questions Q09-Q40 were drafted with AI assistance from the Acts' text and reviewed by the author; sections, pages and numbers are also checked automatically (`validate_questions.py`, `check_numbers.py`).

### Retrieval (35 answerable questions)
any@k: a correct section is in the top k. all@5: every needed section is in the top 5.

| Configuration | any@1 | any@5 | all@5 | MRR |
|---|---|---|---|---|
| MiniLM, 150 words + re-ranker | 0.829 | 1.000 | 0.886 | 0.898 |
| bge, 600 words + re-ranker | 0.771 | 1.000 | 0.943 | 0.863 |
| bge, 300 words + re-ranker | 0.771 | 1.000 | 0.857 | 0.853 |
| MiniLM, 150 words | 0.629 | 1.000 | 0.857 | 0.782 |
| bge, 300 words (baseline) | 0.600 | 0.914 | 0.829 | 0.726 |
| MiniLM, 600 words | 0.514 | 0.829 | 0.714 | 0.663 |

Full table: `eval/report_tables_final.md` and `eval/summary.csv`.

MiniLM reads at most 256 tokens; at 300 words 42% of its chunks are truncated (2% for bge, which reads 512). This is consistent with MiniLM's drop as chunks grow, though chunk size also moves section boundaries.

### End-to-end (re-ranked bge, 300 words, top 5)
| Group | n | Correct | Partial | Wrong | Refused |
|---|---|---|---|---|---|
| Simple | 25 | 25 | 0 | 0 | 0 |
| Multi-part | 10 | 4 | 3 | 2 | 1 |
| All answerable | 35 | 29 | 3 | 2 | 1 |

All 5 out-of-scope questions were refused. When search supplied every needed section, 29 of 30 answers were correct; when it missed one, 0 of 5 were.
An exploratory rerun of the multi-part questions with bge at 600 words gave 8 correct, 2 partial (n = 10; suggestive only).

**Caveats:** 35 questions (one question is about 3 points); one scorer; the best of eleven configurations was chosen on the same questions, which overstates it; scoring was revised once after a lenient first pass.

## Demo
```
streamlit run src/app.py
```
![Answer with its source passage](docs/demo1.png)
*Correct answer with source and page. It omits the exception in s.69(2), visible in the source.*

![Refusal for an out-of-scope question](docs/demo2.png)

![Known weak case: multi-part question](docs/demo3.png)

## How to run
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src/extract.py
python src/build_index.py
```
The LLM settings are read from environment variables (never stored in the repo):
```
$env:LLM_PROVIDER = "openai"
$env:LLM_URL = "https://api.groq.com/openai/v1/chat/completions"
$env:LLM_MODEL = "openai/gpt-oss-120b"
$env:LLM_API_KEY = "your-key"
```
Without a key, tick "Show sources only" in the app. Evaluate with `python src/eval_retrieval.py --rerank --tag name` and `python src/run_e2e.py --rerank --tag name`.

## Limitations
Three Acts only; small evaluation set; multi-part questions are the weakest case; tables, footnotes and schedules are handled imperfectly; the re-ranker was trained on web text, not law; answers can be incomplete.

## Repository layout
`src/` code · `eval/` questions, scores and tables · `notebooks/` notes and error analysis · `docs/` screenshots · `data/raw` and `data/processed` the Acts.

## AI assistance
Parts of the code and the first drafts of evaluation questions Q09-Q40 were produced with an AI assistant (Claude, Anthropic); all were reviewed and run by the author.