"""Tiny web server: serves the chat page and one /ask endpoint.
The page knows only this contract: POST /ask {question} -> {answer, sources}."""
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import ask
import config

app = FastAPI()
WEB_DIR = Path(__file__).parent / "web"

# The widget runs on a client's own domain, so the browser calls this API
# cross-origin. Only the sites we actually ship get a grant.
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class Question(BaseModel):
    question: str
    corpus: Optional[str] = None


@app.post("/ask")
def ask_endpoint(q: Question):
    corpus = q.corpus or config.DEFAULT_CORPUS
    if corpus not in config.CORPORA:
        raise HTTPException(status_code=400, detail=f"Unknown corpus '{corpus}'.")
    return ask.answer(q.question, corpus=corpus)


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")


app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
