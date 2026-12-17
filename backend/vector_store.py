from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from config import VECTORS, MAX_DISTANCE

store = Chroma(
    collection_name="pdfs",
    persist_directory=str(VECTORS),
    embedding_function=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2"),
    collection_metadata={"hnsw:space": "cosine"},
)

def add(chunks):
    for i in range(0, len(chunks), 500):
        store.add_documents(chunks[i:i + 500])

def search(question, user_id, k=5):
    """Only this user's chunks, and only those close enough in meaning."""
    hits = store.similarity_search_with_score(question, k=k, filter={"user_id": user_id})
    return [doc for doc, distance in hits if distance <= MAX_DISTANCE]

def chunks_of(doc_id):
    got = store.get(where={"doc_id": doc_id})
    return sorted(zip(got["metadatas"], got["documents"]), key=lambda x: x[0]["page"])

def remove(doc_id):
    store._collection.delete(where={"doc_id": doc_id})
