"""Ekstraktor: serwis HTTP dostępny tylko w sieci Docker (http://extractor:8000).

Na razie tylko GET /health. Pobieranie treści artykułów jest w planie.
"""
from fastapi import FastAPI

VERSION = "0.1.0"

app = FastAPI(title="extractor", version=VERSION)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": VERSION}
