import logging, shutil
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from adapters.embedders import embed
from adapters.extractors import extractor

DOCS = Path("docs")

router = APIRouter()
log = logging.getLogger(__name__)


# plain def: extraction and embedding are blocking work, so FastAPI runs it in a thread
@router.post("/document")
def document(file: UploadFile):
    # basename only: a client-sent name like "../main.py" must not escape docs/
    name = Path(file.filename or "").name
    path = DOCS / name
    if path.suffix.lower() not in (".txt", ".pdf"):
        log.warning("Rejected upload %r", file.filename)
        raise HTTPException(400, "Only .txt and .pdf files are supported")

    DOCS.mkdir(exist_ok=True)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    log.info("Saved upload %s", path)

    text_path = path.with_suffix(".txt")
    if path.suffix.lower() == ".pdf":
        extractor(path, text_path)

    # rebuild: a re-upload with the same name must replace the old index
    chunks, _ = embed(str(text_path), rebuild=True)
    log.info("Indexed %s: %d chunks", name, len(chunks))
    return {"document": name, "chunks": len(chunks)}
