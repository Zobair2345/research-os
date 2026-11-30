
from src.rag_pipeline import (
    chunk_text,
    index_paper,
    retrieve_chunks
)


# Sample extracted research paper
pages = [
    {
        "page_number": 1,
        "text": (
            "This study investigates the application of "
            "machine learning in healthcare. "
            "The objective is to improve disease prediction "
            "using clinical patient records."
        )
    },
    {
        "page_number": 2,
        "text": (
            "The methodology uses Random Forest and "
            "Logistic Regression classification models. "
            "The dataset is divided into training and "
            "testing subsets."
        )
    },
    {
        "page_number": 3,
        "text": (
            "The results show that Random Forest achieved "
            "higher accuracy than Logistic Regression. "
            "The main limitation is the relatively small "
            "dataset and lack of external validation."
        )
    }
]


print("Testing chunking...")

chunks = chunk_text(pages[0]["text"])
print("Chunks created:", len(chunks))


print("\nIndexing sample paper...")

result = index_paper(
    paper_id="test_research_paper",
    pages=pages
)

print(result)


print("\nRetrieving relevant passages...")

question = "What machine learning methods were used?"

results = retrieve_chunks(
    paper_id="test_research_paper",
    question=question,
    top_k=2
)

for result in results:
    print("\nPage:", result["page_number"])
    print("Text:", result["text"])
    print("Distance:", round(result["distance"], 4))
