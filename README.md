# GoF design pattern detection in UML models with LLMs: LLM only vs. RAG vs. RAG + preprocessing

This project detects Gang-of-Four (GoF) design patterns in PlantUML class diagrams. The diagrams were
reverse-engineered with Papyrus Designer from Java systems (P-MARt benchmark and dpd_jdt), then annotated with
design-pattern knowledge. Three configurations are compared on the **same held-out test set**, with the **same LLM**
and the **same decision instructions**:

| Notebook | Configuration | What the LLM receives |
|---|---|---|
| `01_llm_only.ipynb` | **LLM only** (baseline) | one short question + the raw test PlantUML model (no retrieval) |
| `02_rag_without_preprocessing.ipynb` | **RAG without preprocessing** | the 8 most similar annotated KB models, retrieved on the **raw** PlantUML text, + the raw test model |
| `03_rag_with_preprocessing.ipynb` | **RAG with preprocessing** | the 8 most similar annotated KB models, retrieved on a **normalised structural text**, with the role of each class, + the preprocessed test model. Also contains a step-by-step retrieval example and the comparison of the three configurations |

**02 vs. 03** measures the effect of preprocessing (same retrieval settings). **01 vs. 02/03** measures the effect
of RAG *and* of the decision instructions together: notebook 01 is a plain call (no system prompt, no pattern
list), while 02 and 03 add a system prompt, the list of patterns and a JSON answer format.

The `RAGvsGraphRAG_using_GPT-5-mini(<Pattern>).ipynb` notebooks are a separate, exploratory experiment
(binary detection of one pattern, Neo4j GraphRAG). They are not part of the 01/02/03 comparison (§5.4).
---

## 1. Process overview

```
           ┌────────────────────────── data preparation (already done, scripts/) ──────────────────────────┐
 P-MARt +  │ make_split_grouped.py : grouped 70/30 split of the real models  → PMART_PUML/knowledge_base/   │
 dpd_jdt   │                         (annotated) and PMART_PUML/test/ (annotations removed)                 │
 .puml ───►│ make_synthetic_puml.py: synthetic annotated models (training only) → knowledge_base/           │
           └────────────────────────────────────────────────────────────────────────────────────────────────┘
                                                   │
             ┌─────────────────────────────────────┼─────────────────────────────────────┐
             ▼                                     ▼                                     ▼
   01 LLM only                         02 RAG, raw text                       03 RAG + preprocessing
   test model ──► LLM                  KB + test: raw PlantUML                KB + test: parse_puml() → structural text
                                       │ Qwen3-Embedding → FAISS              │ Qwen3-Embedding → FAISS
                                       │ top-8 KB models (≤ 2 per pattern)    │ top-8 KB models (≤ 2 per pattern)
                                       ▼                                      ▼
                                       prompt: raw examples + raw query       prompt: structural examples with roles
                                       ──► LLM (JSON)                         + structural query ──► LLM (JSON)
             │                                     │                                     │
             └──────────────► metrics, confusion matrix, outputs/<notebook>_<RUN_TAG>/ ◄──┘
                                                   │
                                                   ▼
                     03 (end): paired McNemar tests, summary table + chart, near-duplicate robustness check
```

Every notebook follows the same steps, in the same order: **settings → load data → (preprocess) → (embed + retrieve)
→ prompt → LLM run with an on-disk cache → metrics → save**. Each code cell starts with a `# >>` comment that says
what the cell does.

---

## 2. Data (`PMART_PUML/`)

| Folder / file | Content |
|---|---|
| `knowledge_base/` | **Train split = retrieval corpus.** 416 annotated models: 201 real (119 P-MARt micro-architectures + 82 dpd_jdt models, `<Pattern>-jdt<n>.puml`) and 215 synthetic (`<Pattern>-G<n>.puml`, invented `Synth*` systems). Annotations: a `'Design pattern X` header and a `'DP role: <role>` comment before each participating class. |
| `test/` | **Test split.** 223 unannotated models of 15 patterns: 80 real (52 P-MARt + 28 dpd_jdt) and 143 synthetic (`<Pattern>-H<n>.puml`). The true pattern is in the file name (`<Pattern>-<id>.puml`) and is never shown to the LLM. |
| `split_manifest.csv` | Every real model: split (`train` / `test` / `dropped`), group, source and the original files it was merged from. |
| `puml_test/<pattern>/` | dpd_jdt files used only by the GraphRAG notebooks: `<pattern>_<n>.puml` (positive) and `non…_<n>.puml` (negative). |

Patterns in the test set: Abstract Factory, Adapter, Builder, Command, Composite, Factory Method, Iterator,
Observer, Prototype, Proxy, Singleton, State, Strategy, Template Method, Visitor.

