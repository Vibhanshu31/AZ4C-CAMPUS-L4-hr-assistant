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

I created a test dataset containing 23 questions in `data/evaluation_qa.json`. It includes 20 questions covered by the handbook and 3 unsupported questions to test the HR fallback.

### 4.1 Supported Questions and Expected Answers

| Question | Expected answer | Section |
|---|---|---|
| How many casual leave days are available annually? | 6 days per leave year | 4.1 |
| How much earned leave is accrued every month? | 1.25 days per completed month | 4.2 |
| What is the annual sick leave entitlement? | 12 days per leave year | 4.3 |
| What is the weekly work from home limit? | Up to 3 days per week | 5.1 |
| Which weekday is the mandatory office anchor day? | Thursday | 5.1 |
| How much can employees claim monthly for home internet? | ₹1,000 per month | 5.3 |
| What is the maximum chair and desk reimbursement? | ₹5,000 once, with a receipt | 5.5 |
| What is the hotel allowance limit for a G2 employee? | ₹5,000 per night | 6.2 |
| How many days notice must a manager give? | 120 days | 8.1 |
| What RAM specification is provided to software engineers? | 32 GB RAM | 9.1 |
| What is the insurance coverage amount for parents? | ₹2,00,000 per year | 11.2 |
| How many times the annual fixed salary is the term life cover? | 3 times annual fixed salary | 11.3 |
| What is the employee accident insurance coverage? | ₹10,00,000 | 11.4 |
| What is the maximum value of gifts employees may accept? | ₹2,500 or less | 12.1 |
| Do employees need approval for paid freelance work? | Yes, written HR approval is required | 12.2 |
| What is the duration of the probation period? | 3 months | 13.1 |
| How much is the employee referral bonus? | ₹20,000 | 13.3 |
| On which day is monthly salary paid? | Last working day of each month | 17.1 |
| What percentage of fixed pay is contributed to PF by the employee? | 12% of basic salary | 17.3 |
| How many learning hours are available each year? | At least 40 hours per calendar year | 18.1 |

### 4.2 Unsupported Questions

These questions are not covered by the handbook and should receive the response: "The handbook does not cover this. Please ask HR."

1. Does the company provide free gym membership?
2. Can employees bring pets into the office?
3. Does the company provide a swimming pool?

### 4.3 Evaluation Results

| Measure | Result |
|---|---|
| Total questions | 23 |
| Supported questions | 20 |
| Unsupported questions | 3 |
| Correct facts | 20/20 |
| Correct sections | 20/20 |
| Correct HR fallbacks | 3/3 |
| Overall evaluation | 23/23 |

### 4.4 Automated Tests

- Total automated tests: 16
- Passed: 16
- Failed: 0

Additional tests cover current versus outdated policies, alternative handbook paths, prompt injection, and unsupported questions.

### 4.5 Improvements and Limitations

I improved targeted retrieval for earned leave accrual, weekly WFH limits, chair and desk reimbursement, and manager notice periods.

The current retrieval system uses keyword-based matching. It may struggle with unfamiliar terminology or complex multi-part questions. Future improvements could include BM25, vector search, semantic matching, confidence thresholds, and a larger evaluation dataset.

## 5. References and Learning Resources

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (Lewis et al., 2020)](https://arxiv.org/abs/2005.11401)
- [Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks (Reimers and Gurevych, 2019)](https://arxiv.org/abs/1908.10084)
- [Introduction to Information Retrieval – Stanford](https://nlp.stanford.edu/IR-book/)
- [Python Regular Expressions Documentation](https://docs.python.org/3/library/re.html)
- [Pytest Documentation](https://docs.pytest.org/)