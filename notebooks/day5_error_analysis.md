# Error analysis: baseline retrieval (bge-small, 300-word chunks, k = 5)

## Method
`python src/show_failures.py --worst 8` lists the 8 worst-ranked answerable questions with
the top 5 retrieved chunks. The causes below are my reading of the chunks; they are
hypotheses, not tested explanations.

## Overall baseline (35 answerable questions)
any@1 0.60, any@5 0.91, any@10 0.97, all@5 0.83, MRR 0.73.
Hardest group: RTI questions (any@1 0.30, all@5 0.50). Multi-part questions: any@5 0.90 but all@5 0.60.

## The eight worst questions
| Q | Correct section(s) | What came back | Likely cause |
|---|---|---|---|
| Q25 Request sent to the wrong authority | RTI s.6 (not in top 5) | RTI s.7, then IT Act s.69A, s.25, s.69, s.68 | Cross-Act confusion ("authority", "directions"); the relevant rule is one sub-section, 6(3), inside a long section |
| Q37 E-commerce platform (two parts) | CPA s.38 and IT s.79 (neither in top 5) | CPA s.83-s.87 (product liability) | Compound question pulls one topic; "platform" does not match "intermediary" or "electronic service provider" |
| Q02 Days for a PIO to respond | RTI s.7 (not in top 5; ranked 7th) | RTI s.5, s.11, s.18, s.26, s.5 | "Public Information Officer" appears in many sections, so the time-limit idea is diluted |
| Q21 Orders if a product is defective | CPA s.39 (rank 5) | CPA s.64, s.50, s.40, s.81 | Surface word overlap ("order", "defects") with a different meaning; near-tie |
| Q27 Intelligence agencies and RTI | RTI s.24 (rank 5) | IT s.70B (two chunks), RTI s.18, IT s.69 | Cross-Act confusion ("agency"); one section fills two slots |
| Q24 Do I have to give a reason | RTI s.6 (rank 4) | RTI s.24, s.7, s.25 | The key sentence is 6(2), inside a long section; near-tie |
| Q20 State Commission limit | CPA s.47 (ranks 3 and 5) | CPA s.50, s.49, s.47, s.42 | Neighbouring sections about "State Commission"; the rank-3 chunk of s.47 does not contain the amounts |
| Q28 RTI rejection and appeal (two parts) | RTI s.7 and s.19 (s.7 missing) | IT s.62, s.57, RTI s.19 (two chunks), CPA s.24 | Compound question; "appeal" dominates and every Act has an appeal section |

## Patterns
1. Scores in the top 5 differ by only about 0.02-0.04, so the ranking is fragile (near-ties).
2. Five of the eight questions name the Act ("RTI"), yet cross-Act results still appear
   (Q25, Q27, Q28). Note: I wrote many of these questions myself and they name the Act;
   real users may not, so fixing this could look better on this set than in practice.
3. Compound questions retrieve one topic cluster (Q28, Q37).
4. Section-level scoring can credit the wrong chunk of the right section (Q20).
5. Chunking limitation: schedules and appendices after the last section (the RTI Second
   Schedule, IT Act schedules) are merged into the final section's chunks, so the list of exempt
   agencies sits under the title "Repeal" (s.31). A likely contributor to Q27.
6. Several sections occupy two of the five slots (Q27: s.70B twice), which wastes slots.

## Limitations of the evaluation
- any@k checks the section, not whether the retrieved chunk contains the answer.
- 35 answerable questions: one question is about 3 percentage points.
- Selecting the best of six configurations on the same questions overstates its performance.
- Questions were drafted with AI assistance from the Acts' text and reviewed by the author.

## Candidate improvements (ranked by the evidence above)
1. Re-ranker (cross-encoder reorders the top 20): targets near-ties (Q02, Q20, Q21, Q24, Q27).
2. Act routing (favour the Act named in the question): targets cross-Act confusion (Q25, Q27, Q28).
3. Query splitting: targets compound questions (Q28, Q37); needs an LLM call.
4. Hybrid keyword search: lower priority, since few failures are missing-keyword problems.
5. Separate chunks for schedules (future work).

## Results of the improvement
[FILL IN after the re-ranker run: before and after any@1, any@5, all@5, MRR, and which questions changed]