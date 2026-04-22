from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


@dataclass(frozen=True, slots=True)
class RetrievedChunk:
    source: str
    text: str
    score: float


def _chunk_text(text: str, *, max_chars: int = 900) -> list[str]:
    """
    Break long documents into smaller chunks for retrieval.

    Student note:
    Real RAG systems do fancy chunking + embeddings. For a class project,
    this "paragraph chunking" keeps it simple but still demonstrates
    the key idea: retrieve relevant context BEFORE generating an answer.
    """
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buf: list[str] = []
    size = 0
    for p in paras:
        if size + len(p) + 2 > max_chars and buf:
            chunks.append("\n\n".join(buf).strip())
            buf = [p]
            size = len(p)
        else:
            buf.append(p)
            size += len(p) + 2
    if buf:
        chunks.append("\n\n".join(buf).strip())
    return [c for c in chunks if c]


class LocalRAGIndex:
    """
    Lightweight retrieval index using TF-IDF.

    Student note:
    This is intentionally offline + deterministic (no API key needed),
    so the retrieval part always runs reproducibly for grading.
    """

    def __init__(self, docs_dir: str | Path):
        self.docs_dir = Path(docs_dir)
        self._vectorizer = TfidfVectorizer(stop_words="english")
        self._chunks: list[tuple[str, str]] = []  # (source, text)
        self._matrix = None

    def build(self) -> None:
        if not self.docs_dir.exists():
            raise FileNotFoundError(f"Knowledge directory not found: {self.docs_dir}")

        chunks: list[tuple[str, str]] = []
        for path in sorted(self.docs_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for c in _chunk_text(text):
                chunks.append((path.name, c))

        if not chunks:
            raise ValueError(f"No .md docs found in {self.docs_dir}")

        self._chunks = chunks
        corpus = [c[1] for c in chunks]
        self._matrix = self._vectorizer.fit_transform(corpus)

    def search(self, query: str, *, top_k: int = 4) -> list[RetrievedChunk]:
        if self._matrix is None or not self._chunks:
            self.build()

        q = (query or "").strip()
        if not q:
            return []

        q_vec = self._vectorizer.transform([q])
        # cosine similarity for TF-IDF: normalize dot product
        scores = (self._matrix @ q_vec.T).toarray().ravel()

        k = min(int(top_k), len(scores))
        idx = np.argsort(scores)[::-1][:k]

        results: list[RetrievedChunk] = []
        for i in idx:
            source, text = self._chunks[int(i)]
            results.append(RetrievedChunk(source=source, text=text, score=float(scores[int(i)])))
        return results

