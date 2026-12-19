# Domain-Specific Question Answering using RAG
Retrieval-Augmented Generation over Indian public-law documents,
with systematic evaluation of chunking, embedding and retrieval choices.

## Status
- [✔️] Day 1: Data collection and cleaning
- [✔️] Day 2: Baseline RAG pipeline
- [✔️] Day 3: Evaluation set
- [✔️] Day 4: Experiments
- [ ] Day 5: Improvement and error analysis
- [ ] Day 6: Demo app
- [ ] Day 7: Report

## Data
| Document | Pages | Characters |
|---|---|---|
| Consumer Protection Act, 2019 | 42 | 136,171 |
| Information Technology Act, 2000 | 44 | 133,925 |
| Right to Information Act, 2005 | 25 | 69,424 |

Source: India Code (indiacode.nic.in). Text extracted with PyMuPDF; headers,
footers and page numbers removed; page numbers kept for source citation.

## Data Notes
- Fixed a cleaning bug where line-break hyphen removal turned "sub-section" into "subsection".
- Known limitations: tables (e.g. IT Act First Schedule) are flattened; footnotes stay inline.

## LLM
Groq-hosted `openai/gpt-oss-120b` (OpenAI-compatible API), temperature 0.
The API key is read from environment variables and is never stored in the repo.

## Evaluation
40 questions (25 simple, 10 multi-part, 5 unanswerable) written from the three Acts, each with
the correct answer, section and page (`eval/questions.csv`). Answers were drafted with AI
assistance from the Acts' text and then reviewed against the source by the author;
numbers in every answer are also checked automatically against the cited section.

Retrieval is scored on the 35 answerable questions: any@k = at least one correct section in
the top k results.

| Chunk size | Embedding model | any@1 | any@5 | any@10 | MRR |
|---|---|---|---|---|---|
| 150 words | MiniLM-L6 | 0.63 | 1.00 | 1.00 | 0.78 |
| 600 words | bge-small | 0.60 | 0.94 | 0.97 | 0.74 |
| 300 words (baseline) | bge-small | 0.60 | 0.91 | 0.97 | 0.73 |
| 300 words | MiniLM-L6 | 0.54 | 0.89 | 0.94 | 0.69 |
| 150 words | bge-small | 0.57 | 0.86 | 1.00 | 0.71 |
| 600 words | MiniLM-L6 | 0.51 | 0.83 | 0.91 | 0.66 |

Notes: with 35 questions, one question is about 3 percentage points. The lead of the best
configuration over the baseline comes from three questions (Q02, Q25, Q37). Picking the best of
six configurations on the same questions makes it look slightly better than it really is.

### Why MiniLM degrades with chunk size
MiniLM-L6 reads at most 256 tokens; bge-small reads 512. At 300 words, 42% of MiniLM's chunks
exceed its limit (average 129 tokens ignored), against 2% for bge. At 150 words only 5% of
MiniLM chunks exceed it. MiniLM's score falls as chunks grow (any@5: 1.00 → 0.89 → 0.83),
consistent with its truncation, while bge, which has room for longer chunks, improves
(0.86 → 0.91 → 0.94). Chunk size also changes section boundaries, so truncation is a likely
but not proven explanation.

## Demo
Run the app with `streamlit run src/app.py`. It needs the LLM environment variables
(provider, URL, model and API key), or you can tick "Show sources only" to see retrieval
without the language model.

![Answer with its source passage](docs/demo1.png)
*A correct answer with the source section and page. It omits the exception in s.69(2)
(late complaints can be accepted for sufficient cause), which is visible in the source.*

![Refusal for a question the Acts do not cover](docs/demo2.png)
*A question outside the three Acts is refused instead of answered.*

![A known weak case](docs/demo3.png)
*Multi-part questions are the weakest case; here the search missed a needed section.*