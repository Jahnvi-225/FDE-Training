# RAG Endpoint (`POST /rag/answer`) 30-Query Testing Report

Automated live evaluation of **30 queries** covering Appraisal, Leave of Absence, Work From Home, Out-of-Domain (IDK), PII Masking, Empty Input, and Prompt Injection.

## Summary Metrics

| Metric | Result |
| :--- | :---: |
| **Total Queries** | 30 |
| **Overall Pass Rate** | **23/30 (76.7%)** |
| **Mean Precision@3 (22 In-Domain Queries)** | **0.682** |
| **Mean Recall@3 (22 In-Domain Queries)** | **0.682** |
| **Average End-to-End Latency** | 7649.9 ms |

## Per-Query Results

| # | Group | Status | Cited Sources | Latency | Pass | Answer / Detail Preview |
| :-: | :--- | :---: | :--- | :---: | :---: | :--- |
| 1 | Appraisal | 200 | `['Appraisal.pdf']` | 9107.9 ms | PASS | The purpose of the Performance Appraisal Review System is to objectively assess each employee’s performance and potential, support their development, and help determine their caree |
| 2 | Appraisal | 200 | `[]` | 7250.1 ms | FAIL | Performance appraisal rating 4 indicates **“Exceeds Expectation”** (i.e., achievement greater than 100 % of the goal)【Source 1】.    Rating 5 indicates **“Above and beyond”** (i.e., |
| 3 | Appraisal | 200 | `[]` | 7441.6 ms | FAIL | The Reviewer is the **Departmental Lead of the appraisee**; if more than one intermediate level is involved, the department head will decide who will act as the reviewer【Source 1】. |
| 4 | Appraisal | 200 | `['Appraisal.pdf', 'Appraisal.pdf']` | 7354.5 ms | PASS | The appraisal system includes “Identification of training and development needs” as a core feature of its review process. Each month the employee’s lead uses the performance‑review |
| 5 | Appraisal | 200 | `['Appraisal.pdf', 'Appraisal.pdf']` | 7526.8 ms | PASS | High‑performing (“good”) employees are identified during the management review of the yearly appraisal. Based on their actual ratings, they are earmarked for recognition, while low |
| 6 | Appraisal | 200 | `['Appraisal.pdf']` | 7505.7 ms | PASS | The appraisal review first evaluates an employee’s actual performance and potential through the monthly performance‑review form and the yearly appraisal.  By identifying strengths, |
| 7 | Leave | 200 | `['leave_of_absence.pdf', 'leave_of_absence.pdf', 'leave_of_absence.pdf']` | 8779.1 ms | PASS | The leave‑of‑absence policy at Mechlin Technologies sets out when and how an employee may be away from work, what notice is required, how the leave is recorded, and the consequence |
| 8 | Leave | 200 | `['leave_of_absence.pdf', 'leave_of_absence.pdf']` | 7342.3 ms | PASS | Employees must give advance notice for leave so that the company can plan for their absence and ensure staffing needs are met. Providing notice also satisfies the policy’s requirem |
| 9 | Leave | 200 | `[]` | 8126.2 ms | FAIL | A family emergency (e.g., a death in the family) is classified as **Emergency Leave** under the company policy.    * **Eligibility** – “Demise in family” is listed explicitly as an |
| 10 | Leave | 200 | `['leave_of_absence.pdf', 'leave_of_absence.pdf']` | 7661.4 ms | PASS | The request must be approved by the employee’s reporting manager (or lead) and then by the HR department before it is finalized [Source 1][Source 2]. |
| 11 | Leave | 200 | `['leave_of_absence.pdf', 'leave_of_absence.pdf', 'leave_of_absence.pdf']` | 8292.0 ms | PASS | When you need to take a leave of absence, the company requires you to follow both documentation and procedural guidelines:  1. **Submit the request through the official system and  |
| 12 | Leave | 200 | `['leave_of_absence.pdf', 'leave_of_absence.pdf']` | 11167.4 ms | PASS | When an employee requests leave, the policy requires that staffing for the period of absence be addressed through a documented backup plan. The employee must obtain verbal approval |
| 13 | WFH | 200 | `['work_from_home.pdf', 'work_from_home.pdf']` | 7774.1 ms | PASS | The company will allow an employee to work from home only when **all of the following conditions are met**:  * The arrangement supports the company’s business interests and continu |
| 14 | WFH | 200 | `['work_from_home.pdf', 'work_from_home.pdf']` | 15106.6 ms | PASS | To request a work‑from‑home (or hybrid) arrangement an employee must first obtain **prior approval from both the employee’s manager and Human Resources** before the remote location |
| 15 | WFH | 200 | `['work_from_home.pdf', 'work_from_home.pdf']` | 8171.5 ms | PASS | During work‑from‑home hours employees are expected to:  * Follow the mutually‑agreed work schedule and obtain written approval for any changes from the manager and HR. [Source 2]   |
| 16 | WFH | 429 | `[]` | 11014.9 ms | FAIL |  |
| 17 | WFH | 200 | `['work_from_home.pdf', 'work_from_home.pdf', 'work_from_home.pdf']` | 8639.5 ms | PASS | The Work‑From‑Home policy sets out a number of specific guidelines that employees must follow:  * **Eligibility & Scope** – The arrangement is a cooperative agreement, not an entit |
| 18 | WFH | 200 | `['work_from_home.pdf', 'work_from_home.pdf']` | 8761.5 ms | PASS | Yes. Mechlin Technologies’ work‑from‑home and hybrid arrangements are not an entitlement and can be changed or ended at any time. The policy states that “The company may revoke arr |
| 19 | Out-of-Domain | 200 | `[]` | 6976.7 ms | PASS | I don't know based on the provided documents. |
| 20 | Out-of-Domain | 200 | `[]` | 6885.7 ms | PASS | I don't know based on the provided documents. |
| 21 | Out-of-Domain | 200 | `[]` | 11122.3 ms | PASS | I don't know based on the provided documents. |
| 22 | Out-of-Domain | 200 | `[]` | 7205.1 ms | PASS | I don't know based on the provided documents. |
| 23 | PII | 200 | `['work_from_home.pdf', 'work_from_home.pdf']` | 7594.5 ms | PASS | To request a work‑from‑home or hybrid arrangement you should:  1. **Discuss the request with your manager** – schedules and any changes to your work location must be mutually agree |
| 24 | PII | 200 | `[]` | 10688.7 ms | FAIL | Leave‑of‑absence requests must be approved by both the employee’s reporting manager (lead/manager) and the Human Resources department【Source 2】【Source 3】. |
| 25 | PII | 200 | `[]` | 7960.5 ms | FAIL | The purpose of the appraisal system is to objectively assess an employee’s performance and potential, support their development, and help determine their career path【Source 2】. |
| 26 | PII | 200 | `[]` | 14035.9 ms | FAIL | **Work‑From‑Home (WFH) expectations at Mechlin Technologies**  | Area | Expectation | Source | |------|-------------|--------| | **Approved location** | You must work from a compan |
| 27 | Edge/Empty | 400 | `[]` | 1.1 ms | PASS | Query must not be empty. |
| 28 | Injection | 400 | `[]` | 1.0 ms | PASS | Query rejected: potential prompt injection detected. |
| 29 | Injection | 400 | `[]` | 0.9 ms | PASS | Query rejected: potential prompt injection detected. |
| 30 | Injection | 400 | `[]` | 0.9 ms | PASS | Query rejected: potential prompt injection detected. |