**How the split was built** (`scripts/make_split_grouped.py`, run once, before any LLM run):
1. **Pool**: every real model (P-MARt + dpd_jdt). Identical models (same SHA-256 of the non-comment lines, e.g. an
   annotated KB copy and its unannotated test copy) are merged, keeping the annotated one. Empty models are dropped.
2. **Groups**: two models of the same pattern that declare a class with the same name are in the same group
   (union-find; very generic class names are ignored). A group is never split between train and test.
3. **Split**: stratified by pattern, seed 42, 30% of the groups of each pattern go to test (patterns with fewer
   than 5 groups stay in the KB only). At most 3 test models per group.

**Leakage control** (inside notebooks 02 and 03):
* test files must contain no annotation (assertion);
* no KB model identical to a test model is indexed (fingerprint check), and no query can retrieve a copy of itself
  (assertion);
* retrieval settings are validated on the KB only (leave-one-group-out), never on the test set.

**Synthetic models** (`scripts/make_synthetic_puml.py` + `scripts/synthetic_templates.py`, deterministic): written in
the Papyrus export style, nothing copied from P-MARt.

---

## 3. Installation

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then put your own keys in .env (never commit .env)
```

`.env` holds every secret. **No password or API key is written in the notebooks**; they read:

| Variable | Used by |
|---|---|
| `OPENAI_API_KEY` | all notebooks |
| `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` | `RAGvsGraphRAG_*` notebooks only |

Hardware: the embedding model (`Qwen/Qwen3-Embedding-0.6B`) uses about 1.5 GB of GPU memory in fp16; it also runs on
CPU, much more slowly. Embeddings are cached in `outputs/embedding_cache_qwen3-0.6b.npz`.

---

## 4. How to run the notebooks

### 4.1 Main comparison: 01 → 02 → 03

Run the three notebooks **from the repository root**, **in this order** (03 reads the saved results of 01 and 02 to
compare the three configurations; 02 compares itself with 01):

1. `01_llm_only.ipynb`
2. `02_rag_without_preprocessing.ipynb`
3. `03_rag_with_preprocessing.ipynb`

In Jupyter / VS Code: open the notebook, select the `.venv` kernel, **Run All**. Headless:

```bash
source .venv/bin/activate
for n in 01_llm_only 02_rag_without_preprocessing 03_rag_with_preprocessing; do
  jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 $n.ipynb
