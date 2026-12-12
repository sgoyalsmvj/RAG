import logging, os, time
from logging.handlers import RotatingFileHandler

import uvicorn
from fastapi import FastAPI, Request

from apis import documents, query

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[
        RotatingFileHandler("logs/app.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("rag")

app = FastAPI()


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("%s %s failed", request.method, request.url.path)
        raise
    log.info("%s %s -> %s in %.0f ms", request.method, request.url.path,
             response.status_code, (time.perf_counter() - start) * 1000)
    return response

app.include_router(documents.router)
app.include_router(query.router)

if __name__ == "__main__":
    uvicorn.run(app, log_config=None)  # None: uvicorn logs go to the same file
