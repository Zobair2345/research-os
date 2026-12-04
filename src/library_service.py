
"""
ResearchOS v0.8
Personal Research Library Service
"""

from src.database import get_connection


# Valid reading statuses
VALID_STATUSES = {
    "to_read",
    "reading",
    "completed"
}


# CREATE: Save a research paper
def save_paper(paper):

    query = """
        INSERT INTO papers (
            openalex_id,
            title,
            publication_year,
            journal,
            doi,
            pdf_url,
            citation_count
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)

        ON CONFLICT (openalex_id)
        DO UPDATE SET
            title = EXCLUDED.title,
            publication_year = EXCLUDED.publication_year,
            journal = EXCLUDED.journal,
            doi = EXCLUDED.doi,
            pdf_url = EXCLUDED.pdf_url,
            citation_count = EXCLUDED.citation_count

        RETURNING *;
    """

    values = (
        paper["id"],
        paper["title"],
        paper.get("year"),
        paper.get("journal"),
        paper.get("doi"),
        paper.get("pdf_url"),
        paper.get("citations") or 0
    )

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, values)
            return cursor.fetchone()


# READ: Retrieve all saved papers
def get_saved_papers():

    query = """
        SELECT *
        FROM papers
        ORDER BY saved_at DESC;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


# READ: Retrieve one paper
def get_paper(paper_id):

    query = """
        SELECT *
        FROM papers
        WHERE id = %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (paper_id,))
            return cursor.fetchone()


# UPDATE: Change reading status
def update_reading_status(paper_id, status):

    if status not in VALID_STATUSES:
        raise ValueError("Invalid reading status.")

    query = """
        UPDATE papers
        SET reading_status = %s
        WHERE id = %s
        RETURNING *;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (status, paper_id))
            return cursor.fetchone()


# DELETE: Remove a saved paper
def delete_paper(paper_id):

    query = """
        DELETE FROM papers
        WHERE id = %s
        RETURNING id;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (paper_id,))
            return cursor.fetchone() is not None
