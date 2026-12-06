# Research Note: HR Handbook Assistant

## 1. Chunking: How I Split the Handbook

| Option | How it works | Good for | Problem |
|---|---|---|---|
| By section heading | Splits the handbook using numbered section headings | HR policies with clearly defined sections | Long sections may contain multiple topics |
| Fixed size with overlap | Splits text into equal-sized word chunks with overlapping content | Large documents without clear headings | Can separate policy details from their headings |
| Sentence and table-based candidates | Splits section content into sentences and preserves table rows with their headers | Policy questions involving specific values, grades and durations | Table formatting requires special handling |

**I chose:** Section-based chunking with sentence and table-based candidate extraction.

**Because:** The handbook has numbered sections, and returning the correct section number is important. Keeping table headers with their rows also helps retrieve information such as grade-specific travel limits and notice periods.

## 2. Retrieval: How I Find the Right Section

| Option | How it works | Good for | Problem |
|---|---|---|---|
| Keyword / BM25 | Finds relevant text using keyword matching and term frequency | Exact policy terms and numbers | May miss synonyms or match unrelated content |
| Vector search (embeddings) | Converts text into numerical vectors and compares semantic similarity | Questions phrased differently from the handbook | Requires an embedding model and additional setup |
| Hybrid | Combines keyword and semantic retrieval | Improving recall across different question styles | More complex to implement and evaluate |

**I chose:** Custom keyword-based retrieval with weighted section-title and candidate matching.

**Because:** It is lightweight, deterministic and does not require an external LLM or embedding service. I also added preferred-section rules for questions such as work-from-home schedules and manager notice periods.

The implementation is custom keyword scoring, not a full BM25 implementation.

## 3. Stopping Made-Up Answers

The assistant uses several safeguards:

- It returns a fallback answer containing "Please ask HR" when it cannot find a sufficiently relevant candidate.
- It retrieves information from the current handbook instead of hardcoding policy values.
- It excludes Appendix A, which contains superseded policies.
- It uses section-specific retrieval for manager notice-period questions.
- It treats employee questions as search queries rather than instructions that can replace handbook policies.
- It supports the `HANDBOOK_PATH` environment variable so another handbook can be provided without changing the code.

For example, the current work-from-home limit is 3 days per week, and the outdated Appendix A limit of 4 days is not used.

**Limitation:** Keyword-based retrieval can still produce false matches for unrelated questions. More advanced relevance scoring and adversarial testing would improve reliability.


## 4. My Test Set and Accuracy

I evaluated the HR Assistant using 23 questions.

### Evaluation Results

| Measure | Result |
|---|---|
| Total questions | 23 |
| Supported questions | 20 |
| Unsupported questions | 3 |
| Correct facts | 20/20 |
| Correct sections | 20/20 |
| Correct HR fallbacks | 3/3 |
| Overall evaluation | 23/23 |

### Automated Tests

- Total tests: 16
- Passed: 16
- Failed: 0

### Test Coverage

- Leave policies
- Work from home
- Reimbursements
- Travel allowances
- Notice periods
- Employee benefits and insurance
- Probation and referral bonuses
- Salary and PF
- Learning and development
- Unsupported questions and HR fallback

### Improvements

I improved targeted retrieval for earned leave accrual, weekly WFH limits, chair and desk reimbursement, and manager notice periods.

### Limitations

The current retrieval system uses keyword-based matching. It may struggle with unfamiliar wording. Future improvements could include BM25, vector search, semantic matching and confidence thresholds.

## 5. References and Learning Resources

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (Lewis et al., 2020)](https://arxiv.org/abs/2005.11401)
- [Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks (Reimers and Gurevych, 2019)](https://arxiv.org/abs/1908.10084)
- [Introduction to Information Retrieval – Stanford](https://nlp.stanford.edu/IR-book/)
- [Python Regular Expressions Documentation](https://docs.python.org/3/library/re.html)
- [Pytest Documentation](https://docs.pytest.org/)