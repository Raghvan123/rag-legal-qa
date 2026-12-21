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

## Table 2. End-to-end answer quality (run 's600_multi')

| Group | n | correct | partial | wrong | refused |
|---|---|---|---|---|---|
| simple | 0 | 0 | 0 | 0 | 0 |
| multi-part | 10 | 8 | 2 | 0 | 0 |
| all answerable | 10 | 8 | 2 | 0 | 0 |

Unanswerable questions: 0; refused correctly 0, invented an answer 0.

## Table 3. Did search supply every needed section?

| All needed sections retrieved | questions | answered correctly |
|---|---|---|
| yes | 8 | 8 |
| no | 2 | 0 |

## Table 4. Answers that were not fully correct

| Id | Type | Score | All sections retrieved | Scorer's comment |
|---|---|---|---|---|
| Q31 | multi | partial | False | State and National Commission correct; cites s.58 instead of s.51; omits 30-day appeal deadline and 50% deposit; s.51 not retrieved |
| Q37 | multi | partial | False | conclusions correct; first part rests on s.65 (service of notice) instead of s.38(4); invented 'Consumer Protection (Amendment) Act 2019' title; s.38 not retrieved |
