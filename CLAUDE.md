You are helping me build a reproducible experimental pipeline for a research paper on GoF design pattern detection (DPD) in UML models using LLMs. The UML models are PlantUML files that were reverse-engineered from the Java systems in P-MARt with Papyrus Designer, then annotated with design pattern knowledge.

I need to compare three families of configurations on the same held-out test set:

- LLM only (baseline): the unannotated test PlantUML model goes straight to the LLM, with no retrieval.
- RAG (no preprocessing): retrieve the top-k most similar annotated PlantUML models from a vector index built over the raw PlantUML text, then give them to the LLM as context.
- RAG + preprocessing: same as 2, except that before embedding, each PlantUML model (KB and query alike) is turned into a normalized structured text representation. There are four variants, which I need to compare as an ablation:
roles: extract design pattern roles (stereotypes/role annotations)
classes_interfaces: extract class and interface declarations (kind, name, abstract or not, key attributes and operations)
relations: turn relationships into normalized textual triples (e.g., ConcreteObserver REALIZES Observer)
all: all three steps combined


All data for knowledge_base and test are located in PMART_PUML folder.
