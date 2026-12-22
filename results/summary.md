Right answers

| Method | edited | shortened | deleted | unchanged |
|---|---|---|---|---|
| append | 10 of 20 | 9 of 20 | 0 of 20 | 20 of 20 |
| append_prompt | 20 of 20 | 20 of 20 | 0 of 20 | 20 of 20 |
| upsert | 20 of 20 | 8 of 20 | 0 of 20 | 20 of 20 |
| upsert_prompt | 20 of 20 | 20 of 20 | 0 of 20 | 20 of 20 |
| replace | 20 of 20 | 20 of 20 | 0 of 20 | 20 of 20 |
| replace_and_sync | 20 of 20 | 20 of 20 | 20 of 20 | 20 of 20 |
| rebuild | 20 of 20 | 20 of 20 | 20 of 20 | 20 of 20 |

Everything that wasn't right

- append: edited stale 9, refused 1; shortened stale 11; deleted stale 20
- append_prompt: deleted stale 20
- upsert: shortened stale 12; deleted stale 20
- upsert_prompt: deleted stale 20
- replace: deleted stale 20
- replace_and_sync: 
- rebuild: 

| Method | Chunks | Out-of-date chunks | Documents affected | Chunks embedded |
|---|---|---|---|---|
| append | 190 | 80 | 30 | 50 |
| append_prompt | 190 | 80 | 30 | 50 |
| upsert | 140 | 60 | 20 | 50 |
| upsert_prompt | 140 | 60 | 20 | 50 |
| replace | 110 | 30 | 10 | 50 |
| replace_and_sync | 80 | 0 | 0 | 50 |
| rebuild | 80 | 0 | 0 | 80 |

append_prompt, with every old version kept

| Edits | Right answers | Latest version among the results |
|---|---|---|
| 1 | 18 of 20 | 20 of 20 |
| 2 | 16 of 20 | 20 of 20 |
| 4 | 7 of 20 | 15 of 20 |
| 8 | 4 of 20 | 7 of 20 |

questions without a search: 0  extra searches: 0  total: 560