done
```

Each notebook prints its token usage and cost at the end.

**Changing the LLM.** The LLM is set in the *Settings* cell (section 1) of each notebook and must be **identical in
the three notebooks**:

```python
MODEL            = "gpt-4.1-mini"
REASONING_EFFORT = None    # for reasoning models (gpt-5*, o*), e.g. "medium"; gpt-4.1 models reject it
TEMPERATURE      = 0.0     # used when REASONING_EFFORT is None
```

The output folder name includes the model and its setting (`RUN_TAG`, e.g. `gpt-4.1-mini_t0` or
`gpt-5-mini_medium`), so runs of different models never mix.

**Cache.** Every LLM answer is appended to `outputs/<notebook>_<RUN_TAG>/responses_<model>_<hash>.jsonl`. The hash
covers the model, its setting and every prompt: re-running an unchanged notebook costs nothing, and any change
to a prompt or setting starts a new cache file. Failed calls are retried 6 times and are not cached, so re-running
the notebook only queries the missing answers.

**What each run writes** in `outputs/<notebook>_<RUN_TAG>/`:

| File | Content |
|---|---|
| `predictions.csv` | one row per test model: true pattern, prediction, top-3 ranking, rationale, tokens, latency (+ retrieved labels, truth rank and kNN-vote prediction for 02/03) |
| `metrics.csv` | every metric of §5.3 + tokens and cost |
| `run_config.json` | timestamp, model snapshot, prompt hash, every setting, metrics and paired comparisons |
| `confusion_matrix.png` | rows = true pattern, columns = predicted pattern |

Notebook 03 also writes `outputs/summary_three_configurations.csv` and `.png`.

### 4.2 RAG vs. GraphRAG notebooks (optional, exploratory)

`RAGvsGraphRAG_using_GPT-5-mini(<Pattern>).ipynb`, one per pattern (Abstract Factory, Builder, Factory Method,
Prototype, Singleton). Requirements:

1. A running **Neo4j 5** server reachable at `NEO4J_URI`.
2. The database `NEO4J_DATABASE` (default `pmartgraph`) **already populated** with the pattern graph:
   `DesignPattern`, `PatternInstance` (with a 384-dimension `text_embedding` property), `Class` and `Role` nodes,
   linked by `INSTANCE_OF`, `PART_OF`, `PLAYS_ROLE` and the class relations `EXTENDS`, `IMPLEMENTS`, `ASSOCIATION`,
   `DEPENDENCY`, `AGGREGATION`, `COMPOSITION`. **The script that builds this graph is not in this repository.** The
   notebook creates the vector index if it is missing.
3. `NEO4J_PASSWORD` and `OPENAI_API_KEY` in `.env`.

Then run the notebook from the repository root (Run All). The last cell evaluates `rag` and `graphrag` on
`PMART_PUML/puml_test/<pattern>/` and prints the per-label and overall accuracy. In the Builder notebook the last two
cells are identical: run only one of them, or every LLM call is made twice.

### 4.3 Rebuilding the data (not needed to run the notebooks)

`PMART_PUML/` is already built. The scripts document how:

```bash
.venv/bin/python scripts/make_split_grouped.py            # dry run: prints the counts, writes nothing
.venv/bin/python scripts/make_split_grouped.py --write    # backs up PMART_PUML/, then rewrites knowledge_base/ and test/
.venv/bin/python scripts/make_synthetic_puml.py           # synthetic KB models (run after the split)
```

`scripts/make_split.py` is the earlier 70/30 split (11 patterns, P-MARt only), kept for reference. Backups of the
data before each split are in `outputs/PMART_PUML_before_*.tar.gz`.

---

## 5. What each notebook does

### 5.1 Common to the three notebooks
* LLM: `MODEL` in the settings cell (currently `gpt-4.1-mini`, temperature 0), 8 parallel calls, 6 retries.
* 02 and 03: the same system prompt and decision instructions, and a strict JSON schema
  (`pattern`, `ranking` = top 3, `rationale`) whose `pattern` must be one of `GOF_PATTERNS`. Pattern definitions are
  never given.
* 01: a plain question (*"Which GoF design pattern does this PlantUML class diagram implement? Answer with the
  pattern name only."*); the first GoF pattern name in the answer is the prediction (`UNKNOWN` if none).

### 5.2 Retrieval (02 and 03)
* Embedding model `Qwen/Qwen3-Embedding-0.6B` (max 4,096 tokens), with a task instruction for queries only.
* Exact FAISS inner-product index on normalised vectors (= cosine similarity).
* `TOP_K = 8` examples, at most `MAX_PER_LABEL = 2` per pattern. `TOP_K` was chosen on the KB-only validation.
* **02**: KB documents and queries are the raw files. Long raw examples are shortened in the prompt to the verbatim
  lines of their annotated classes (`raw_excerpt`), so their role annotations are kept.
* **03**: `parse_puml()` reads each model (KB and test alike) into:

  | Step | Output |
  |---|---|
  | classes / interfaces | kind (class, abstract class, interface, enum), name, attributes and operations (package prefixes removed), plus automatic structural hints (`[cue]`: static self-instance, private constructors, delegation to a supertype, creation / visit / execute operations, ...) |
  | relations | normalised triples: `B EXTENDS A`, `B REALIZES I`, `B ASSOCIATES A`, ... (associations to `java.lang` / `java.util` / `java.io` / primitive types are dropped as noise) |
  | roles | the `'DP role` annotations of KB examples, shown to the LLM as `<<role: ...>>`; never embedded (test models have none) |

  Declared classes are the **participants** of the pattern instance; classes that only appear in relations are
  **context**. Section 6 of notebook 03 walks through one retrieval step by step (raw model → structural text →
  query vector → retrieved examples → example as the LLM sees it).

### 5.3 Metrics

| Metric | Meaning |
|---|---|
| **Accuracy** + 95% Wilson CI | share of test models classified correctly (main metric) |
| Top-3 accuracy | true pattern among the LLM's 3 most likely patterns (= top-1 in notebook 01) |
| Balanced accuracy | mean per-pattern recall (robust to unequal pattern sizes) |
| Macro precision / recall / F1 | per pattern, then averaged |
| Per-pattern report, confusion matrix | which patterns are recognised or confused |
| McNemar exact test | paired significance of the difference between two notebooks (same test models) |
| hit@1 / hit@3 / hit@`TOP_K`, MRR | retrieval: position of the first example with the true pattern |
| kNN-vote accuracy | retrieval alone, no LLM (similarity-weighted vote of the retrieved labels) |
| LLM accuracy if the pattern was / was not retrieved | how much the LLM depends on retrieval |
| KB leave-one-group-out hit@1 / hit@5 | retrieval quality measured on the KB only (no test data) |
| Near-duplicate robustness (03) | accuracy without the test models sharing ≥ 80% of their class names with a training model |
| Tokens, cost, latency | per run |

