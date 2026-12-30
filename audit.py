"""Reproduce the FinanceBench open-sample audit.

usage: python3 audit.py [path/to/financebench_open_source.jsonl]

For every finding in the report this script checks, against the dataset file itself, that
  1. the gold answer quoted in the report is the one in the data,
  2. the source numbers used to recompute it appear in the row's evidence text,
and then redoes the arithmetic. It also recomputes the dataset-level counts (composition,
empty justifications, label variants, encoding damage, quick-ratio questions).
Judgment-call findings (section B of the report) are not scripted: they need a reader.
Standard library only.
"""
import collections
import json
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else 'financebench_open_source.jsonl'
rows = [json.loads(line) for line in open(path, encoding='utf-8')]
by_id = {r['financebench_id'].split('_')[-1]: r for r in rows}


def evidence(r):
    return ' '.join(e['evidence_text'] for e in r['evidence'])


def norm(s):
    return re.sub(r'\s+', ' ', s)


ok_all = True


def check(fid, label, quoted, numbers, recompute, expected):
    """quoted: text that must appear in the gold answer; numbers: strings that must appear in the evidence"""
    global ok_all
    r = by_id[fid]
    ans, ev = norm(r['answer']), norm(evidence(r))
    q_ok = quoted in ans
    n_ok = all(n in ev for n in numbers)
    ok_all &= q_ok and n_ok
    print(f"{fid}  {r['company']:<22} {label}")
    print(f"       gold answer quoted correctly: {'yes' if q_ok else 'NO'}   source numbers found in evidence: {'yes' if n_ok else 'NO'}")
    print(f"       recomputed: {recompute}  ->  {expected}\n")


print(f'rows: {len(rows)}')
print('question types:', dict(collections.Counter(r['question_type'] for r in rows)))
hand = [r for r in rows if r['question_type'] != 'metrics-generated']
empty = [r for r in hand if not (r['justification'] or '').strip()]
print(f'hand-written items with an empty justification: {len(empty)} of {len(hand)}')
labels = collections.Counter(r['question_reasoning'] for r in rows if r['question_reasoning'])
print(f'distinct question_reasoning labels: {len(labels)}')
for k, v in labels.most_common():
    print(f'   {v:>3}  {k!r}')
moj = [fid for fid, r in by_id.items() if re.search('â|Â', json.dumps(r, ensure_ascii=False))]
print('rows with encoding damage (â/Â):', moj)
qr = [r for r in rows if 'quick ratio' in r['question'].lower()]
print('quick-ratio questions:', [(r['financebench_id'].split('_')[-1], r['company']) for r in qr])

print('\n--- A. Template pipeline: every "USD billions" answer ---')
bil = [r for r in rows if r['question_type'] == 'metrics-generated' and 'billion' in r['question'].lower()]
print(f'{len(bil)} template questions ask for USD billions; answers:', [r['answer'] for r in bil])
check('04672', '3M net PP&E FY2018', '$8.70', ['8,738'], '8,738 / 1,000 = 8.738', '$8.74B')
check('05718', 'American Water dividends FY2020', '$0.40', ['(389)'], '389 / 1,000 = 0.389', '$0.39B')
check('04980', 'PepsiCo capex FY2021', '$4.60', ['(4,625)'], '4,625 / 1,000 = 4.625', '$4.63B (or $4.62B)')

print('--- A. Hand-written gold answers that contradict their evidence ---')
check('00585', 'Boeing effective tax rate', '0.62%', ['(5,022)', '(5,033)', '(31)', '743'],
      f'FY22 tax expense 31 on pre-tax loss 5,022: {-31 / -5022 * -100:.2f}% ; FY21 benefit 743 on loss 5,033: {743 / 5033 * 100:.2f}%',
      'about -0.6% (FY22) and +14.8% (FY21): the answer has both signs reversed')
check('02419', 'Pfizer "spinning off Upjohn"', "Yes, it's spinning off Upjohn", ['approximately 90% has been incurred'],
      'evidence describes residual separation costs; the Upjohn separation completed in Nov 2020 (Viatris)',
      'not an ongoing spin-off as of Q2 2023 (needs outside knowledge: the completion date)')
check('00283', 'Pfizer remaining Upjohn cost', '77.78', ['approximately $700 million', 'approximately 90% has been incurred'],
      f'700 x 10% = {700 * .1:.0f}  (the answer computes 700 / 9 = {700 / 9:.2f}, treating 700 as the 90% spent)', 'about $70M')
check('01077', 'Best Buy acquisitions', 'already partially owned', ['acquired all of the outstanding shares'],
      'evidence says Best Buy acquired all outstanding shares; no prior stake is mentioned', 'claim unsupported')
check('00494', 'Boeing 2023 production rates', '737, 777X and 787', ['777X is currently paused and is expected to resume in 2023'],
      'evidence: "Production of the 777X is currently paused and is expected to resume in 2023."', '777X resumes; it is not a rate increase')

print('--- C. Justifications that contradict their own answer ---')
check('00070', 'American Water working capital', '-$1561M', ['334', '114', '275', '98', '312', '254', '706', '49'],
      f'justification formula 334+114+275+98+312-254-706-49 = {334 + 114 + 275 + 98 + 312 - 254 - 706 - 49}', 'answer says -1,561')
check('00438', 'Adobe operating margin', '34.6%', ['16,388', '14,573', '17,606', '15,785', '6,098', '5,802'],
      f'justification 6,098/16,388 = {6098 / 16388:.1%}, 5,802/14,573 = {5802 / 14573:.1%} (subscription revenue only); '
      f'answer uses total revenue: {6098 / 17606:.1%}, {5802 / 15785:.1%}', 'answer right, justification uses the wrong denominator')

print('--- D. Quick ratio: one metric, three formulas ---')


def formula(fid, must):
    """the quick-ratio formula an item uses, read from its justification (or its answer when the justification is empty)"""
    global ok_all
    r = by_id[fid]
    text = norm((r['justification'] or '') + ' ' + r['answer']).lower()
    found = all(m.lower() in text for m in must)
    ok_all &= found
    print(f"{fid}  {r['company']:<10} uses: {' / '.join(must):<70} {'yes' if found else 'NO'}")


formula('00807', ['Total current assets-Total inventories', 'Total current liabilities'])
formula('00799', ['Total current assets-(Raw materials', 'Total current liabilities'])
formula('00216', ['current assets - inventories - prepaid expenses'])
formula('00222', ['cash and cash equivalents+Short term investments+Accounts receivable'])

print('\n--- E. Audit trail ---')
for fid in ['02419', '01077']:
    j = (by_id[fid]['justification'] or '').strip()
    ok_all &= not j
    print(f"{fid}  {by_id[fid]['company']:<10} justification empty: {'yes' if not j else 'NO'}")
tmpl = [r for r in rows if r['question_type'] == 'metrics-generated']
named = sum('line item' in (r['justification'] or '') for r in tmpl)
ok_all &= named == len(tmpl)
print(f'template answers whose justification names the source line item: {named} of {len(tmpl)}')

print('\nOutside fact used by 02419: the Upjohn separation completed on 16 November 2020 (Pfizer press release, and')
print('Pfizer Form 8-K filed with the SEC). It is cited in the report; it is not in the dataset, so it is not checked here.\n')
print('ALL CHECKS PASSED' if ok_all else 'SOME CHECKS FAILED: see NO above')
sys.exit(0 if ok_all else 1)
