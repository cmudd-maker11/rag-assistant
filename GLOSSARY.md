# RAG in Plain Language

**Document / corpus.** A document is one file. A corpus is the whole set of documents the assistant answers from. Swap the corpus and you have a different assistant.

**Chunk.** A small piece of a document (a paragraph or few sentences). We split documents into chunks so we can hand Claude the one passage that answers a question, not a whole file. Retrieval also works better on small pieces.

**Embedding / vector.** A list of numbers that captures the *meaning* of a piece of text. Text with similar meaning produces similar numbers, so "find the passage that means the same thing as this question" becomes "find the nearest numbers." Think GPS coordinates for meaning. "Embedding" and "vector" mean the same thing.

**Why numbers instead of the raw text?** A computer can't see meaning in text — to it, text is just characters. Keyword matching misses "are quotes free?" vs "estimates at no cost" because they share no words. Turning meaning into numbers lets the computer measure how similar two things are, which raw text can't do.

**Voyage.** The AI model that turns text into embeddings. It measures meaning. It does not chat. We use the same Voyage model on both the stored chunks and the incoming question so their numbers are comparable.

**Supabase (pgvector / vecs).** Where the chunks and their vectors are stored, and what finds the nearest ones fast. Two jobs: store them so we compute the vectors only once, and search them (nearest-neighbor) quickly even at scale.

**Retrieval / top-k / similarity.** Retrieval is the "find the relevant chunks" step. Top-k is how many we pull back (we use 4). Similarity is how close two vectors are; below a floor, we treat it as "not in the docs."

**Claude.** Writes the final answer — but only from the retrieved chunks, citing sources, and admitting when the answer isn't there. That last part is what makes it trustworthy.

**Grounding / hallucination.** Grounding means forcing the answer to come from the provided passages. Hallucination is when an AI makes something up. Grounding plus "say I don't know" is how RAG fights hallucination.

**RAG (retrieval-augmented generation).** The whole pattern: retrieve the relevant passages, then have the model generate an answer from them. It's how most "chat with your documents" products work.
