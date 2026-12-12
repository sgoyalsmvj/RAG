import json, logging, os

import numpy as np
from sentence_transformers import SentenceTransformer

try:
    from adapters.chunkers import chunk  # imported from the project root
except ModuleNotFoundError:
    from chunkers import chunk  # run directly: python adapters/embedders.py

log = logging.getLogger(__name__)
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def embed(source, rebuild=False):
    name = os.path.splitext(os.path.basename(source))[0]
    folder = f"index/{name}"
    vecs_file, texts_file = f"{folder}/vecs.npy", f"{folder}/chunks.json"

    # shortcut: edits to source are not detected, delete the folder to rebuild
    if not rebuild and os.path.exists(vecs_file) and os.path.exists(texts_file):
        with open(texts_file, encoding="utf-8") as f:
            chunks, vecs = json.load(f), np.load(vecs_file)
        log.info("Loaded cached index %s: %d chunks", folder, len(chunks))
        return chunks, vecs

    log.info("Building index for %s", source)
    chunks = chunk(source)
    vecs = model.encode(chunks)
    os.makedirs(folder, exist_ok=True)
    np.save(vecs_file, vecs)
    with open(texts_file, "w", encoding="utf-8") as f:
        json.dump(chunks, f)
    log.info("Saved index %s: %d chunks, vectors %s", folder, len(chunks), vecs.shape)
    return chunks, vecs

def embed_query(query):
    embedded_query = model.encode([query])
    return embedded_query