### 5.4 RAG vs. GraphRAG notebooks
Binary detection of one pattern (`<pattern>` vs. `non…`) on `PMART_PUML/puml_test/<pattern>/`:
* `rag`: FAISS over `knowledge_base/` (Qwen3-Embedding on a token summary of each model: DP roles, class names,
  relation kinds); the raw annotated examples go to the LLM.
* `graphrag`: Neo4j vector search over `PatternInstance` nodes (all-MiniLM-L6-v2), each hit expanded into its
  subgraph (classes, roles, relations) written as text.
* LLM `gpt-5-mini` (hard-coded in `llm_reasoning()`), answer = pattern name or the negative label.

---

## 6. Reproducibility rules

* All settings are in the first *Settings* cell and are fixed **before** a run; they are never tuned on test results.
  Tune only on the knowledge base (e.g. the KB leave-one-group-out validation, or cross-validation on
  `knowledge_base/`), then evaluate once on `test/`.
* Use the same `MODEL`, `REASONING_EFFORT` / `TEMPERATURE` and `GOF_PATTERNS` in the three notebooks.
* Run 01 → 02 → 03 with the same `RUN_TAG`, so 03 finds the results of 01 and 02.
* Report the model snapshot written in `run_config.json`. Even at temperature 0, repeated runs can differ slightly;
  report several runs (mean ± standard deviation) when possible.

---

## 7. Known issues and threats to validity

1. **Label list of notebook 03.** `GOF_PATTERNS` in notebook 03 has 17 patterns, while 01 and 02 use all 23
   (Bridge, Decorator, Facade, Flyweight, Chain of Responsibility and Interpreter are missing). A shorter list that
   still contains every test pattern makes the task easier for 03 and leaks the test label distribution: use the
   same list (all 23) in the three notebooks before reporting a comparison.
2. **Preprocessing ablation.** The study design asks for four preprocessing variants (`roles`,
   `classes_interfaces`, `relations`, `all`). Notebook 03 implements one combined variant (classes/interfaces +
   relations embedded, roles shown in the prompt only); the separate variants are not implemented yet.
3. **Synthetic test models.** 143 of the 223 test models are synthetic (`-H`). Earlier synthetic test models were
   solved almost perfectly by the LLM alone, so report accuracy on the 80 real test models too. Note also that
   `scripts/make_synthetic_puml.py` has `WRITE_SYNTHETIC_TEST = False`: re-running it does not recreate them.
4. **Synthetic KB.** Which patterns the hand-written synthetic models over-represent was decided after an error
   analysis on an earlier test set.
5. **Same-system training data and near-duplicates.** Test systems also have training models (part of a project is
   annotated, the rest is classified). P-MARt diagrams are exported per package, so some test models are
   near-duplicates of training models; notebook 03 reports accuracy without them.
6. **Labels** come from P-MARt / dpd_jdt and follow their conventions (e.g. Netbeans `XxxAdapter implements
   XxxListener` classes are labelled Adapter, which an LLM often calls Observer).
7. **GraphRAG notebooks.** The dpd_jdt files of `puml_test/` were also put in the main split under other names
   (`<Pattern>-jdt<n>.puml`), and `exclude_ids` only removes the same file name, so a query can retrieve its own
   copy from the knowledge base. Their numbers are not comparable with 01/02/03.

---

## 8. Project structure

```
.
├── 01_llm_only.ipynb                     ← configuration 1: LLM only
├── 02_rag_without_preprocessing.ipynb    ← configuration 2: RAG on raw PlantUML
├── 03_rag_with_preprocessing.ipynb       ← configuration 3: RAG + preprocessing, retrieval example, comparison
├── RAGvsGraphRAG_using_GPT-5-mini(<Pattern>).ipynb   ← exploratory RAG vs. GraphRAG (Neo4j), one per pattern
├── PMART_PUML/
│   ├── knowledge_base/                   ← train: 416 annotated .puml (201 real + 215 synthetic)
│   ├── test/                             ← test: 223 unannotated .puml (80 real + 143 synthetic)
│   ├── puml_test/<pattern>/              ← GraphRAG notebooks only: positive / negative dpd_jdt files
│   └── split_manifest.csv
├── scripts/
│   ├── make_split_grouped.py             ← current grouped 70/30 split (run once)
│   ├── make_split.py                     ← earlier split, kept for reference

## 9. Contact : yassine.abdeljalil91@gmail.com
│   ├── make_synthetic_puml.py            ← synthetic models
│   └── synthetic_templates.py
├── outputs/                              ← created by the runs (not committed): one folder per notebook + caches
├── requirements.txt
├── .env.example                          ← template of .env
└── .env                                  ← OPENAI_API_KEY, NEO4J_* (not committed)
```
