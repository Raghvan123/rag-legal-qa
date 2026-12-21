## Table 1. Retrieval results on the 35 answerable questions

| Run (tag) | Model | any@1 | any@3 | any@5 | any@10 | all@5 | MRR |
|---|---|---|---|---|---|---|---|
| s150_minilm_rerank | all-MiniLM-L6-v2 + re-ranker | 0.829 | 0.971 | 1.000 | 1.000 | 0.886 | 0.898 |
| s600_bge_rerank | bge-small-en-v1.5 + re-ranker | 0.771 | 0.971 | 1.000 | 1.000 | 0.943 | 0.863 |
| baseline_rerank | bge-small-en-v1.5 + re-ranker | 0.771 | 0.971 | 1.000 | 1.000 | 0.857 | 0.853 |
| baseline_rerank10 | bge-small-en-v1.5 + re-ranker | 0.771 | 0.971 | 0.971 | 0.971 | 0.886 | 0.852 |
| baseline_rerank30 | bge-small-en-v1.5 + re-ranker | 0.771 | 0.971 | 0.971 | 1.000 | 0.857 | 0.852 |
| s150_minilm | all-MiniLM-L6-v2 | 0.629 | 0.914 | 1.000 | 1.000 | 0.857 | 0.782 |
| s600_bge | bge-small-en-v1.5 | 0.600 | 0.829 | 0.943 | 0.971 | 0.857 | 0.737 |
| baseline | bge-small-en-v1.5 | 0.600 | 0.829 | 0.914 | 0.971 | 0.829 | 0.726 |
| s150_bge | bge-small-en-v1.5 | 0.571 | 0.829 | 0.857 | 1.000 | 0.771 | 0.710 |
| s300_minilm | all-MiniLM-L6-v2 | 0.543 | 0.800 | 0.886 | 0.943 | 0.771 | 0.688 |
| s600_minilm | all-MiniLM-L6-v2 | 0.514 | 0.771 | 0.829 | 0.914 | 0.714 | 0.663 |

any@k: a correct section is among the top k. all@5: every needed section is in the top 5. MRR: mean reciprocal rank of the first correct section. One question is about 0.029.

## Table 2. End-to-end answer quality (run 'final')

| Group | n | correct | partial | wrong | refused |
|---|---|---|---|---|---|
| simple | 25 | 25 | 0 | 0 | 0 |
| multi-part | 10 | 4 | 3 | 2 | 1 |
| all answerable | 35 | 29 | 3 | 2 | 1 |

Unanswerable questions: 5; refused correctly 5, invented an answer 0.

## Table 3. Did search supply every needed section?

| All needed sections retrieved | questions | answered correctly |
|---|---|---|
| yes | 30 | 29 |
| no | 5 | 0 |

## Table 4. Answers that were not fully correct

| Id | Type | Score | All sections retrieved | Scorer's comment |
|---|---|---|---|---|
| Q28 | multi | wrong | False | says 40 days (s.11(3), third-party rule); s.7 gives 30 days; s.7 not retrieved |
| Q29 | multi | partial | True | penalty correct; omits s.19(8) powers (compliance steps, compensation) |
| Q30 | multi | refused | False | refused the whole two-part question; s.12 and s.14 not both retrieved |
| Q31 | multi | partial | False | State and National Commission correct; cites s.52 instead of s.51; omits 30-day appeal deadline and 50% deposit; s.51 not retrieved |
| Q32 | multi | wrong | False | says no time limit to admit; s.36(2) gives 21 days; s.36 not retrieved |
| Q37 | multi | partial | False | invented "Amendment Act" title; cites s.65 instead of s.38(4) |
