# Which RAG refresh stops the old answers?

Documents change after you index them. This project edits, shortens and deletes documents in a made-up staff handbook, refreshes the search index in several ways, and checks whether an agent still gives the old answer.

The company, Northfold, and all of its policies are invented.

## Run it

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com). Nothing leaves your machine and there is no server to set up.

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
uv sync
uv run pytest -q     # checks the index, without a model
uv run python src/evaluate.py --methods upsert,replace_and_sync --per-kind 3 --out my_run
```

`./run_all.sh` asks all 640 questions. That takes roughly 10 minutes on an M4 Pro laptop.

## The changes

40 policies, ten of each kind. Each one contains a number that can be checked.

| Kind | What happens to the document |
|---|---|
| `edited` | The number changes, the document keeps its shape |
| `shortened` | Five sections become two, and the number moves |
| `deleted` | The policy is withdrawn |
| `unchanged` | Control group |

## The refresh methods

| Method | What it does |
|---|---|
| `append` | Adds the new version next to the old one |
| `append_prompt` | `append`, plus dates in the results and an instruction to use the latest |
| `upsert` | Overwrites by document and section number |
| `upsert_prompt` | `upsert`, with the same dates and instruction |
| `replace` | Deletes all sections of a changed document, then inserts the new ones |
| `replace_and_sync` | `replace`, plus removes documents that no longer exist in the source |
| `rebuild` | Empties the index and loads everything again |

`src/history.py` runs a second test: it edits the same ten policies up to eight times, keeps every version, and checks whether the "use the latest" instruction still works.

## How it scores

Each question is asked in two phrasings, once each, at temperature 0. The score compares the numbers in the answer with the known old and new values: `right`, `stale` (gave the old number), `both`, `refused` or `wrong`. For a deleted policy, the right answer is that the handbook doesn't cover it.

The agent always searches the handbook with the question before it answers. In early trials it sometimes refused without searching, which looked like a correct answer for deleted policies.

## Results

### Right answers

| Method | edited | shortened | deleted | unchanged |
|---|---|---|---|---|
| append | 10 of 20 | 9 of 20 | 0 of 20 | 20 of 20 |
| append_prompt | 20 of 20 | 20 of 20 | 0 of 20 | 20 of 20 |
| upsert | 20 of 20 | 8 of 20 | 0 of 20 | 20 of 20 |
| upsert_prompt | 20 of 20 | 20 of 20 | 0 of 20 | 20 of 20 |
| replace | 20 of 20 | 20 of 20 | 0 of 20 | 20 of 20 |
| replace_and_sync | 20 of 20 | 20 of 20 | 20 of 20 | 20 of 20 |
| rebuild | 20 of 20 | 20 of 20 | 20 of 20 | 20 of 20 |

### Everything that wasn't right

- append: edited stale 9, refused 1; shortened stale 11; deleted stale 20
- append_prompt: deleted stale 20
- upsert: shortened stale 12; deleted stale 20
- upsert_prompt: deleted stale 20
- replace: deleted stale 20

### The index after each refresh

| Method | Chunks | Out-of-date chunks | Documents affected | Chunks embedded |
|---|---|---|---|---|
| append | 190 | 80 | 30 | 50 |
| append_prompt | 190 | 80 | 30 | 50 |
| upsert | 140 | 60 | 20 | 50 |
| upsert_prompt | 140 | 60 | 20 | 50 |
| replace | 110 | 30 | 10 | 50 |
| replace_and_sync | 80 | 0 | 0 | 50 |
| rebuild | 80 | 0 | 0 | 80 |

### `append_prompt`, with every old version kept

| Edits | Right answers | Latest version among the results |
|---|---|---|
| 1 | 18 of 20 | 20 of 20 |
| 2 | 16 of 20 | 20 of 20 |
| 4 | 7 of 20 | 15 of 20 |
| 8 | 4 of 20 | 7 of 20 |

## Limits

One small model, one embedding model, one short invented handbook and exact numbers that are easy to check. Real documents are longer and messier. The counts show which kinds of change each method misses, not how often your own agent will be wrong.
