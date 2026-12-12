import glob, json, logging, os

import numpy as np

try:
    from adapters.embedders import embed_query  # imported from the project root
except ModuleNotFoundError:
    from embedders import embed_query  # run directly: python adapters/retrivers.py

log = logging.getLogger(__name__)


def retrive(query, k=5):
    # shortcut: reloads every index from disk per query, cache in memory if it gets slow
    chunks, vecs = [], []
    for folder in glob.glob("index/*/"):
        with open(os.path.join(folder, "chunks.json"), encoding="utf-8") as f:
            chunks += json.load(f)
        vecs.append(np.load(os.path.join(folder, "vecs.npy")))
    if not chunks:
        log.warning("No indexes found in index/")
        return []

    vecs = np.vstack(vecs)
    q = embed_query(query)[0]
    # cosine similarity
    scores = vecs @ q / (np.linalg.norm(vecs, axis=1) * np.linalg.norm(q))
    top = np.argsort(scores)[::-1][:k]
    log.info("Retrieved %d of %d chunks, scores %s", len(top), len(chunks),
             [round(float(scores[i]), 3) for i in top])
    return [chunks[i] for i in top]

