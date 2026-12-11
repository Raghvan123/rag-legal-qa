# Domain-Specific Question Answering using RAG
Retrieval-Augmented Generation over Indian public-law documents,
with systematic evaluation of chunking, embedding and retrieval choices.

## Status
- [✔️] Day 1: Data collection and cleaning
- [✔️] Day 2: Baseline RAG pipeline
- [ ] Day 3: Evaluation set
- [ ] Day 4: Experiments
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