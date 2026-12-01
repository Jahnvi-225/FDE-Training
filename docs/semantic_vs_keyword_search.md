# Semantic Search vs. Keyword Search Comparison

A side-by-side comparison of **Keyword Search** (`GET /search?keyword=...`) and **Semantic Search** (`POST /search/semantic`) using 10 test queries against `SAMPLE_DOCUMENTS`.

---

## 10 Comparison Queries

| # | Query / Concept to Test | `GET /search?keyword=...` | `POST /search/semantic` (`{"query": ...}`) | Expected Winner & Why |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Synonyms (No Exact Words)** | `keyword=wizards` → **0 hits** | `"I want a story about wizards, spells, and mythical beasts."` | **Semantic** — Matches *fantasy / magical worlds / dragons* without needing the word `"wizards"`. |
| **2** | **Emotional / Mood Intent** | `keyword=uplifting` → **0 hits** | `"Books that feel heartwarming and end on a hopeful note."` | **Semantic** — Matches *romantic novels with emotional characters and happy endings*. |
| **3** | **Exact Author Name** | `keyword=Colleen Hoover` → **1 exact hit** | `"Books by Colleen Hoover"` | **Keyword** — Instantaneous, 0-cost exact string match with zero API latency. |
| **4** | **Exact Book Title** | `keyword=Atomic Habits` → **1 exact hit** | `"Atomic Habits availability"` | **Keyword** — Exact title lookup is faster and deterministic. |
| **5** | **Paraphrased Problem** | `keyword=career` → **1 hit** | `"I feel stuck in my job and want advice on starting over."` | **Semantic** — Understands *career change / fresh start* conceptually. |
| **6** | **Coding / Tech Concept** | `keyword=coding` → **0 hits** | `"Beginner-friendly resources to learn software development."` | **Semantic** — Matches *Python programming from scratch* even though `"coding"` isn't in the text. |
| **7** | **Exact Metadata Tag** | `keyword=mobile_app` → **all mobile_app docs** | `"mobile_app"` | **Keyword** — Exact metadata field matching is deterministic. |
| **8** | **Multi-Concept Query** | `keyword=money investing` → **0 hits** (exact phrase missing) | `"How to manage my paycheck, save, and start investing."` | **Semantic** — Matches *personal finance, budgeting, saving money, and investing*. |
| **9** | **Historical Context** | `keyword=WW2` → **0 hits** | `"WW2 stories based on true events"` | **Semantic** — Connects `"WW2"` to `"World War II"`. |
| **10** | **Typo / Loose Phrasing** | `keyword=psycholgy` → **0 hits** | `"Books about psycholgy and human behavior"` | **Semantic** — Embeddings tolerate minor typos and still match *psychology, philosophy, and human behavior*. |

---

## Summary Takeaway

- **Keyword Search (`GET /search`)** wins on **exact names, titles, IDs, and metadata tags** (instant, free, deterministic).
- **Semantic Search (`POST /search/semantic`)** wins on **meaning, synonyms, paraphrasing, multi-word intent, and typos**.
