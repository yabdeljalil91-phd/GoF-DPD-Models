"""Grouped 70/30 split of ALL real models (P-MARt + dpd_jdt) into knowledge_base/ and test/ (run from the repo root).

Run:  .venv/bin/python scripts/make_split_grouped.py            # dry run: prints the counts, writes nothing
      .venv/bin/python scripts/make_split_grouped.py --write    # backs up PMART_PUML/{knowledge_base,test}, then rewrites them

Pool   : every real model (no "Synth*" system) found in
         - outputs/PMART_PUML_before_split_2026-12-10.tar.gz (knowledge_base/, test/: P-MARt micro-architectures),
         - git HEAD: PMART_PUML/knowledge_base, PMART_PUML/test, data/ (P-MARt + dpd_jdt Singleton files),
         - PMART_PUML/puml_test/<pattern>/<pattern>_N.puml (dpd_jdt positives; the "non*" negatives are not used).
         Identical models (same fingerprint = SHA-256 of the non-comment lines, e.g. an annotated KB copy and the
         unannotated test copy) are merged; the annotated copy is kept. Models without any class are dropped.
Groups : the dpd_jdt files are single classes cut out of the same Java systems as the P-MARt micro-architectures,
         and P-MARt ships variants of one micro-architecture ("X-77" / "X-77y"). Two models of the same pattern
         that declare a class with the same name are put in the same GROUP (union-find). Class names declared in
         more than GENERIC_NAME models (e.g. "ActionListener") are ignored for this. A group is never split.
Split  : patterns with at least MIN_GROUPS groups: stratified by pattern, seed 42, round(30%) of the groups go to
         test (at least 1). In test, at most MAX_PER_TEST_GROUP models are kept per group (random, seed 42), so
         one Java system cannot dominate a pattern; the other models of a test group are NOT put in the KB.
         Patterns with fewer groups go to the KB only (the LLM can still answer them).
         Every rule is fixed here, before any LLM run, and is not tuned on results.
Output : train -> PMART_PUML/knowledge_base/  (annotated when available)
         test  -> PMART_PUML/test/            (annotation lines removed)
         PMART_PUML/split_manifest.csv: every model, its split, group, source and original files.
Names  : P-MARt models keep their file name; dpd_jdt models are named "<Pattern>-jdt<N>.puml".
"""
import csv
import hashlib
import io
import random
import re
import subprocess
import sys
import tarfile
import time
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOT = REPO / "PMART_PUML"
BACKUP_BEFORE = REPO / "outputs" / "PMART_PUML_before_split_2026-12-10.tar.gz"
TEST_FRACTION, SEED = 0.30, 42
MIN_GROUPS = 5            # a pattern needs >= 5 independent groups to be in the test set
MAX_PER_TEST_GROUP = 3    # at most 3 test models from the same group
GENERIC_NAME = 12         # class names declared in more models than this do not link models

GOF = ["Abstract Factory", "Builder", "Factory Method", "Prototype", "Singleton", "Adapter", "Bridge", "Composite",
       "Decorator", "Facade", "Flyweight", "Proxy", "Chain of Responsibility", "Command", "Interpreter", "Iterator",
       "Mediator", "Memento", "Observer", "State", "Strategy", "Template Method", "Visitor"]
KEY = {re.sub("[^a-z]", "", g.lower()): g for g in GOF}
DPD_DIRS = {"abstractfactory", "builder", "factorymethod", "prototype", "singleton"}
SYNTH_RE = re.compile(r'^\s*package\s+"Synth', re.MULTILINE)
DPD_RE = re.compile(r"^\s*package\s+dpd_jdt\b", re.MULTILINE)
ANNOTATION_RE = re.compile(r"^\s*'\s*(?:design pattern|dp role)\b.*$\n?", re.IGNORECASE | re.MULTILINE)
CLASS_RE = re.compile(r"^\s*(?:abstract\s+class|class|interface|enum)\s+(\w+)", re.MULTILINE)


def label_of(path: str) -> str | None:
    parts = path.split("/")
    folder, name = parts[-2], parts[-1][: -len(".puml")]
    if folder in DPD_DIRS:
        return None if name.startswith("non") else KEY[folder]
    if folder in ("Singleton", "Singleton.name"):
        return "Singleton"
    return KEY.get(re.sub("[^a-z]", "", re.split(r"[-_](?=[^-_]*$)", name)[0].lower()))


def fingerprint(text: str) -> str:
    kept = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("'")]
    return hashlib.sha256("\n".join(kept).encode()).hexdigest()


