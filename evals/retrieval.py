"""Retrieval eval. Run from the project root: python -m evals.retrieval

Labels each question with the chunk(s) holding its evidence quote, saves that
to eval_set.json as "chunks", then ranks every chunk with retrive() and reports
hit@1/3/5 and MRR.
"""
import json, re

from adapters.retrivers import retrive

EVAL_SET = "evals/eval_set.json"
RESULTS = "evals/retrieval_results.json"
INDEXES = {
    "dedup": "index/IEEE_for_journals_template_with_bibtex_example_files_included__1_ (2)",
    "battery": "index/Revolutionizing_Soil_Nutrient_Detection__A_Comprehensive_Review_of_Advanced_NPK_Sensors_from_Conventional_to_Modern_Technology",
}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()  # PDF text breaks lines mid-sentence


def main():
    questions = json.load(open(EVAL_SET, encoding="utf-8"))
    chunk_id = {}  # chunk text -> "source#index"
    chunks = {}
    for source, folder in INDEXES.items():
        chunks[source] = json.load(open(f"{folder}/chunks.json", encoding="utf-8"))
        for i, c in enumerate(chunks[source]):
            chunk_id[c] = f"{source}#{i}"

    missing, results = [], []
    for q in questions:
        if not q["evidence"]:  # unanswerable: nothing to retrieve
            q["chunks"] = []
            continue
        q["chunks"] = [f"{q['source']}#{i}" for i, c in enumerate(chunks[q["source"]])
                       if any(norm(e) in norm(c) for e in q["evidence"])]
        if not q["chunks"]:
            missing.append(q["id"])
            continue
        ranking = [chunk_id[c] for c in retrive(q["question"], k=len(chunk_id))]
        rank = min(ranking.index(c) + 1 for c in q["chunks"])
        results.append({"id": q["id"], "question": q["question"], "gold": q["chunks"],
                        "rank": rank, "top5": ranking[:5]})

    assert not missing, f"evidence not found in any chunk (rechunked?) for ids {missing}"
    json.dump(questions, open(EVAL_SET, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    json.dump(results, open(RESULTS, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    n = len(results)
    for r in sorted(results, key=lambda r: -r["rank"]):
        print(f"rank {r['rank']:>3}  #{r['id']:<3} {r['question'][:70]}")
    for k in (1, 3, 5):
        print(f"hit@{k}: {sum(r['rank'] <= k for r in results) / n:.0%}")
    print(f"MRR:   {sum(1 / r['rank'] for r in results) / n:.3f}  ({n} questions, {len(chunk_id)} chunks)")


if __name__ == "__main__":
    main()
