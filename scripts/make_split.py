"""Build the 70/30 train/test split over the 11 focus GoF patterns (run once, from the repository root).

Pool   : all REAL P-MARt models (not "Synth*") from PMART_PUML/knowledge_base/ and PMART_PUML/test/ whose label
         is one of the 11 focus patterns. Annotated and unannotated copies of the same model (same fingerprint =
         SHA-256 of the non-comment lines, e.g. "X-77" / "X-77y", or a KB copy of a test model) are merged into
         ONE model, so a model can never be in both splits. The annotated copy is kept when there is one.
         Models without any declared class are dropped.
Groups : P-MARt ships some micro-architectures twice, "X-<id>" and a reduced re-export "X-<id>y" (different
         content, so the fingerprint does not merge them). All models with the same pattern and base id form ONE
         group, and the split is done on groups, so the two variants are always on the same side. In the test
         split only one model per group is kept (the non-"y" one), so no micro-architecture is counted twice.
Split  : stratified by pattern, seed 42, n_test = round(0.30 * n_groups) per pattern (at least 1 when n >= 2).
         The split is fixed before any LLM run and is not tuned on results.
Output : train -> PMART_PUML/knowledge_base/  (annotated when available)
         test  -> PMART_PUML/test/            (annotations removed)
         PMART_PUML/split_manifest.csv lists every model, its split and the original files it was merged from.
Synthetic models: the synthetic KB models (-S, -G) of the 11 patterns stay in knowledge_base/ (training data
only). Synthetic test models (-T, -H) and every model of another pattern are deleted; the synthetic test models
were solved at 99-100% by the LLM alone and only inflated accuracy.
A backup of the folders before the split is in outputs/PMART_PUML_before_split_2026-12-10.tar.gz.
"""
import csv
import hashlib
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "PMART_PUML"
FOCUS = ["Abstract Factory", "Adapter", "Singleton", "Template Method", "Strategy", "State", "Iterator", "Command",
         "Visitor", "Proxy", "Factory Method"]
ALIASES = {"FactoryMethod": "Factory Method", "TemplateMethod": "Template Method", "AbstractFactory": "Abstract Factory"}
TEST_FRACTION, SEED = 0.30, 42
SYNTH_RE = re.compile(r'^\s*package\s+"Synth', re.MULTILINE)
ANNOTATION_RE = re.compile(r"^\s*'\s*(?:design pattern|dp role)\b.*$\n?", re.IGNORECASE | re.MULTILINE)
CLASS_RE = re.compile(r"^\s*(?:abstract\s+class|class|interface|enum)\s+\w", re.MULTILINE)


def label_of(name: str) -> str:
    lab = name[:-len(".puml")].rsplit("-", 1)[0].strip()
    return ALIASES.get(lab, lab)


def group_of(name: str) -> str:
    """'Template Method-118 y.puml' and 'Template Method-118.puml' -> 'Template Method-118'."""
    return re.sub(r"\s*y$", "", f"{label_of(name)}-{name[:-len('.puml')].rsplit('-', 1)[1]}")


def fingerprint(text: str) -> str:
    kept = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("'")]
    return hashlib.sha256("\n".join(kept).encode()).hexdigest()


def main():
    files = [p for d in ("knowledge_base", "test") for p in sorted((ROOT / d).glob("*.puml"))]
    pool, delete = {}, []
    for p in files:
        text = p.read_text(encoding="utf-8", errors="replace")
        label, synthetic = label_of(p.name), bool(SYNTH_RE.search(text))
        if label not in FOCUS or (synthetic and p.parent.name == "test"):
            delete.append(p)
            continue
        if synthetic:                                    # synthetic KB model of a focus pattern: unchanged
            continue
        delete.append(p)                                 # real models are rewritten into their split folder below
        annotated = bool(ANNOTATION_RE.search(text))
        m = pool.setdefault(fingerprint(text), {"label": label, "sources": [], "text": None, "name": None,
                                                "annotated": False, "n_classes": len(CLASS_RE.findall(text))})
        assert m["label"] == label, (p, m["label"])
        m["sources"].append(f"{p.parent.name}/{p.name}")
        # keep the annotated copy; among equals prefer a name without the "y" suffix, then the first in sort order
        better = (annotated, not p.stem.endswith("y")) > (m["annotated"], not (m["name"] or "y.puml")[:-5].endswith("y"))
        if m["text"] is None or better:
            canonical = f"{label}-{p.stem.rsplit('-', 1)[1]}.puml"
            m.update(text=text, annotated=annotated, name=canonical)

    models = [m for m in pool.values() if m["n_classes"] > 0]
    dropped_empty = [m for m in pool.values() if m["n_classes"] == 0]
    names = [m["name"] for m in models]
    assert len(names) == len(set(names)), "file name collision"

    groups = {}
    for m in models:
        m["group"] = group_of(m["name"])
        groups.setdefault(m["group"], []).append(m)
    for label in FOCUS:
        keys = sorted(g for g, ms in groups.items() if ms[0]["label"] == label)
        random.Random(f"{SEED}|{label}").shuffle(keys)
        n_test = max(1, int(TEST_FRACTION * len(keys) + 0.5)) if len(keys) >= 2 else 0
        for i, g in enumerate(keys):
            members = sorted(groups[g], key=lambda m: (m["name"][:-5].endswith("y"), m["name"]))
            for j, m in enumerate(members):
                # test: keep one model per micro-architecture (the non-"y" one); its "y" variant is dropped
                m["split"] = ("test" if j == 0 else "dropped_variant") if i < n_test else "train"
    dropped_variants = [m for m in models if m["split"] == "dropped_variant"]
    models = [m for m in models if m["split"] != "dropped_variant"]

    for p in delete:
        p.unlink()
    for m in models:
        if m["split"] == "train":
            (ROOT / "knowledge_base" / m["name"]).write_text(m["text"], encoding="utf-8")
        else:
            (ROOT / "test" / m["name"]).write_text(ANNOTATION_RE.sub("", m["text"]), encoding="utf-8")

    with (ROOT / "split_manifest.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "label", "split", "group", "annotated_source", "fingerprint", "merged_from"])
        for m in sorted(models + dropped_variants, key=lambda m: (m["label"], m["split"], m["name"])):
            w.writerow([m["name"], m["label"], m["split"], m["group"], m["annotated"], fingerprint(m["text"])[:16],
                        " | ".join(m["sources"])])
        for m in dropped_empty:
            w.writerow([m["name"], m["label"], "dropped_empty", "", m["annotated"], "", " | ".join(m["sources"])])

    print(f"real models: {len(models)} (+{len(dropped_empty)} empty, {len(dropped_variants)} test-side 'y' variants dropped)"
          f" | {len(groups)} micro-architectures | deleted files: {len(delete)}")
    print(f"{'pattern':<18}{'train':>6}{'test':>6}")
    for label in FOCUS:
        tr = sum(m["label"] == label and m["split"] == "train" for m in models)
        te = sum(m["label"] == label and m["split"] == "test" for m in models)
        print(f"{label:<18}{tr:>6}{te:>6}")
    tr = sum(m["split"] == "train" for m in models)
    print(f"{'total':<18}{tr:>6}{len(models) - tr:>6}   ({(len(models) - tr) / len(models):.1%} test)")


if __name__ == "__main__":
    main()
