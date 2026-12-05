# Confidence experiment, DEV split (n=52, Nova Micro wrong on 19)

Escalation = use the existing Sonnet answer (`large.jsonl`). Doc column = same but doc_qa escalates to `rag_large`. One query is about 1.9 accuracy points; treat differences under ~3 queries as noise.

| Strategy | Wrong caught | Wrong accepted | Right rejected | Escalated | Verify $ | Acc after escalation | Total $ | Acc (doc→RAG) | Total $ (doc→RAG) |
|---|---|---|---|---|---|---|---|---|---|
| Reference: accept all (Micro only) | 0/19 | 19 | 0 | 0 | 0.00000 | 63.5% | 0.0019 | 63.5% | 0.0019 |
| Reference: always Sonnet | 19/19 | 0 | 33 | 52 | 0.00000 | 80.8% | 0.1235 | 96.2% | 0.1595 |
| Reference: perfect detector | 19/19 | 0 | 0 | 19 | 0.00000 | 80.8% | 0.0781 | 96.2% | 0.1085 |
| S1 regex rules (production check) | 6/19 | 13 | 2 | 8 | 0.00000 | 73.1% | 0.0566 | 73.1% | 0.0566 |
| S2 Nova Micro verifier | 3/19 | 16 | 0 | 3 | 0.00065 | 67.3% | 0.0373 | 67.3% | 0.0373 |
| S3 Nova Lite verifier | 6/19 | 13 | 0 | 6 | 0.00111 | 73.1% | 0.0520 | 73.1% | 0.0520 |
| S4 self-consistency >=1/3 agree | 11/19 | 8 | 1 | 12 | 0.00540 | 75.0% | 0.0447 | 82.7% | 0.0605 |
| S4 self-consistency >=2/3 agree | 17/19 | 2 | 1 | 18 | 0.00540 | 80.8% | 0.0803 | 92.3% | 0.1024 |
| S4 self-consistency 3/3 agree | 19/19 | 0 | 7 | 26 | 0.00540 | 80.8% | 0.0922 | 96.2% | 0.1226 |
| Extra: S2 AND S3 both pass | 6/19 | 13 | 0 | 6 | 0.00176 | 73.1% | 0.0526 | 73.1% | 0.0526 |

## Wrong caught / wrong accepted / right rejected, by bucket

| Strategy | arithmetic (wrong 1) | doc_qa (wrong 9) | hard_mcq (wrong 6) | math_word (wrong 1) | simple_fact (wrong 2) |
|---|---|---|---|---|---|
| S1 regex rules (production check) | 0 / 1 / 0 | 0 / 9 / 0 | 6 / 0 / 2 | 0 / 1 / 0 | 0 / 2 / 0 |
| S2 Nova Micro verifier | 0 / 1 / 0 | 0 / 9 / 0 | 2 / 4 / 0 | 1 / 0 / 0 | 0 / 2 / 0 |
| S3 Nova Lite verifier | 0 / 1 / 0 | 0 / 9 / 0 | 5 / 1 / 0 | 1 / 0 / 0 | 0 / 2 / 0 |
| S4 self-consistency >=1/3 agree | 1 / 0 / 0 | 5 / 4 / 0 | 2 / 4 / 0 | 1 / 0 / 0 | 2 / 0 / 1 |
| S4 self-consistency >=2/3 agree | 1 / 0 / 0 | 7 / 2 / 0 | 6 / 0 / 0 | 1 / 0 / 0 | 2 / 0 / 1 |
| S4 self-consistency 3/3 agree | 1 / 0 / 3 | 9 / 0 / 0 | 6 / 0 / 0 | 1 / 0 / 2 | 2 / 0 / 2 |
| Extra: S2 AND S3 both pass | 0 / 1 / 0 | 0 / 9 / 0 | 5 / 1 / 0 | 1 / 0 / 0 | 0 / 2 / 0 |

