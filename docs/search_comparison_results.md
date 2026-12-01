# Keyword (`tsquery`) vs. Semantic (`pgvector`) Search Comparison

Automated benchmark across **10 test queries** comparing PostgreSQL `plainto_tsquery` (`GET /search`) and Gemini + Neon `pgvector` (`POST /search/semantic`).

## Summary Metrics

| Metric | Keyword Search (`tsquery`) | Semantic Search (`pgvector`) |
| :--- | :---: | :---: |
| **Total Queries** | 10 | 10 |
| **Total Hits Returned (limit=3)** | 3 | 30 |
| **Average Latency (ms)** | 2403.1 ms | 6309.1 ms |

## Side-by-Side Comparison

| # | Type | Query | Keyword Hits | Keyword Latency | Semantic Hits | Top Similarity | Semantic Latency |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | Fantasy / Synonyms | I want a story about wizards, spells, and mythical beasts. | 0 | 3469.3 ms | 3 | 0.7261 | 6777.6 ms |
| 2 | Emotional / Mood | Books that feel heartwarming and end on a hopeful note. | 0 | 2320.5 ms | 3 | 0.7199 | 6365.8 ms |
| 3 | Exact Author | Colleen Hoover | 1 | 2310.2 ms | 3 | 0.7211 | 6347.2 ms |
| 4 | Exact Title | Atomic Habits | 1 | 2263.5 ms | 3 | 0.7316 | 6163.0 ms |
| 5 | Paraphrased Career | I feel stuck in my job and want advice on starting over. | 0 | 2221.4 ms | 3 | 0.6667 | 6312.7 ms |
| 6 | Tech / Coding | Beginner-friendly resources to learn software development. | 0 | 2284.9 ms | 3 | 0.6775 | 6165.3 ms |
| 7 | Multi-Concept Finance | How to manage my paycheck, save, and start investing. | 0 | 2314.3 ms | 3 | 0.6552 | 6514.1 ms |
| 8 | Historical Context | WW2 stories based on true events | 0 | 2280.2 ms | 3 | 0.7445 | 6120.8 ms |
| 9 | Typo Tolerance | Books about psycholgy and human behavior | 0 | 2290.9 ms | 3 | 0.7252 | 6181.4 ms |
| 10 | Direct Phrase | fantasy book with magical worlds and dragons | 1 | 2276.1 ms | 3 | 0.7863 | 6143.6 ms |

## Detailed Top Outputs

### 1. Fantasy / Synonyms
- **Query:** `I want a story about wizards, spells, and mythical beasts.`
- **Keyword (`tsquery`):** 0 hits | Latency: **3469.3 ms** | Top Rank: `—`
  - Top Result: No match
- **Semantic (`pgvector`):** 3 hits | Latency: **6777.6 ms** | Top Similarity: `0.7261`
  - Top Result: Can you recommend a fantasy book with magical worlds, dragons, and an exciting adventure?

### 2. Emotional / Mood
- **Query:** `Books that feel heartwarming and end on a hopeful note.`
- **Keyword (`tsquery`):** 0 hits | Latency: **2320.5 ms** | Top Rank: `—`
  - Top Result: No match
- **Semantic (`pgvector`):** 3 hits | Latency: **6365.8 ms** | Top Similarity: `0.7199`
  - Top Result: I enjoy romantic novels with emotional characters and happy endings. What should I read next?

### 3. Exact Author
- **Query:** `Colleen Hoover`
- **Keyword (`tsquery`):** 1 hits | Latency: **2310.2 ms** | Top Rank: `0.0991`
  - Top Result: What are readers saying about the latest novel by Colleen Hoover? I want to know whether it is worth reading.
- **Semantic (`pgvector`):** 3 hits | Latency: **6347.2 ms** | Top Similarity: `0.7211`
  - Top Result: What are readers saying about the latest novel by Colleen Hoover? I want to know whether it is worth reading.

### 4. Exact Title
- **Query:** `Atomic Habits`
- **Keyword (`tsquery`):** 1 hits | Latency: **2263.5 ms** | Top Rank: `0.0991`
  - Top Result: Is Atomic Habits available in paperback, hardcover, or audiobook format?
- **Semantic (`pgvector`):** 3 hits | Latency: **6163.0 ms** | Top Similarity: `0.7316`
  - Top Result: Is Atomic Habits available in paperback, hardcover, or audiobook format?

### 5. Paraphrased Career
- **Query:** `I feel stuck in my job and want advice on starting over.`
- **Keyword (`tsquery`):** 0 hits | Latency: **2221.4 ms** | Top Rank: `—`
  - Top Result: No match
- **Semantic (`pgvector`):** 3 hits | Latency: **6312.7 ms** | Top Similarity: `0.6667`
  - Top Result: Recommend a motivational book for someone going through a career change and looking for a fresh start.

### 6. Tech / Coding
- **Query:** `Beginner-friendly resources to learn software development.`
- **Keyword (`tsquery`):** 0 hits | Latency: **2284.9 ms** | Top Rank: `—`
  - Top Result: No match
- **Semantic (`pgvector`):** 3 hits | Latency: **6165.3 ms** | Top Similarity: `0.6775`
  - Top Result: Which books are best for learning Python programming from scratch, with practical examples and exercises?

### 7. Multi-Concept Finance
- **Query:** `How to manage my paycheck, save, and start investing.`
- **Keyword (`tsquery`):** 0 hits | Latency: **2314.3 ms** | Top Rank: `—`
  - Top Result: No match
- **Semantic (`pgvector`):** 3 hits | Latency: **6514.1 ms** | Top Similarity: `0.6552`
  - Top Result: I am looking for a book about personal finance that explains budgeting, saving money, and investing for beginners.

### 8. Historical Context
- **Query:** `WW2 stories based on true events`
- **Keyword (`tsquery`):** 0 hits | Latency: **2280.2 ms** | Top Rank: `—`
  - Top Result: No match
- **Semantic (`pgvector`):** 3 hits | Latency: **6120.8 ms** | Top Similarity: `0.7445`
  - Top Result: I am searching for historical fiction set during World War II, preferably based on real events.

### 9. Typo Tolerance
- **Query:** `Books about psycholgy and human behavior`
- **Keyword (`tsquery`):** 0 hits | Latency: **2290.9 ms** | Top Rank: `—`
  - Top Result: No match
- **Semantic (`pgvector`):** 3 hits | Latency: **6181.4 ms** | Top Similarity: `0.7252`
  - Top Result: I want to buy a gift for someone who loves psychology, philosophy, and understanding human behavior.

### 10. Direct Phrase
- **Query:** `fantasy book with magical worlds and dragons`
- **Keyword (`tsquery`):** 1 hits | Latency: **2276.1 ms** | Top Rank: `0.6981`
  - Top Result: Can you recommend a fantasy book with magical worlds, dragons, and an exciting adventure?
- **Semantic (`pgvector`):** 3 hits | Latency: **6143.6 ms** | Top Similarity: `0.7863`
  - Top Result: Can you recommend a fantasy book with magical worlds, dragons, and an exciting adventure?
