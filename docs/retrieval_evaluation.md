# MedRAG Retrieval Evaluation Report

## 1. Overview

This document records the initial manual retrieval evaluation of MedRAG, a clinical Retrieval-Augmented Generation (RAG) system.

The evaluation checks whether the system retrieves relevant clinical guideline pages and PubMed research papers for user questions.

- **Evaluation type:** Manual relevance assessment
- **Retrieval method:** Vector similarity search
- **Default retrieval configuration:** Top 5 chunks
- **Embedding model:** BAAI/bge-small-en-v1.5
- **Vector database:** Qdrant

## 2. Evaluation Questions and Results

### Test 1: WHO Hypertension Guideline

**Question:** According to the WHO Hypertension Guideline 2021, what is the recommended target blood pressure for adults receiving treatment?

**Expected information:**
- Target BP below 140/90 mmHg for patients without comorbidities.
- Target systolic BP below 130 mmHg for patients with known cardiovascular disease or high-risk conditions.

**Retrieved PDF pages:** 28, 13, 11, 9, 10

**Manual relevance labels:** 1, 0, 1, 0, 1

- 1 = Relevant
- 0 = Not relevant

**Precision@5:** 3/5 = 60%

**MRR:** 1.0 (provisional; first relevant page appears at rank 1).

**Observation:** The first retrieved page contained the exact target blood pressure recommendation. Some other retrieved pages did not contain the specific target values.

### Test 2: Blood Pressure Index and Cognition

**Question:** What relationship between blood pressure index and cognition was reported in older adults?

**Retrieved sources:**
- PMID 32835518 — Relationship between blood pressure index and cognition in older adults.
- WHO Hypertension Guideline PDF — Page 59 (not relevant to this question).

**Manual relevance labels:** 1, 0

**Distinct-source precision:** 1/2 = 50%

**Observation:** The generated answer correctly described the association between higher blood pressure index and poorer cognitive performance.

### Test 3: Perioperative Arterial Pressure Management

**Question:** What recommendations were made for perioperative arterial pressure management?

**Retrieved source:**
- PMID 38839472 — POQI international consensus statement on perioperative arterial pressure management.

**Relevance:** Relevant

**Distinct-source precision:** 1/1 = 100%

**Observation:** The generated answer covered intraoperative MAP targets, hypotension management, monitoring and postoperative hypotension.

### Test 4: Pediatric Hypertension

**Question:** What are the recommendations for managing high blood pressure in children and adolescents?

**Retrieved source:**
- PMID 32170711 — How to Apply European and American Guidelines on High Blood Pressure in Children and Adolescents.

**Relevance:** Topically relevant

**Distinct-source precision:** 1/1 = 100%

**Observation:** The available abstract discussed pediatric hypertension definitions and reference values but did not provide specific treatment recommendations. The model acknowledged that the retrieved information was insufficient to answer the question fully.

### Test 5: FINNCARE Study

**Question:** What association between blood pressure, arterial stiffness, and cardiovascular risk was observed in children following preeclampsia?

**Retrieved sources:**
1. PMID 37337860 — FINNCARE study.
2. PMID 32170711 — Pediatric hypertension position paper.

**Manual relevance labels:** 1, 0

**Distinct-source precision:** 1/2 = 50%

**Observation:** The correct FINNCARE paper was retrieved first. An additional related but non-directly-relevant paper was also retrieved.

## 3. Initial Evaluation Summary

| Test | Evaluation |
|---|---|
| WHO guideline | Page-level Precision@5 = 60% |
| BPI and cognition | Distinct-source precision = 50% |
| Perioperative BP | Distinct-source precision = 100% |
| Pediatric hypertension | Distinct-source precision = 100%; abstract insufficient |
| FINNCARE study | Distinct-source precision = 50% |

## 4. Evaluation Limitations

1. This is a small, manually evaluated test set.
2. PubMed precision values are based on distinct sources exposed by the API, not all retrieved chunks.
3. The complete ground-truth set of relevant documents has not yet been established.
4. Recall has not been calculated because the total number of relevant documents is unknown.
5. PubMed MRR has not been calculated because raw chunk-level ranking information is unavailable.
6. Answer correctness and retrieval relevance are separate evaluation dimensions.
7. The WHO MRR value is provisional and based on the manually assessed page ranking.

## 5. Future Improvements

- Build a larger evaluation dataset with expected relevant sources.
- Evaluate chunk-level retrieval precision and recall.
- Investigate irrelevant source retrieval.
- Compare different top-k configurations.
- Evaluate retrieval using MRR, Precision@K and Recall@K.
- Improve retrieval quality before final deployment.

## 6. Conclusion

The initial manual evaluation demonstrates that MedRAG can retrieve relevant WHO clinical guideline pages and PubMed research papers for several clinical questions.

The system also demonstrated the ability to acknowledge insufficient information when the retrieved abstract did not contain the requested treatment details.

Further evaluation with a larger labelled dataset is required before making broader claims about retrieval accuracy.
