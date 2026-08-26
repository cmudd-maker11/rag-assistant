"""Tiny web server: serves the chat page and one /ask endpoint.
The page knows only this contract: POST /ask {question} -> {answer, sources}."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import ask

app = FastAPI()
WEB_DIR = Path(__file__).parent / "web"


class Question(BaseModel):
    question: str


@app.post("/ask")
def ask_endpoint(q: Question):
    try:
        return ask.answer(q.question)
    except Exception as e:  # TEMP debug: surface the real error, remove after fixing
        import traceback
        return {"answer": f"[debug] {type(e).__name__}: {e}", "sources": [],
                "trace": traceback.format_exc()[-1800:]}


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")


app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