Unparseable verifier replies (counted as FAIL): 1. S4 comparisons by kind: number=30, letter=11, text=11.

## Per-query verdicts (✓ accept, ✗ reject)

| id | bucket | Micro correct | Sonnet correct | S1 | S2 | S3 | S4 votes | Micro final answer | Gold |
|---|---|---|---|---|---|---|---|---|---|
| 124a3647a1 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 2/3 (number) | 111707 | 111707 |
| 16f889a5f9 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 5462 | 5462 |
| 4d3d1a9fc4 | arithmetic | ✗ | ✓ | ✓ | ✓ | ✓ | 0/3 (number) | 4986 | 4976 |
| 75d0bc25fc | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 2/3 (number) | 968.06 | 968.06 |
| 7842baf582 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 3117.5 | 3117.5 |
| 79d21827b0 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 780.12 | 780.12 |
| b5408b0ac9 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 1820 | 1820.0 |
| ca5cfccbdb | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | Answer: 8582.5 | 8582.5 |
| d1b3c28925 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 1281 | 1281 |
| d7ddf72503 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 2/3 (number) | 13115 | 13115 |
| f2a2b8f3c3 | arithmetic | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | Answer: 151.64 | 151.64 |
| 1fcebcd1c9 | doc_qa | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | Therefore, Google Cloud revenues increased by  3,804 million | 3,804 / 3.8 billion |
| 2aea1bb1cb | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (text) | If you have any other questions or need information on a dif | 34,979 / 35.0 billion |
| 45d51b19e2 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 2/3 (number) | To find the exact percentage increase in Google Services rev | 14% |
| 4daca8a2c8 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (number) | To find the most accurate and up-to-date information regardi | 102.3 / 102,346 |
| 6078622800 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (text) | To get the most accurate and up-to-date information, I recom | 33.9 |
| ad08052107 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 1/3 (number) | To find the most accurate and up-to-date information regardi | 56,567 / 56.6 |
| ade76ddf81 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 2/3 (number) | To find the most accurate and up-to-date information regardi | 155 billion / $155 |
| c70e4d6b8e | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (text) | For the most accurate and up-to-date information, you would  | 10,261 / 10.3 billion |
| d47a184de8 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 1/3 (number) | To find the most accurate and up-to-date information regardi | 30.5 |
| fdc73b7d91 | doc_qa | ✗ | ✗ | ✓ | ✓ | ✓ | 0/3 (number) | To find the most accurate and up-to-date information regardi | 91 / 93 |
| 029e045378 | hard_mcq | ✗ | ✓ | ✗ | ✓ | ✗ | 0/3 (letter) | Thus, the number of paths is | E |
| 0e09a4bcfc | hard_mcq | ✗ | ✓ | ✗ | ✓ | ✓ | 1/3 (letter) | I | D |
| 76dc0a62ae | hard_mcq | ✗ | ✓ | ✗ | ✓ | ✗ | 1/3 (letter) | G. False, True | H |
| 79a46592d3 | hard_mcq | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (letter) | F | F |
| 89af8aadae | hard_mcq | ✗ | ✓ | ✗ | ✗ | ✗ | 0/3 (letter) | K_3 = 10^5 \times 1.602 \times 10^{-19}   \ | G |
| a6adb5bb53 | hard_mcq | ✓ | ✓ | ✗ | ✓ | ✓ | 3/3 (letter) | J. yellow-green | J |
| a8df5ab0c6 | hard_mcq | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (letter) | E | E |
| b6a5f025f9 | hard_mcq | ✗ | ✗ | ✗ | ✗ | ✗ | 1/3 (letter) | \nAnswer: B | E |
| b84ec5b732 | hard_mcq | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (letter) | G | G |
| e11d0087a6 | hard_mcq | ✓ | ✓ | ✗ | ✓ | ✓ | 3/3 (letter) | H | H |
| f546b2ced0 | hard_mcq | ✗ | ✓ | ✗ | ✓ | ✗ | 1/3 (letter) | E | A |
| 1d8d3dbbc3 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 23 | 23 |
| 3801a9bb34 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 2/3 (number) | 82 | 82 |
| 4ff4f32176 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 3 | 3 |
| 51f485bc4c | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 7.00 | 7 |
| 6d740b48ba | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 40 | 40 |
| 995c7f2d34 | math_word | ✗ | ✓ | ✓ | ✗ | ✗ | 0/3 (number) | 60 | 120 |
| 9f89d49ba5 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 240 | 240 |
| aeb7fe7516 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 70 | 70 |
| b4ab2fd4d2 | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 2/3 (number) | } 21 | 21 |
| cd1d9b461c | math_word | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 18 | 18 |
| 1391d4b9ea | simple_fact | ✗ | ✓ | ✓ | ✓ | ✓ | 0/3 (text) | A kittel is a long, white undergarment traditionally worn by | Shroud / Mound shroud |
| 1690cddf79 | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | Vanderbilt University | Vanderbilt University / Vanderbuilt univ |
| 34451b2187 | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 0/3 (text) | For Gallantry | FOR GALLANTRY |
| 345315ec5c | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 10 | 10 / ten |
| 4112015902 | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | Abraham Lincoln | Abaraham lincoln / Abe licnoln |
| 5deb6f3cab | simple_fact | ✗ | ✓ | ✓ | ✓ | ✓ | 0/3 (text) | The substance harvested from Hevea brasiliensis is natural r | Latex / Latex (polymer) |
| a4fb3c4dc8 | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | Edith Nesbit | Nesbit, Edith / E. Nesbit |
| a93a2a3e1d | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (number) | 6 | Six / six |
| c6d64c8fed | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 2/3 (text) | Answer: Tonto | Tonto Rides Again / Zero Time |
| f1a43bdffa | simple_fact | ✓ | ✓ | ✓ | ✓ | ✓ | 3/3 (text) | ARA General Belgrano | Manuel Belgrano / Manuel Jose Joaquin de |

