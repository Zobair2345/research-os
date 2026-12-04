
"""
ResearchOS v0.8
Research Collection Management
"""

from src.database import get_connection


# CREATE: Create a new collection
def create_collection(name, description=None):

    name = name.strip()

    if not name:
        raise ValueError("Collection name cannot be empty.")

    query = """
        INSERT INTO collections (
            name,
            description
        )
        VALUES (%s, %s)
        RETURNING *;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (name, description))
            return cursor.fetchone()


# READ: Retrieve all collections
def get_collections():

    query = """
        SELECT
            c.*,
            COUNT(cp.paper_id) AS paper_count

        FROM collections AS c

        LEFT JOIN collection_papers AS cp
            ON c.id = cp.collection_id

        GROUP BY c.id

        ORDER BY c.created_at DESC;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


# UPDATE: Update collection information
def update_collection(collection_id, name, description=None):

    name = name.strip()

    if not name:
        raise ValueError("Collection name cannot be empty.")

    query = """
        UPDATE collections

        SET
            name = %s,
            description = %s

        WHERE id = %s

        RETURNING *;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                query,
                (name, description, collection_id)
            )
            return cursor.fetchone()


# ADD: Add a paper to a collection
def add_paper_to_collection(collection_id, paper_id):

    query = """
        INSERT INTO collection_papers (
            collection_id,
            paper_id
        )
        VALUES (%s, %s)

        ON CONFLICT (collection_id, paper_id)
        DO NOTHING

        RETURNING *;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                query,
                (collection_id, paper_id)
            )
            return cursor.fetchone()


# READ: Retrieve papers from a collection
def get_collection_papers(collection_id):

    query = """
        SELECT
            p.*,
            cp.added_at

        FROM papers AS p

        INNER JOIN collection_papers AS cp
            ON p.id = cp.paper_id

        WHERE cp.collection_id = %s

        ORDER BY cp.added_at DESC;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (collection_id,))
            return cursor.fetchall()


# REMOVE: Remove paper from a collection
def remove_paper_from_collection(collection_id, paper_id):

    query = """
        DELETE FROM collection_papers

        WHERE collection_id = %s
            AND paper_id = %s

        RETURNING paper_id;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                query,
                (collection_id, paper_id)
            )
            return cursor.fetchone() is not None


# DELETE: Delete a collection
def delete_collection(collection_id):

    query = """
        DELETE FROM collections
        WHERE id = %s
        RETURNING id;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (collection_id,))
            return cursor.fetchone() is not None
