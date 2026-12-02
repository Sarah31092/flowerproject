import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from backend.services.vector_store import FlowerStore


def main() -> None:
    store = FlowerStore()
    flowers = store.list_flowers(limit=None)
    if not flowers:
        raise SystemExit("꽃 데이터가 비어 있어 기존 인덱스를 유지합니다.")

    old_ids = set(store.collection.get(include=[])["ids"])
    ids = [f"flower-{i}" for i in range(len(flowers))]
    store.collection.upsert(
        ids=ids,
        documents=[flower["description"] for flower in flowers],
        metadatas=[{
            "name": flower["name"],
            "type": flower["type"],
            "language": flower["language"],
            "meaning": flower["meaning"],
            "color": flower["color"],
            "origin": flower["origin"],
            "season": flower["season"],
        } for flower in flowers],
    )
    stale_ids = old_ids.difference(ids)
    if stale_ids:
        store.collection.delete(ids=sorted(stale_ids))
    print(f"{len(flowers)}개의 꽃 데이터를 ChromaDB에 저장했습니다.")


if __name__ == "__main__":
    main()
