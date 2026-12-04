
"""
ResearchOS v0.8
Personal Research Notes Service
"""

from src.database import get_connection


# Validate note content and page number
def validate_note(content, page_number):

    if not content.strip():
        raise ValueError("Note content cannot be empty.")

    if page_number is not None:
        if type(page_number) is not int or page_number <= 0:
            raise ValueError(
                "Page number must be a positive integer."
            )


# CREATE: Add a new note
def create_note(paper_id, content, page_number=None):

    validate_note(content, page_number)

    query = """
        INSERT INTO notes (
            paper_id,
            content,
            page_number
        )
        VALUES (%s, %s, %s)

        RETURNING *;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                query,
                (paper_id, content.strip(), page_number)
            )

            return cursor.fetchone()


# READ: Retrieve notes for a specific paper
def get_paper_notes(paper_id):

    query = """
        SELECT *
        FROM notes

        WHERE paper_id = %s

        ORDER BY created_at DESC, id DESC;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query, (paper_id,))

            return cursor.fetchall()


# READ: Retrieve an individual note
def get_note(note_id):

    query = """
        SELECT *
        FROM notes
        WHERE id = %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query, (note_id,))

            return cursor.fetchone()


# UPDATE: Edit an existing note
def update_note(note_id, content, page_number=None):

    validate_note(content, page_number)

    query = """
        UPDATE notes

        SET
            content = %s,
            page_number = %s,
            updated_at = CURRENT_TIMESTAMP

        WHERE id = %s

        RETURNING *;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                query,
                (content.strip(), page_number, note_id)
            )

            return cursor.fetchone()


# DELETE: Remove a note
def delete_note(note_id):

    query = """
        DELETE FROM notes

        WHERE id = %s

        RETURNING id;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query, (note_id,))

            return cursor.fetchone() is not None


# SEARCH: Search across all personal notes
def search_notes(keyword):

    keyword = keyword.strip()

    if not keyword:
        return []

    query = """
        SELECT
            n.*,
            p.title AS paper_title

        FROM notes AS n

        INNER JOIN papers AS p
            ON n.paper_id = p.id

        WHERE n.content ILIKE %s

        ORDER BY n.created_at DESC, n.id DESC;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                query,
                (f"%{keyword}%",)
            )

            return cursor.fetchall()