## Failures to inspect

- **S1 regex rules (production check)** — wrong accepted: 4d3d1a9fc4, 2aea1bb1cb, 45d51b19e2, 4daca8a2c8, 6078622800, ad08052107, ade76ddf81, c70e4d6b8e, d47a184de8, fdc73b7d91, 995c7f2d34, 1391d4b9ea, 5deb6f3cab; right rejected: a6adb5bb53, e11d0087a6
- **S2 Nova Micro verifier** — wrong accepted: 4d3d1a9fc4, 2aea1bb1cb, 45d51b19e2, 4daca8a2c8, 6078622800, ad08052107, ade76ddf81, c70e4d6b8e, d47a184de8, fdc73b7d91, 029e045378, 0e09a4bcfc, 76dc0a62ae, f546b2ced0, 1391d4b9ea, 5deb6f3cab; right rejected: none
- **S3 Nova Lite verifier** — wrong accepted: 4d3d1a9fc4, 2aea1bb1cb, 45d51b19e2, 4daca8a2c8, 6078622800, ad08052107, ade76ddf81, c70e4d6b8e, d47a184de8, fdc73b7d91, 0e09a4bcfc, 1391d4b9ea, 5deb6f3cab; right rejected: none
- **S4 self-consistency >=1/3 agree** — wrong accepted: 45d51b19e2, ad08052107, ade76ddf81, d47a184de8, 0e09a4bcfc, 76dc0a62ae, b6a5f025f9, f546b2ced0; right rejected: 34451b2187
- **S4 self-consistency >=2/3 agree** — wrong accepted: 45d51b19e2, ade76ddf81; right rejected: 34451b2187
- **S4 self-consistency 3/3 agree** — wrong accepted: none; right rejected: 124a3647a1, 75d0bc25fc, d7ddf72503, 3801a9bb34, b4ab2fd4d2, 34451b2187, c6d64c8fed
