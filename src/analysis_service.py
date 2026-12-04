
"""
ResearchOS v0.8
Persistent AI Analysis Service
"""

from psycopg.types.json import Jsonb

from src.database import get_connection
from src.analysis_schema import PaperAnalysis


# CREATE: Save AI-generated analysis
def save_analysis(
    paper_id,
    analysis,
    language="English",
    explanation_level="B1",
    model_name="qwen3:4b"
):

    # Validate the analysis structure
    analysis = PaperAnalysis.model_validate(analysis)

    # Convert Pydantic model into a dictionary
    analysis_data = analysis.model_dump(mode="json")

    query = """
        INSERT INTO paper_analyses (
            paper_id,
            analysis_json,
            language,
            explanation_level,
            model_name
        )

        VALUES (%s, %s, %s, %s, %s)

        RETURNING *;
    """

    values = (
        paper_id,
        Jsonb(analysis_data),
        language,
        explanation_level,
        model_name
    )

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query, values)

            return cursor.fetchone()


# READ: Retrieve all analyses for a paper
def get_paper_analyses(paper_id):

    query = """
        SELECT *
        FROM paper_analyses

        WHERE paper_id = %s

        ORDER BY created_at DESC, id DESC;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query, (paper_id,))

            return cursor.fetchall()


# READ: Retrieve an individual analysis
def get_analysis(analysis_id):

    query = """
        SELECT *
        FROM paper_analyses

        WHERE id = %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query, (analysis_id,))

            return cursor.fetchone()


# READ: Retrieve latest matching analysis
def get_latest_analysis(
    paper_id,
    language="English",
    explanation_level="B1",
    model_name="qwen3:4b"
):

    query = """
        SELECT *
        FROM paper_analyses

        WHERE paper_id = %s
            AND language = %s
            AND explanation_level = %s
            AND model_name = %s

        ORDER BY created_at DESC, id DESC

        LIMIT 1;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                query,
                (
                    paper_id,
                    language,
                    explanation_level,
                    model_name
                )
            )

            return cursor.fetchone()


# DELETE: Remove a saved analysis
def delete_analysis(analysis_id):

    query = """
        DELETE FROM paper_analyses

        WHERE id = %s

        RETURNING id;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query, (analysis_id,))

            return cursor.fetchone() is not None
