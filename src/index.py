"""The vector index and the ways of refreshing it. Uses Qdrant in local mode, so there is no server to run."""
import time
import uuid

from langchain_ollama import OllamaEmbeddings
from qdrant_client import QdrantClient, models

EMBED_MODEL = "nomic-embed-text"
NAME = "handbook"


class Index:
    def __init__(self, embed=None):
        self.client = QdrantClient(":memory:")
        self._e = embed or OllamaEmbeddings(model=EMBED_MODEL)
        self.embedded = 0  # chunks sent to the embedding model, the main cost of a refresh
        size = len(self._e.embed_query("size"))
        self.client.create_collection(NAME, vectors_config=models.VectorParams(size=size, distance=models.Distance.COSINE))

    def put(self, docs: dict, version: str, unique: bool = False):
        """Embed and store every section. The id is document + section number, or a new one each time if unique."""
        rows = [(d, i, doc, text) for d, doc in docs.items() for i, text in enumerate(doc["sections"])]
        if not rows:
            return
        # nomic-embed-text expects these prefixes on documents and questions
        vecs = self._e.embed_documents([f"search_document: {doc['title']}\n{text}" for _, _, doc, text in rows])
        self.embedded += len(rows)
        self.client.upsert(NAME, [
            models.PointStruct(
                id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{d}#{i}" + (f"@{version}" if unique else ""))), vector=v,
                payload={"doc": d, "section": i, "title": doc["title"], "text": text, "updated": doc["updated"], "version": version})
            for (d, i, doc, text), v in zip(rows, vecs)])

    def drop(self, doc_ids):
        self.client.delete(NAME, points_selector=models.FilterSelector(filter=models.Filter(
            must=[models.FieldCondition(key="doc", match=models.MatchAny(any=list(doc_ids)))])))

    def points(self) -> list[dict]:
        return [p.payload for p in self.client.scroll(NAME, limit=10_000)[0]]

    def search(self, question: str, k: int = 4) -> list[dict]:
        v = self._e.embed_query(f"search_query: {question}")
        return [{**p.payload, "score": round(p.score, 3)} for p in self.client.query_points(NAME, query=v, limit=k).points]


def changed(before: dict, after: dict) -> dict:
    return {d: doc for d, doc in after.items() if before.get(d) != doc}


# Each method gets the index as it was before the edits, plus the old and new documents.
def append(ix, before, after):
    ix.put(changed(before, after), "new", unique=True)


def upsert(ix, before, after):
    ix.put(changed(before, after), "new")


def replace(ix, before, after):
    """Remove all of a changed document's chunks, then insert the new ones. Doesn't look for deleted documents."""
    new = changed(before, after)
    ix.drop(new)
    ix.put(new, "new")


def replace_and_sync(ix, before, after):
    """replace, plus: anything in the index that is no longer in the source gets removed."""
    replace(ix, before, after)
    gone = {p["doc"] for p in ix.points()} - set(after)
    if gone:
        ix.drop(gone)


def rebuild(ix, before, after):
    ix.drop({p["doc"] for p in ix.points()})
    ix.put(after, "new")


METHODS = {"append": append, "append_prompt": append, "upsert": upsert, "upsert_prompt": upsert, "replace": replace, "replace_and_sync": replace_and_sync, "rebuild": rebuild}


def refreshed(method: str, before: dict, after: dict, embed=None) -> tuple[Index, dict]:
    ix = Index(embed)
    ix.put(before, "old")
    ix.embedded, t = 0, time.perf_counter()
    METHODS[method](ix, before, after)
    return ix, {"method": method, "embedded": ix.embedded, "seconds": round(time.perf_counter() - t, 2), **leftovers(ix, after)}


def leftovers(ix, after) -> dict:
    """Count chunks whose text is not in the current documents."""
    now = {(d, s) for d, doc in after.items() for s in doc["sections"]}
    stale = [p for p in ix.points() if (p["doc"], p["text"]) not in now]
    return {"chunks": len(ix.points()), "stale_chunks": len(stale), "stale_docs": len({p["doc"] for p in stale})}
