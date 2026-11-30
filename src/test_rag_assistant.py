
from src.rag_assistant import ask_paper


PAPER_ID = "test_research_paper"

question = "What machine learning methods were used?"

print("Question:", question)
print("\nGenerating answer...\n")

result = ask_paper(
    paper_id=PAPER_ID,
    question=question,
    top_k=3,
    level="B1",
    language="Bangla"
)

print("AI Answer:")
print(result["answer"])

print("\nRetrieved Sources:")

for source in result["sources"]:

    print(f"\nPage: {source['page_number']}")
    print(f"Text: {source['text']}")
    print(f"Distance: {source['distance']:.4f}")
