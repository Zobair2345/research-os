
from uuid import uuid4

from src.library_service import (
    save_paper,
    delete_paper
)

from src.analysis_schema import (
    AnalysisSection,
    PaperAnalysis
)

from src.analysis_service import (
    save_analysis,
    get_paper_analyses,
    get_analysis,
    get_latest_analysis,
    delete_analysis
)


paper_id = None

try:

    # Create temporary research paper
    paper = save_paper({
        "id": f"test-{uuid4()}",
        "title": "ResearchOS Analysis Test",
        "year": 2026,
        "citations": 0
    })

    paper_id = paper["id"]


    # Create simulated analysis section
    section = AnalysisSection(
        summary="Sample research analysis.",
        pages=[1, 2],
        evidence_found=True
    )


    # Create complete structured analysis
    analysis = PaperAnalysis(
        research_objective=section,
        methodology=section,
        dataset=section,
        key_findings=section,
        limitations=section,
        future_research=section,
        research_contribution=section
    )


    # TEST 1: Save analysis
    saved = save_analysis(
        paper_id,
        analysis,
        language="English",
        explanation_level="B1"
    )

    analysis_id = saved["id"]

    assert saved["paper_id"] == paper_id

    print("TEST 1 PASSED: Analysis saved")


    # TEST 2: Verify JSONB storage
    assert isinstance(saved["analysis_json"], dict)

    assert (
        saved["analysis_json"]["methodology"]["pages"]
        == [1, 2]
    )

    print("TEST 2 PASSED: JSONB data verified")


    # TEST 3: Retrieve individual analysis
    retrieved = get_analysis(analysis_id)

    assert retrieved["id"] == analysis_id

    print("TEST 3 PASSED: Analysis retrieved")


    # TEST 4: Reconstruct Pydantic model
    restored = PaperAnalysis.model_validate(
        retrieved["analysis_json"]
    )

    assert restored == analysis

    print("TEST 4 PASSED: Pydantic model restored")


    # TEST 5: Save another analysis
    second = save_analysis(
        paper_id,
        analysis,
        language="English",
        explanation_level="C1"
    )

    assert second["id"] != analysis_id

    print("TEST 5 PASSED: Multiple analyses saved")


    # TEST 6: Retrieve all paper analyses
    analyses = get_paper_analyses(paper_id)

    assert len(analyses) == 2

    print("TEST 6 PASSED: Paper analyses retrieved")


    # TEST 7: Retrieve matching analysis
    latest = get_latest_analysis(
        paper_id,
        language="English",
        explanation_level="B1"
    )

    assert latest["id"] == analysis_id

    print("TEST 7 PASSED: Matching analysis retrieved")


    # TEST 8: Check unavailable analysis
    missing = get_latest_analysis(
        paper_id,
        language="German",
        explanation_level="B1"
    )

    assert missing is None

    print("TEST 8 PASSED: Missing analysis handled")


    # TEST 9: Delete individual analysis
    assert delete_analysis(analysis_id)

    assert get_analysis(analysis_id) is None

    print("TEST 9 PASSED: Analysis deleted")


    # TEST 10: Verify cascade deletion
    assert delete_paper(paper_id)

    assert get_analysis(second["id"]) is None
    assert not get_paper_analyses(paper_id)

    print("TEST 10 PASSED: Cascade deletion verified")


    print("\nAll analysis tests passed!")


finally:

    if paper_id is not None:
        delete_paper(paper_id)
