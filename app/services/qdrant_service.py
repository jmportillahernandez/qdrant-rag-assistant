from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from app.config import settings

client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)


def ensure_collection(vector_size: int):
    collections = [c.name for c in client.get_collections().collections]

    if settings.QDRANT_COLLECTION not in collections:
        client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )


def upsert_chunks(points: list[dict], vector_size: int):
    ensure_collection(vector_size)

    qdrant_points = [
        PointStruct(
            id=point["id"],
            vector=point["vector"],
            payload=point["payload"],
        )
        for point in points
    ]

    client.upsert(
        collection_name=settings.QDRANT_COLLECTION,
        points=qdrant_points,
    )


def build_filter(department=None, branch=None, document_type=None):
    conditions = []

    if department:
        conditions.append(
            FieldCondition(key="department", match=MatchValue(value=department))
        )

    if branch:
        conditions.append(
            FieldCondition(key="branch", match=MatchValue(value=branch))
        )

    if document_type:
        conditions.append(
            FieldCondition(key="document_type", match=MatchValue(value=document_type))
        )

    if not conditions:
        return None

    return Filter(must=conditions)


def search_similar(query_vector: list[float], top_k: int = 5, department=None, branch=None, document_type=None):
    query_filter = build_filter(
        department=department,
        branch=branch,
        document_type=document_type,
    )

    results = client.search(
        collection_name=settings.QDRANT_COLLECTION,
        query_vector=query_vector,
        query_filter=query_filter,
        limit=top_k,
    )

    return results