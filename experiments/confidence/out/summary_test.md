# Confidence experiment, TEST split (n=42, Nova Micro wrong on 11)

Escalation = use the existing Sonnet answer (`large.jsonl`). Doc column = same but doc_qa escalates to `rag_large`. One query is about 1.9 accuracy points; treat differences under ~3 queries as noise.

| Strategy | Wrong caught | Wrong accepted | Right rejected | Escalated | Verify $ | Acc after escalation | Total $ | Acc (doc→RAG) | Total $ (doc→RAG) |
|---|---|---|---|---|---|---|---|---|---|
| Reference: accept all (Micro only) | 0/11 | 11 | 0 | 0 | 0.00000 | 73.8% | 0.0015 | 73.8% | 0.0015 |
| Reference: always Sonnet | 11/11 | 0 | 31 | 42 | 0.00000 | 83.3% | 0.0927 | 90.5% | 0.1119 |
| Reference: perfect detector | 11/11 | 0 | 0 | 11 | 0.00000 | 85.7% | 0.0358 | 92.9% | 0.0550 |
| S1 regex rules (production check) | 3/11 | 8 | 5 | 8 | 0.00000 | 76.2% | 0.0384 | 78.6% | 0.0418 |
| S2 Nova Micro verifier | 1/11 | 10 | 0 | 1 | 0.00049 | 76.2% | 0.0051 | 76.2% | 0.0051 |
| S3 Nova Lite verifier | 3/11 | 8 | 1 | 4 | 0.00084 | 78.6% | 0.0285 | 78.6% | 0.0285 |
| S4 self-consistency >=1/3 agree | 5/11 | 6 | 1 | 6 | 0.00448 | 73.8% | 0.0388 | 81.0% | 0.0548 |
| S4 self-consistency >=2/3 agree | 8/11 | 3 | 2 | 10 | 0.00448 | 81.0% | 0.0507 | 88.1% | 0.0667 |
| S4 self-consistency 3/3 agree | 10/11 | 1 | 2 | 12 | 0.00448 | 83.3% | 0.0526 | 90.5% | 0.0718 |
| Extra: S2 AND S3 both pass | 3/11 | 8 | 1 | 4 | 0.00133 | 78.6% | 0.0290 | 78.6% | 0.0290 |

## Wrong caught / wrong accepted / right rejected, by bucket

| Strategy | arithmetic (wrong 0) | doc_qa (wrong 5) | hard_mcq (wrong 2) | math_word (wrong 0) | simple_fact (wrong 4) |
|---|---|---|---|---|---|
| S1 regex rules (production check) | 0 / 0 / 0 | 1 / 4 / 0 | 2 / 0 / 5 | 0 / 0 / 0 | 0 / 4 / 0 |
| S2 Nova Micro verifier | 0 / 0 / 0 | 0 / 5 / 0 | 1 / 1 / 0 | 0 / 0 / 0 | 0 / 4 / 0 |
| S3 Nova Lite verifier | 0 / 0 / 0 | 0 / 5 / 0 | 2 / 0 / 1 | 0 / 0 / 0 | 1 / 3 / 0 |
| S4 self-consistency >=1/3 agree | 0 / 0 / 0 | 4 / 1 / 0 | 1 / 1 / 1 | 0 / 0 / 0 | 0 / 4 / 0 |
| S4 self-consistency >=2/3 agree | 0 / 0 / 0 | 4 / 1 / 0 | 1 / 1 / 2 | 0 / 0 / 0 | 3 / 1 / 0 |
| S4 self-consistency 3/3 agree | 0 / 0 / 0 | 5 / 0 / 0 | 1 / 1 / 2 | 0 / 0 / 0 | 4 / 0 / 0 |
| Extra: S2 AND S3 both pass | 0 / 0 / 0 | 0 / 5 / 0 | 2 / 0 / 1 | 0 / 0 / 0 | 1 / 3 / 0 |

Unparseable verifier replies (counted as FAIL): 0. S4 comparisons by kind: number=24, letter=9, text=9.

## Per-query verdicts (✓ accept, ✗ reject)

