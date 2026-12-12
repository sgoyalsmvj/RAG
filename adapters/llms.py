import logging, time

from google import genai
from dotenv import load_dotenv
import os
load_dotenv()
API_KEY = os.getenv('GEMINI_API_KEY')
client  = genai.Client(api_key=API_KEY)
model = "gemini-3.5-flash-lite"
log = logging.getLogger(__name__)


def answer(question, chunks):
    context = "\n\n---\n\n".join(chunks)
    prompt = (
        "Answer the question using only the context below. "
        "If the context does not contain the answer, say you don't know.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    log.info("Asking %s with %d chunks, prompt %d chars", model, len(chunks), len(prompt))
    start = time.perf_counter()
    try:
        response = client.models.generate_content(model=model, contents=prompt)
    except Exception:
        log.exception("LLM call to %s failed", model)
        raise
    log.info("LLM answered in %.0f ms, %d chars", (time.perf_counter() - start) * 1000, len(response.text or ""))
    return response.text


