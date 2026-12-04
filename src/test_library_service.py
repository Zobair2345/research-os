
from uuid import uuid4

from src.library_service import (
    save_paper,
    get_saved_papers,
    get_paper,
    update_reading_status,
    delete_paper
)


# Create a unique test paper
test_paper = {
    "id": f"test-{uuid4()}",
    "title": "ResearchOS Database Test",
    "year": 2026,
    "journal": "Test Journal",
    "doi": None,
    "pdf_url": None,
    "citations": 0
}


# TEST 1: Save paper
saved = save_paper(test_paper)
paper_id = saved["id"]

try:

    assert saved["title"] == test_paper["title"]

    print("TEST 1 PASSED: Paper saved")
    print("Database ID:", paper_id)


    # TEST 2: Retrieve all papers
    papers = get_saved_papers()

    assert any(p["id"] == paper_id for p in papers)

    print("TEST 2 PASSED: Library retrieved")


    # TEST 3: Retrieve individual paper
    paper = get_paper(paper_id)

    assert paper["id"] == paper_id

    print("TEST 3 PASSED: Paper retrieved")


    # TEST 4: Update reading status
    updated = update_reading_status(
        paper_id,
        "reading"
    )

    assert updated["reading_status"] == "reading"

    print("TEST 4 PASSED: Status updated")


    # TEST 5: Prevent duplicate papers
    duplicate = save_paper(test_paper)

    assert duplicate["id"] == paper_id
    assert duplicate["reading_status"] == "reading"

    print("TEST 5 PASSED: Duplicate prevented")


    # TEST 6: Delete paper
    assert delete_paper(paper_id)
    assert get_paper(paper_id) is None

    print("TEST 6 PASSED: Paper deleted")

    print("\nAll CRUD tests passed!")


finally:

    # Clean up test data
    delete_paper(paper_id)