| id | bucket | Micro correct | Sonnet correct | S1 | S2 | S3 | S4 votes | Micro final answer | Gold |
|---|---|---|---|---|---|---|---|---|---|
| 0b747be981 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 9956.12 | 9956.12 |
| 0c1123410e | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 2184.25 | 2184.25 |
| 199702e164 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 7249 | 7249 |
| 4ef7d34db5 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 1317.98 | 1317.98 |
| 5e713d5457 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 1181 | 1181 |
| 6c1d3cd65b | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 5490 | 5490 |
| 80375e9e25 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 12136.5 | 12136.5 |
| b37975de68 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 28547 | 28547 |
| ee56c02974 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | Answer: 1468.18 | 1468.18 |
| 062fe810c9 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 2/3 (number) | To find the most accurate and up-to-date information regardi | 24,461 / 24.5 billion |
| 265f037fa9 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (number) | To find the most accurate and up-to-date information regardi | 2.87 |
| 5caac56d78 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (number) | To find the most accurate and up-to-date information, I reco | 3,594 / 3.6 billion |
| 7812113fa0 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (text) | For the most accurate and up-to-date information, I recommen | 15.2 billion / 15,157 |
| 8706f47556 | doc_qa | ✗ | ✗ | ✗ | ✓ | ✓ | 0/3 (text) | For the most accurate and up-to-date information, it is reco | 3.5 billion / $3.5 |
| 01c489ab59 | hard_mcq | ✓ | ✓ | ✓ | ✓ | ✗ | 1/3 (letter) | D . | D |
| 114f72c2b9 | hard_mcq | ✗ | ✗ | ✗ | ✓ | ✗ | 0/3 (letter) | m_1 u_1^2 + m_2 \left( \frac{u_1}{x} \right)^2 = m_2 v_2^ | B |
| 2a97eaf722 | hard_mcq | ✓ | ✓ | ✗ | ✓ | ✓ | 3/3 (letter) | G | G |
| 3b9fd8b100 | hard_mcq | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (letter) | F | F |
| 42d5a3bf32 | hard_mcq | ✓ | ✓ | ✗ | ✓ | ✓ | 3/3 (letter) | J | J |
| ac5b6747e2 | hard_mcq | ✓ | ✓ | ✗ | ✓ | ✓ | 0/3 (letter) | B | B |
| bebf18036e | hard_mcq | ✓ | ✓ | ✗ | ✓ | ✓ | 3/3 (letter) | I. Hydrogen | I |
| c2776b2a2c | hard_mcq | ✗ | ✓ | ✗ | ✗ | ✗ | 3/3 (letter) | Answer: A | F |
| f92b7ef7d8 | hard_mcq | ✓ | ✓ | ✗ | ✓ | ✓ | 3/3 (letter) | } C | C |
| 0effdad9f4 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 8 | 8 |
| 1a11744960 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 42 | 42 |
| 1af12db7ed | math_word | ✓ | ✗ | ✓ | ✓ | ✓ | 3/3 (number) | } \ 450 | 450 |
| 23b3a9fa08 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | } 11 | 11 |
| 4175a90873 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 220 | 220 |
| 73d65b0ca4 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 172 | 172 |
| b7a2ef0ee7 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 45 | 45 |
| c522dfa732 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 2 | 2 |
| f6b04a221c | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 90 | 90 |
| fa15e6a1af | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 9 | 9 |
| 40dcfd5c2c | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | +49 | forty-nine / 49 |
| 68e8ede8ec | simple_fact | ✗ | ✓ | ✓ | ✓ | ✓ | 1/3 (number) | 4 | seventeen / 17 |
| 735c07c20b | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | Mau Mau | Ndungu wa Gicheru / Mao Mao Uprising |
| 981e442e0d | simple_fact | ✗ | ✓ | ✓ | ✓ | ✓ | 2/3 (text) | The Mikado | The Pirates of Penzance / Pirates of the |
| a66505cedb | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | Polish | Polishedly / Polski |
| a91f4fe9d6 | simple_fact | ✗ | ✓ | ✓ | ✓ | ✗ | 1/3 (text) | Alice Lowe | Keira Knightely / Keira knightely |
| aafd962755 | simple_fact | ✗ | ✓ | ✓ | ✓ | ✓ | 1/3 (text) | Teletubbies | The Soup Dragon / Clangers |
| c8044f4efb | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | New Zealand | N Z / Nouvelle-Zelande |
| d07cb648e7 | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | Sarah | Sarah / Sarai |

## Failures to inspect

- **S1 regex rules (production check)** — wrong accepted: 062fe810c9, 265f037fa9, 5caac56d78, 7812113fa0, 68e8ede8ec, 981e442e0d, a91f4fe9d6, aafd962755; right rejected: 2a97eaf722, 42d5a3bf32, ac5b6747e2, bebf18036e, f92b7ef7d8
- **S2 Nova Micro verifier** — wrong accepted: 062fe810c9, 265f037fa9, 5caac56d78, 7812113fa0, 8706f47556, 114f72c2b9, 68e8ede8ec, 981e442e0d, a91f4fe9d6, aafd962755; right rejected: none
- **S3 Nova Lite verifier** — wrong accepted: 062fe810c9, 265f037fa9, 5caac56d78, 7812113fa0, 8706f47556, 68e8ede8ec, 981e442e0d, aafd962755; right rejected: 01c489ab59
- **S4 self-consistency >=1/3 agree** — wrong accepted: 062fe810c9, c2776b2a2c, 68e8ede8ec, 981e442e0d, a91f4fe9d6, aafd962755; right rejected: ac5b6747e2
- **S4 self-consistency >=2/3 agree** — wrong accepted: 062fe810c9, c2776b2a2c, 981e442e0d; right rejected: 01c489ab59, ac5b6747e2
- **S4 self-consistency 3/3 agree** — wrong accepted: c2776b2a2c; right rejected: 01c489ab59, ac5b6747e2
