
from uuid import uuid4

from src.library_service import (
    save_paper,
    get_paper,
    delete_paper
)

from src.collection_service import (
    create_collection,
    get_collections,
    update_collection,
    add_paper_to_collection,
    get_collection_papers,
    remove_paper_from_collection,
    delete_collection
)


collection_id = None
paper_id = None

try:

    # TEST 1: Create collection
    collection = create_collection(
        f"Test Collection {uuid4()}",
        "ResearchOS collection test"
    )

    collection_id = collection["id"]

    assert collection_id is not None

    print("TEST 1 PASSED: Collection created")


    # TEST 2: Retrieve collections
    collections = get_collections()

    assert any(
        c["id"] == collection_id
        and c["paper_count"] == 0
        for c in collections
    )

    print("TEST 2 PASSED: Empty collection retrieved")


    # TEST 3: Update collection
    updated = update_collection(
        collection_id,
        f"Updated Collection {uuid4()}",
        "Updated description"
    )

    assert updated["description"] == "Updated description"

    print("TEST 3 PASSED: Collection updated")


    # Create a temporary research paper
    paper = save_paper({
        "id": f"test-{uuid4()}",
        "title": "Collection Test Paper",
        "year": 2026,
        "journal": "Test Journal",
        "citations": 0
    })

    paper_id = paper["id"]


    # TEST 4: Add paper
    added = add_paper_to_collection(
        collection_id,
        paper_id
    )

    assert added is not None

    print("TEST 4 PASSED: Paper added to collection")


    # TEST 5: Retrieve collection papers
    papers = get_collection_papers(collection_id)

    assert any(
        p["id"] == paper_id
        for p in papers
    )

    print("TEST 5 PASSED: Collection papers retrieved")


    # TEST 6: Prevent duplicate membership
    duplicate = add_paper_to_collection(
        collection_id,
        paper_id
    )

    assert duplicate is None

    print("TEST 6 PASSED: Duplicate membership prevented")


    # TEST 7: Verify paper count
    collections = get_collections()

    assert any(
        c["id"] == collection_id
        and c["paper_count"] == 1
        for c in collections
    )

    print("TEST 7 PASSED: Paper count verified")


    # TEST 8: Remove paper from collection
    assert remove_paper_from_collection(
        collection_id,
        paper_id
    )

    assert not get_collection_papers(collection_id)
    assert get_paper(paper_id) is not None

    print("TEST 8 PASSED: Paper removed from collection")


    # TEST 9: Delete collection
    add_paper_to_collection(collection_id, paper_id)

    assert delete_collection(collection_id)

    assert not get_collection_papers(collection_id)
    assert get_paper(paper_id) is not None

    print("TEST 9 PASSED: Collection deleted safely")

    print("\nAll collection tests passed!")


finally:

    if collection_id is not None:
        delete_collection(collection_id)

    if paper_id is not None:
        delete_paper(paper_id)
