import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from adapters.llms import answer
from adapters.retrivers import retrive

router = APIRouter()
log = logging.getLogger(__name__)


class Query(BaseModel):
    question: str


# plain def: retrieval and the LLM call block, so FastAPI runs it in a thread
@router.post("/query")
def query(query: Query):
    if not query.question.strip():
        raise HTTPException(400, "Question is empty")
    log.info("Question: %r", query.question)
    chunks = retrive(query.question)
    if not chunks:
        raise HTTPException(404, "No documents indexed yet, POST /document first")
    return {"answer": answer(query.question, chunks), "sources": chunks}
