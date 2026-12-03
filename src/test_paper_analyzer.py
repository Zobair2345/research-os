
from src.paper_analyzer import analyze_paper


PAPER_ID = "test_research_paper"

print("Starting automated paper analysis...\n")

result = analyze_paper(
    paper_id=PAPER_ID,
    top_k=3,
    level="B1",
    language="English"
)

print("\nComplete Research Analysis:\n")

print(
    result.model_dump_json(indent=4)
)
