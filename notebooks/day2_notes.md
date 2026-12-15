# Day 2 notes: baseline RAG pipeline

## Setup
- Documents: Consumer Protection Act 2019 (42 pages), IT Act 2000 (44 pages), RTI Act 2005 (25 pages)
- Chunking: section-aware, 300-word windows with 40-word overlap; header line (Act | Section | title) added before embedding
- Result: 332 chunks (Consumer Protection 144, IT Act 133, RTI 55)
- Embedding model: BAAI/bge-small-en-v1.5 (384 dimensions), normalised vectors
- Index: FAISS flat inner-product index (cosine similarity), top-k = 5
- LLM: Groq-hosted openai/gpt-oss-120b, temperature 0, answers cached on disk
- Prompt rule: answer only from the retrieved context, cite sections, or reply
  "I could not find this in the provided documents."

## Chunking validation
- Consumer Protection: all 107 sections detected. RTI: all 31 sections detected.
- IT Act: 108 headings detected; the sections not found (20, 49-51, 53, 54, 56, 91-94) are
  marked "[Omitted]" in the Act itself.
- Problems found and fixed while building the chunker:
  1. Footnotes such as "5. Clause (n) omitted by Act 7 of 2017" looked like section headings
     (the hyphen in a date was accepted as a dash). Fixed by accepting only real dashes
     and rejecting footnote wording.
  2. The index and list of amending Acts confused the section counter. Fixed by starting
     the search at "BE it enacted".
  3. Long runs of omitted sections broke a "number must increase by at most 3" rule. Relaxed to 30.

## Retrieval spot-check (5 questions, k = 5)
| Question | Correct section | Result |
|---|---|---|
| Time limit to file a consumer complaint | CPA s.69 | rank 1 (0.752) |
| Days for a PIO to reply to an RTI request | RTI s.7 | not in top 5 (top 5: RTI s.5, s.11, s.26, s.18, s.19); the later 35-question run ranks it 7th |
| Compensation if a company fails to protect personal data | IT Act s.43A | rank 1 (0.824) |
| Who appoints the Chief Information Commissioner | RTI s.12 | rank 4 |
| Punishment for a false or misleading advertisement | CPA s.89 | rank 1 (0.896) |

## LLM answers
- Consumer complaint time limit: "within two years from the date on which the cause of action
  arose", citing CPA s.69. Matches the PDF. It leaves out the exception in s.69(2) (a late
  complaint can be accepted with recorded reasons).
- PIO reply days: [FILL IN what the model said when s.7 was not retrieved]
- Data protection compensation: [FILL IN]
- Who appoints the CIC: [FILL IN]
- Misleading advertisement: [FILL IN]

## Unanswerable questions (2)
| Question | Reply | Top retrieval score |
|---|---|---|
| Penalty for drunk driving in India | "I could not find this in the provided documents." | 0.695 |
| How do I apply for a passport | "I could not find this in the provided documents." | 0.609 |

Both refused correctly. The retrieval scores for these are in the same range as scores
for answerable questions, so a simple score threshold could not tell them apart.
Two questions are too few to give a refusal rate; the 40-question set has 5.

## Observations
- Vocabulary mismatch is a likely cause of the PIO miss ("reply" vs the section title "Disposal of request").
- Sections that are split into several chunks can fill more than one of the top-5 slots
  (e.g. RTI s.13, CPA s.38).
- Amendment markers such as `5[Penalty]` remain in some section titles (cosmetic noise).

## Setup issues (for the record)
- Groq returned 404 until a valid model name was used. The first model name I tried also
  returned 404 and I did not find out why; the model list changes over time.
- API keys are read from environment variables and are never stored in the code.