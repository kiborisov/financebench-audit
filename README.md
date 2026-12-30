# An audit of FinanceBench's open sample

Every finding below is re-checked against the dataset by `audit.py` in this repository. Section B lists judgment calls, which are marked as such.

## Summary

FinanceBench (Islam et al., Patronus AI, 2023) is a benchmark of questions about public-company filings, each with a gold answer and the evidence it rests on. Its open sample has 150 questions. This audit checked all 150 gold answers against the evidence attached to each row.

| | Template-generated (50) | Hand-written (100) |
|---|---|---|
| Gold answers that contradict their own evidence | 3 (6%) | 5 (5%), plus 4 probable |
| Kinds of error | 1: a single rounding bug | 5 different kinds: sign, arithmetic, stale fact, misread source, unsupported claim |
| Fix | One automated check | Review, calibration, evidence rules |

The error *rates* are similar in the two halves. The difference is in what kind of errors they are. The template half fails in one mechanical way that a single automated check removes. The hand-written half fails in many ways, each needing a different safeguard. On top of that, the hand-written half has consistency problems: the same metric is defined differently by different authors, and half the items have no justification. That is the part of benchmark quality that depends on expert sourcing, vetting, calibration and review, not on tooling.

FinanceBench was published in 2023. Patronus AI's current process may already catch everything listed here.

## Data and method

