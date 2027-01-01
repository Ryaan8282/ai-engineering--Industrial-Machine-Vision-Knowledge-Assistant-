"""Topic 7: find the passages that can answer a question.

Two searches run on the same 435 approved chunks:
    embedding  compares meaning   (all-MiniLM-L6-v2 vectors stored in Chroma)
    keyword    compares words     (BM25)
    hybrid     joins the two ranked lists (reciprocal rank fusion)

Example:
    from src.retriever import search
    search("Why are ring lights popular?")["top_ids"]
"""
import hashlib
import json
import re
import time
from functools import lru_cache

from src.ai_service import APPROVED, CORPUS, ROOT, read_json

CONFIG = read_json("config/week7_v2_config.json")
INDEX, SETTINGS = CONFIG["index"], CONFIG["retrieval"]
METHODS = ("keyword", "embedding", "hybrid")

# Topic 4 condition C1: reference lists and back matter never enter the index
CHUNK_IDS = [i for i in CORPUS if i not in set(APPROVED["blocked_record_ids"])]
COMMON_WORDS = set("a an the is are was be of in on to and or for from with by at as it its this that we i you "
                   "what which why how when who does do did can would into than".split())


def neighbour(record_id, step):
    """ID of the chunk just before (-1) or after (+1) in the same paper, or None if it is not approved."""
    source, number = record_id.rsplit("-", 1)
    other = f"{source}-{int(number) + step:05d}"
    return other if other in set(CHUNK_IDS) else None


def expand(text):
    """Write abbreviations in full, for example AVI -> automated visual inspection."""
    return re.sub(r"\b[A-Z]{2,4}\b", lambda m: INDEX["abbreviations"].get(m.group(), m.group()), text)


def search_text(record_id):
    """Text used for the embedding only: the chunk plus a little of its neighbours, because chunks can end
    in the middle of a sentence. The model always receives the original chunk."""
    size = INDEX["overlap_chars"]
    before, after = neighbour(record_id, -1), neighbour(record_id, 1)
    parts = [CORPUS[before]["text"][-size:] if before else "", CORPUS[record_id]["text"],
             CORPUS[after]["text"][:size] if after else ""]
    return expand(" ".join(parts))


def words(text):
    return [w.rstrip("s") for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in COMMON_WORDS]


@lru_cache(maxsize=1)
def vector_index():
    """Open the Chroma index. It is built the first time, or again if the corpus or settings changed."""
    import chromadb
    from chromadb.config import Settings
    from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
    client = chromadb.PersistentClient(path=str(ROOT / INDEX["directory"]),
                                       settings=Settings(anonymized_telemetry=False))
    settings = json.dumps([APPROVED["corpus_sha256"], CHUNK_IDS, INDEX])
    name = "chunks-" + hashlib.sha256(settings.encode()).hexdigest()[:16]
    collection = client.get_or_create_collection(
        name, embedding_function=ONNXMiniLM_L6_V2(preferred_providers=["CPUExecutionProvider"]),
        configuration={"hnsw": {"space": "cosine"}})
    if collection.count() != len(CHUNK_IDS):
        collection.upsert(ids=CHUNK_IDS, documents=[search_text(i) for i in CHUNK_IDS])
    return collection


@lru_cache(maxsize=1)
def keyword_index():
    from rank_bm25 import BM25Okapi
    return BM25Okapi([words(expand(CORPUS[i]["text"])) for i in CHUNK_IDS])


def embedding_search(question):
    """Return (ranked IDs, similarity of the best chunk)."""
    found = vector_index().query(query_texts=[expand(question)], n_results=SETTINGS["candidates"])
    return found["ids"][0], 1 - found["distances"][0][0]


def keyword_search(question):
    scores = keyword_index().get_scores(words(expand(question)))
    order = sorted(range(len(CHUNK_IDS)), key=lambda n: -scores[n])
    return [CHUNK_IDS[n] for n in order[:SETTINGS["candidates"]]]


def join_rankings(*rankings):
    """Reciprocal rank fusion: a chunk scores 1 / (60 + rank) in each list, and the scores are added."""
    scores = {}
    for ranking in rankings:
        for rank, record_id in enumerate(ranking, start=1):
            scores[record_id] = scores.get(record_id, 0) + 1 / (SETTINGS["rrf_constant"] + rank)
    return sorted(scores, key=lambda i: -scores[i])


def search(question, method=None):
    """Find the evidence for one question."""
    start = time.perf_counter()
    method = method or SETTINGS["promoted_method"]
    by_meaning, similarity = embedding_search(question)
    ranked = {"embedding": lambda: by_meaning, "keyword": lambda: keyword_search(question),
              "hybrid": lambda: join_rankings(by_meaning, keyword_search(question))}[method]()
    top = ranked[:SETTINGS["top_k"]]
    # The best passages also bring the chunk that follows them, which often finishes the sentence
    following = [neighbour(i, 1) for i in top[:SETTINGS["next_chunks_added"]]]
    evidence = sorted(set(top) | {i for i in following if i})
    return {"method": method, "ranked_ids": ranked, "top_ids": top, "evidence_ids": evidence,
            "top_similarity": round(similarity, 3), "seconds": round(time.perf_counter() - start, 3)}
