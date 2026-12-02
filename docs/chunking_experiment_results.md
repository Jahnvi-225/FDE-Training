# Policy Chunking Experiment Results (Keyword vs. Semantic Search)

Compares 5 policy queries across chunking configurations (`chunk_size`, `chunk_overlap`) on `Policy/` PDFs stored in Neon PostgreSQL.

## Config: `chunk_size=300`, `chunk_overlap=50` (33 chunks)

| # | Type | Query | KW Hits | KW Source | KW Latency | Sem Hits | Top Sim | Sem Source | Sem Latency |
| :-: | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: |
| 1 | Appraisal Eligibility | Who is eligible for the annual performance appraisal and review cycle? | 0 | — | 2217.2 ms | 3 | 0.7249 | Appraisal.pdf | 6030.5 ms |
| 2 | Leave of Absence | How many days of paid leave or leave of absence are employees entitled to? | 0 | — | 2234.7 ms | 3 | 0.7056 | leave_of_absence.pdf | 6322.8 ms |
| 3 | WFH Approval | What is the process to request and get approval for work from home? | 0 | — | 2272.7 ms | 3 | 0.7235 | work_from_home.pdf | 6158.3 ms |
| 4 | Appraisal Rating | How are performance ratings or appraisal scores evaluated? | 0 | — | 2190.1 ms | 3 | 0.7334 | Appraisal.pdf | 6245.3 ms |
| 5 | Remote Work Equipment | What are the expectations and guidelines during work from home hours? | 0 | — | 2161.1 ms | 3 | 0.7547 | work_from_home.pdf | 6575.8 ms |

## Config: `chunk_size=500`, `chunk_overlap=75` (19 chunks)

| # | Type | Query | KW Hits | KW Source | KW Latency | Sem Hits | Top Sim | Sem Source | Sem Latency |
| :-: | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: |
| 1 | Appraisal Eligibility | Who is eligible for the annual performance appraisal and review cycle? | 0 | — | 2238.9 ms | 3 | 0.7271 | Appraisal.pdf | 6171.9 ms |
| 2 | Leave of Absence | How many days of paid leave or leave of absence are employees entitled to? | 0 | — | 2219.0 ms | 3 | 0.7037 | leave_of_absence.pdf | 6044.0 ms |
| 3 | WFH Approval | What is the process to request and get approval for work from home? | 0 | — | 2280.2 ms | 3 | 0.7236 | work_from_home.pdf | 6240.9 ms |
| 4 | Appraisal Rating | How are performance ratings or appraisal scores evaluated? | 0 | — | 2310.6 ms | 3 | 0.7140 | Appraisal.pdf | 6373.6 ms |
| 5 | Remote Work Equipment | What are the expectations and guidelines during work from home hours? | 0 | — | 2210.1 ms | 3 | 0.7557 | work_from_home.pdf | 6090.4 ms |

## Config: `chunk_size=800`, `chunk_overlap=100` (12 chunks)

| # | Type | Query | KW Hits | KW Source | KW Latency | Sem Hits | Top Sim | Sem Source | Sem Latency |
| :-: | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: |
| 1 | Appraisal Eligibility | Who is eligible for the annual performance appraisal and review cycle? | 0 | — | 2271.6 ms | 3 | 0.7217 | Appraisal.pdf | 6351.1 ms |
| 2 | Leave of Absence | How many days of paid leave or leave of absence are employees entitled to? | 0 | — | 2266.8 ms | 3 | 0.7040 | leave_of_absence.pdf | 6499.4 ms |
| 3 | WFH Approval | What is the process to request and get approval for work from home? | 1 | work_from_home.pdf | 2297.2 ms | 3 | 0.7259 | work_from_home.pdf | 6143.5 ms |
| 4 | Appraisal Rating | How are performance ratings or appraisal scores evaluated? | 0 | — | 2245.8 ms | 3 | 0.7025 | Appraisal.pdf | 6115.6 ms |
| 5 | Remote Work Equipment | What are the expectations and guidelines during work from home hours? | 0 | — | 2258.4 ms | 3 | 0.7485 | work_from_home.pdf | 5998.6 ms |

## Analysis & Recommendation

**Caveat:** this experiment does not measure true accuracy/recall/precision — there is no ground-truth answer set. It only logs retrieval hits, top similarity, and latency. "Recall" below is inferred from whether the correct source document was retrieved.

### Key findings

1. **Keyword search is effectively non-functional in this setup.**
   - 14 of 15 queries returned **0 keyword hits**; the only hit was a single match at `chunk_size=800` (query 3, WFH).
   - ~2.2s latency for zero results — likely a tokenization/normalization mismatch between query and chunk text.

2. **Semantic search works consistently.**
   - All 15 queries returned **3 hits** with the correct source document every time (`Appraisal.pdf`, `leave_of_absence.pdf`, `work_from_home.pdf`).
   - Top similarity scores are strong and stable: **0.70–0.76**.
   - Latency is higher (~6.1–6.6s vs ~2.2s) but is dominated by embedding generation, not chunk size.

### Chunk config comparison (semantic only)

| Config | Chunks | Avg top sim | Avg latency | Correct source rate |
| --- | --- | --- | --- | --- |
| 300/50 | 33 | ~0.728 | ~6.3s | 100% |
| 500/75 | 19 | ~0.725 | ~6.2s | 100% |
| 800/100 | 12 | ~0.720 | ~6.2s | 100% |

Smaller chunks (300/50) yield slightly higher similarity scores (~0.3–0.4 points) because each chunk is more focused — less noise per chunk. Larger chunks lose a little ranking precision but remain correct. Latency is essentially unchanged across configs.

### Verdict

- **Search method:** Semantic search wins decisively — keyword search has near-zero recall on this corpus. Fix or drop the keyword path (likely a tokenization/normalization issue).
- **Chunk config:** **`chunk_size=300, overlap=50` is recommended** — highest similarity scores, same recall, negligible latency cost. If token budget for the downstream LLM matters, `500/75` is a reasonable compromise with only ~0.3 similarity loss.
- **Caveat:** with only 5 queries and no answer-level eval (verifying the retrieved chunks actually contain the answer, or LLM-as-judge on generated answers), true precision/recall cannot be claimed. Add queries with verifiable answers for a rigorous eval.
