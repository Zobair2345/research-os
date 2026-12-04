
from uuid import uuid4

from src.library_service import (
    save_paper,
    delete_paper
)

from src.notes_service import (
    create_note,
    get_paper_notes,
    get_note,
    update_note,
    delete_note,
    search_notes
)


paper_id = None

try:

    # Create temporary research paper
    paper = save_paper({
        "id": f"test-{uuid4()}",
        "title": "ResearchOS Notes Test",
        "year": 2026,
        "citations": 0
    })

    paper_id = paper["id"]


    # TEST 1: Create page-specific note
    note = create_note(
        paper_id,
        "Review the attention mechanism.",
        3
    )

    note_id = note["id"]

    assert note["page_number"] == 3

    print("TEST 1 PASSED: Note created")


    # TEST 2: Create general note
    general_note = create_note(
        paper_id,
        "General research observations."
    )

    assert general_note["page_number"] is None

    print("TEST 2 PASSED: General note created")


    # TEST 3: Retrieve paper notes
    notes = get_paper_notes(paper_id)

    assert len(notes) == 2

    print("TEST 3 PASSED: Paper notes retrieved")


    # TEST 4: Retrieve individual note
    retrieved = get_note(note_id)

    assert retrieved["id"] == note_id

    print("TEST 4 PASSED: Individual note retrieved")


    # TEST 5: Update note
    updated = update_note(
        note_id,
        "Review the Transformer attention mechanism.",
        5
    )

    assert updated["page_number"] == 5
    assert "Transformer" in updated["content"]

    print("TEST 5 PASSED: Note updated")


    # TEST 6: Search notes
    results = search_notes("TRANSFORMER")

    assert any(
        n["id"] == note_id
        for n in results
    )

    print("TEST 6 PASSED: Case-insensitive search")


    # TEST 7: Reject empty notes
    try:

        create_note(paper_id, "   ")

    except ValueError:

        print("TEST 7 PASSED: Empty note rejected")

    else:

        raise AssertionError(
            "Empty note should not be accepted."
        )


    # TEST 8: Reject invalid page number
    try:

        create_note(paper_id, "Invalid page", -1)

    except ValueError:

        print("TEST 8 PASSED: Invalid page rejected")

    else:

        raise AssertionError(
            "Invalid page should not be accepted."
        )


    # TEST 9: Delete individual note
    assert delete_note(note_id)
    assert get_note(note_id) is None

    print("TEST 9 PASSED: Note deleted")


    # TEST 10: Verify cascading deletion
    assert delete_paper(paper_id)

    assert get_note(general_note["id"]) is None
    assert not get_paper_notes(paper_id)

    print("TEST 10 PASSED: Cascade deletion verified")

    print("\nAll notes tests passed!")


finally:

    if paper_id is not None:
        delete_paper(paper_id)