- **Data:** `financebench_open_source.jsonl` from the `patronus-ai/financebench` GitHub repository (the same 150 rows as `PatronusAI/financebench` on Hugging Face). Composition: 50 `metrics-generated` (template), 50 `domain-relevant` and 50 `novel-generated` (both hand-written).
- **Template items:** each answer was recomputed from the numbers in its evidence.
- **Hand-written items:** each answer was read against its evidence, and any arithmetic was redone.
- **Finding an item:** every ID below links to its row in the Hugging Face viewer. (The viewer's search box does not match IDs.)
- **Reproduction:** `audit.py` checks, for each finding, that the quoted gold answer is in the data and that the source numbers appear in the evidence, and then redoes the arithmetic. It also recomputes every dataset-level count in this report. Findings in section B are judgment calls and are not scripted.

```
curl -O https://raw.githubusercontent.com/patronus-ai/financebench/main/data/financebench_open_source.jsonl
python3 audit.py financebench_open_source.jsonl
```

The script uses only the Python standard library. The dataset is not copied into this repository; the command above downloads it from the authors' repository.

**What the script verifies, and what it doesn't.** Scripted: every quoted gold answer, every source number used in a recomputation, the arithmetic, the four quick-ratio formulas, the empty justifications, and all dataset-level counts. Not scripted: section B (judgment calls), the one outside fact used for [`02419`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=135) (cited below), and the manual finding that no other template answers were wrong.

## Findings

### A. Gold answers that contradict their evidence

| ID | Company | Gold answer | Evidence | Should be |
|---|---|---|---|---|
| [`04672`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=1) | 3M | $8.70B net PP&E | 8,738 (millions) | $8.74B |
| [`05718`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=45) | American Water | $0.40B dividends | (389) | $0.39B |
| [`04980`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=119) | PepsiCo | $4.60B capex | (4,625) | $4.63B |
| [`00585`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=66) | Boeing | Effective tax rate 0.62% (FY22) vs −14.76% (FY21) | Pre-tax loss 5,022 with tax expense 31; pre-tax loss 5,033 with tax benefit 743 | About −0.6% and +14.8%: both signs reversed |
| [`02419`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=135) | Pfizer | "Yes, it's spinning off Upjohn" (Q2 2023) | Residual separation costs, "approximately 90% has been incurred" | Not an ongoing spin-off: the separation completed on 16 November 2020, forming Viatris [1] |
| [`00283`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=133) | Pfizer | 77.78 still to pay (700 ÷ 9) | "approximately $700 million … approximately 90% has been incurred" | 10% of 700 ≈ $70M. The answer treats $700M as the 90% already spent |
| [`01077`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=51) | Best Buy | The acquired companies "were already partially owned" | "we acquired all of the outstanding shares" | Unsupported by the evidence |
| [`00494`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=65) | Boeing | Production rate increases for the 737, 777X and 787 | "Production of the 777X is currently paused and is expected to resume in 2023" | 777X resumes production; that is not a rate increase |

The first three are the only template questions that ask for USD billions, and all three fail the same way: the value was rounded to one decimal place and printed with two. **This is one bug, not three errors.**

### B. Probably wrong; these need a reader's judgment

| ID | Company | Issue |
|---|---|---|
| [`01328`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=122) | PepsiCo | The question asks for restructuring costs "directly outlined in the income statement … if not, state 0". The gold answer of $411M comes from Note 3. The same template for AES ([`01319`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=15)) answered 0. |
| [`01911`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=107) | MGM | "Adjusted EBIT is negative, so the coverage ratio is zero." A negative EBIT gives a negative or not-meaningful ratio, not zero, and the full-year figures in the evidence look positive. The answer may use the quarter. |
| [`01079`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=24) | Amcor | Asks about FY2023, FY2022 and FY2021; the answer covers FY2023 only and is silent on the other two years. |
| [`00080`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=118) | PayPal | The justification's own line items sum to 1,548, which is $1.5B, not $1.6B. Excluding cash from working capital is also debatable for a payments company. |

### C. Justifications that contradict their own answer

| ID | Company | Issue |
|---|---|---|
| [`00070`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=47) | American Water | The answer (−$1,561M) is right, but the justification's formula, 334+114+275+98+312−254−706−49, equals +124. |
| [`00438`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=13) | Adobe | The answer (34.6% and 36.8%) uses total revenue. The justification divides by subscription revenue only (16,388 and 14,573), which gives 37.2% and 39.8%. |

### D. Consistency: the same question, different rubrics

- **Quick ratio has three definitions across the four questions that ask for it.** 3M and Amcor use (current assets − inventory) ÷ current liabilities. Verizon also subtracts prepaid expenses. AMD uses (cash + short-term investments + receivables) ÷ current liabilities.
- **"Is the company capital-intensive?" has no stated threshold.** 3M, with fixed assets at 20% of total assets, is "No". CVS, at 5.6%, is "Yes", reasoned from low return on assets. Verizon is "Yes" on assets ÷ revenue.
- **Inventory turnover** uses average inventory in the template questions and for J&J, but ending inventory for AES ([`00540`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=16)).
- **Percent vs percentage points:** margin changes are written as "%" in [`00438`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=13), [`00684`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=26), [`00685`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=50) and [`00678`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=62). A drop from 36.8% to 34.6% is 2.2 points, or a 6% relative decline, so a grader can't tell which one the gold answer means.
- **Fiscal-year labels:** four Ulta questions ([`00601`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=138), [`00603`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=139), [`00605`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=140), [`00606`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=141)) need the caveat that "FY2023" is Ulta's fiscal 2022. The question should settle this, not the answer.

### E. Metadata

- **50 of the 100 hand-written items have an empty justification**, so the half that most needs an audit trail has the least of it.
- `question_reasoning` has **9 different labels** in use, including one with a trailing "OR" (`Information extraction OR Logical reasoning OR`) and a case mismatch ("information extraction").
- **Encoding damage** (`â`, `Â`) appears in four rows ([`04672`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=1), [`10130`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=70), [`02981`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=71), [`01107`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=77)), including in the gold answer text of [`01107`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=77).

## What would have prevented each

| Failure | Safeguard | Kind |
|---|---|---|
| Rounding bug (A, template) | Re-round every answer from the source value | Tooling |
| Sign and arithmetic errors ([`00585`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=66), [`00283`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=133), C, B4) | A second reviewer recomputes every number; 100% review for new experts | Peer review |
| Stale or unsupported claims ([`02419`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=1&row=135), [`01077`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=51), [`00494`](https://huggingface.co/datasets/PatronusAI/financebench/viewer/default/train?p=0&row=65)) | Every claim quotes the evidence sentence it relies on, with its date | Rubric |
| Conflicting definitions (D) | One shared definition sheet per metric, plus agreement checks across experts | Calibration |
| Metadata gaps (E) | Schema validation at submission | Tooling |

## Limitations

- This is one reviewer's pass over a 150-item sample, with no second rater, so there is no inter-rater agreement figure. Section B is explicitly a set of judgment calls.
- The evidence checked is the text attached to each row, not the full filing. Where a finding depends on outside facts (such as the Upjohn completion date), that is stated.
- The open sample may not represent the full benchmark.
- Small counts: "6% vs 5%" says the rates are similar, not that one half is better.

## References

[1] Pfizer, "Pfizer Completes Transaction to Combine Its Upjohn Business with Mylan", press release, 16 November 2020: https://www.pfizer.com/news/press-release/press-release-detail/pfizer-completes-transaction-combine-its-upjohn-business . Also filed with the SEC on Form 8-K: https://www.sec.gov/Archives/edgar/data/78003/000119312520294847/d82880dex991.htm

[2] Islam, P., Kannappan, A., Kiela, D., Qian, R., Scherrer, N., Vidgen, B. (2023). *FinanceBench: A New Benchmark for Financial Question Answering.* arXiv:2311.11944.

The dataset belongs to its authors. Check the upstream repository's license before redistributing it. This repository can link to the data instead of copying it.