def read_sources() -> list[tuple[str, str]]:
    """(origin path, text) of every candidate file."""
    out = []
    with tarfile.open(BACKUP_BEFORE) as tar:
        for m in tar.getmembers():
            if m.isfile() and m.name.endswith(".puml") and "/puml_test/" not in m.name:
                out.append((f"backup:{m.name}", tar.extractfile(m).read().decode("utf-8", "replace")))
    archive = subprocess.run(["git", "archive", "HEAD", "PMART_PUML/knowledge_base", "PMART_PUML/test", "data"],
                             cwd=REPO, check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for m in tar.getmembers():
            if m.isfile() and m.name.endswith(".puml"):
                out.append((f"git:{m.name}", tar.extractfile(m).read().decode("utf-8", "replace")))
    for p in sorted((ROOT / "puml_test").glob("*/*.puml")):
        out.append((f"disk:{p.relative_to(REPO)}", p.read_text(encoding="utf-8", errors="replace")))
    return out


def build_pool():
    pool = {}
    for origin, text in read_sources():
        label = label_of(origin)
        if label is None or SYNTH_RE.search(text):
            continue
        classes = set(CLASS_RE.findall(text))
        if not classes:
            continue
        e = pool.setdefault(fingerprint(text), {"label": label, "origins": [], "text": text, "classes": classes,
                                                "source": "dpd_jdt" if DPD_RE.search(text) else "P-MARt"})
        assert e["label"] == label, (origin, e["origins"])
        e["origins"].append(origin)
        if ANNOTATION_RE.search(text) and not ANNOTATION_RE.search(e["text"]):
            e["text"] = text                                   # keep the annotated copy
    models = sorted(pool.values(), key=lambda e: sorted(e["origins"])[0])
    for fp, e in pool.items():
        e["fingerprint"] = fp[:16]
    return models


def make_groups(models):
    freq = Counter(c for m in models for c in m["classes"])
    parent = list(range(len(models)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner = {}
    for i, m in enumerate(models):
        for c in sorted(m["classes"]):
            if freq[c] > GENERIC_NAME:
                continue
            k = (m["label"], c)
            if k in owner:
                parent[find(i)] = find(owner[k])
            else:
                owner[k] = i
    groups = defaultdict(list)
    for i in range(len(models)):
        groups[find(i)].append(i)
    return [sorted(g) for g in groups.values()]


def file_name(m, used: set) -> str:
    names = [o.split("/")[-1] for o in sorted(m["origins"])]
    if m["source"] == "dpd_jdt":
        num = next((re.search(r"_(\d+)\.puml$", n).group(1) for n in names if re.search(r"_(\d+)\.puml$", n)), None)
        base = f"{m['label']}-jdt{num}" if num else f"{m['label']}-jdt{names[0][:-5]}"
    else:
        annotated = [o.split("/")[-1] for o in sorted(m["origins"]) if "knowledge_base" in o] or names
        base = annotated[0][:-5]
        lab, _, ident = base.rpartition("-")
        base = f"{m['label']}-{ident}" if lab and KEY.get(re.sub('[^a-z]', '', lab.lower())) else base
    name, k = f"{base}.puml", 2
    while name in used:
        name, k = f"{base}_{k}.puml", k + 1
    used.add(name)
    return name


def main(write: bool):
    models = build_pool()
    groups = make_groups(models)
    by_label = defaultdict(list)
    for g in groups:
        by_label[models[g[0]]["label"]].append(g)
    rng = random.Random(SEED)
    split = {}
    for label in sorted(by_label):
        gs = sorted(by_label[label], key=lambda g: sorted(models[g[0]]["origins"])[0])
        if len(gs) < MIN_GROUPS:
            for g in gs:
                for i in g:
                    split[i] = "train"
            continue
        rng.shuffle(gs)
        n_test = max(1, round(TEST_FRACTION * len(gs)))
        for gi, g in enumerate(gs):
            if gi < n_test:
                keep = set(rng.sample(g, min(MAX_PER_TEST_GROUP, len(g))))
                for i in g:
                    split[i] = "test" if i in keep else "dropped"
            else:
                for i in g:
                    split[i] = "train"
    group_id = {i: gid for gid, g in enumerate(groups) for i in g}

    table = Counter((models[i]["label"], s, models[i]["source"]) for i, s in split.items())
    ngroups = Counter(models[g[0]]["label"] for g in groups)
    print(f"{len(models)} real models in {len(groups)} groups")
    print(f"{'pattern':18s} groups | KB P-MARt dpd | test P-MARt dpd | dropped")
    for lab in sorted(ngroups):
        kb = [table[(lab, 'train', s)] for s in ('P-MARt', 'dpd_jdt')]
        te = [table[(lab, 'test', s)] for s in ('P-MARt', 'dpd_jdt')]
        dr = table[(lab, 'dropped', 'P-MARt')] + table[(lab, 'dropped', 'dpd_jdt')]
        print(f"{lab:18s} {ngroups[lab]:6d} | {sum(kb):3d} {kb[0]:6d} {kb[1]:3d} | {sum(te):4d} {te[0]:6d} {te[1]:3d} | {dr}")
    print("total KB", sum(v for k, v in table.items() if k[1] == "train"),
          "| test", sum(v for k, v in table.items() if k[1] == "test"))
    if not write:
        return

    backup = REPO / "outputs" / f"PMART_PUML_before_grouped_split_{time.strftime('%Y-%m-%d_%H%M%S')}.tar.gz"
    with tarfile.open(backup, "w:gz") as tar:
        for d in ("knowledge_base", "test", "split_manifest.csv"):
            tar.add(ROOT / d, arcname=f"PMART_PUML/{d}")
    print("backup:", backup.relative_to(REPO))
    for d in ("knowledge_base", "test"):
        for p in (ROOT / d).glob("*.puml"):
            p.unlink()
    used, rows = set(), []
    for i, m in enumerate(models):
        s = split[i]
        name = file_name(m, used) if s != "dropped" else ""
        if s == "train":
            (ROOT / "knowledge_base" / name).write_text(m["text"], encoding="utf-8")
        elif s == "test":
            text = ANNOTATION_RE.sub("", m["text"])
            assert not ANNOTATION_RE.search(text)
            (ROOT / "test" / name).write_text(text, encoding="utf-8")
        rows.append({"file": name, "label": m["label"], "split": s, "source": m["source"],
                     "group": f"g{group_id[i]:03d}", "fingerprint": m["fingerprint"],
                     "merged_from": " | ".join(sorted(m["origins"]))})
    with open(ROOT / "split_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["split"], r["label"], r["file"])))
    print("written:", sum(r["split"] == "train" for r in rows), "KB,", sum(r["split"] == "test" for r in rows), "test")


if __name__ == "__main__":
    main("--write" in sys.argv)
