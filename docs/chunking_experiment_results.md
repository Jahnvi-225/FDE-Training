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
