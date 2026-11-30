"""Phase 2 (orchestration): question -> grounded, cited answer.
If retrieval finds nothing relevant, we return the honest fallback WITHOUT
calling Claude — so the assistant can't fabricate an answer."""
import anthropic
import config
from retrieve import retrieve

_client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

SYSTEM = (
    "You answer questions using ONLY the provided context passages. "
    "After each fact you use, cite the source file name in parentheses, e.g. (faq.md). "
    "If the answer is not contained in the context, your entire reply must be "
    "this one sentence and nothing else: \"I don't have that in the documents.\" "
    "Do not add an explanation, an apology, or a suggestion after it. "
    "Do not use outside knowledge and do not guess. "
    "Write in plain conversational prose, the way a helpful person would answer out loud. "
    "Do not use markdown: no headings, no bullet points, no bold, no asterisks or pound signs. "
    "Do not use em-dashes. "
    "Keep it short, usually two to four sentences."
)

FALLBACK = "I don't have that in the documents."


def system_prompt(corpus):
    """The shared prompt, plus this client's own rules if it has any."""
    rule = config.CORPUS_RULES.get(corpus)
    return f"{SYSTEM} {rule}" if rule else SYSTEM


def answer(question, corpus=None):
    corpus = corpus or config.DEFAULT_CORPUS
    chunks = retrieve(question, corpus=corpus)
    if not chunks:
        return {"answer": FALLBACK, "sources": []}

    context = "\n\n".join(f"[Source: {c['source']}]\n{c['content']}" for c in chunks)
    user_message = f"Context:\n{context}\n\nQuestion: {question}"

    response = _client.messages.create(
        model=config.ANSWER_MODEL,
        max_tokens=1024,
        system=system_prompt(corpus),
        messages=[{"role": "user", "content": user_message}],
    )
    text = "".join(block.text for block in response.content if block.type == "text")
    sources = sorted({c["source"] for c in chunks})
    return {"answer": text, "sources": sources}
