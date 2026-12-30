
"""Resource retrieval functions for NorthStar AI."""

import re

from app.database import DB_PATH, get_connection


def get_all_resources(db_path=DB_PATH):
    """Return all active healthcare resources."""

    connection = get_connection(db_path)

    try:
        rows = connection.execute("""
            SELECT *
            FROM resources
            WHERE is_active = 1
            ORDER BY name
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def search_resources(query, limit=5, db_path=DB_PATH):
    """Search active resources using relevant keywords."""

    if not isinstance(query, str):
        raise ValueError("Query must be a string.")

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if len(query) > 2000:
        raise ValueError("Query is too long.")

    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50.")

    stop_words = {
        "the", "and", "for", "with", "can",
        "where", "find", "what", "are", "how",
        "get", "there", "some", "any", "need"
    }

    keywords = list(dict.fromkeys(
        word for word in re.findall(r"[a-z0-9]+", query.lower())
        if len(word) >= 3 and word not in stop_words
    ))[:20]

    if not keywords:
        return []

    connection = get_connection(db_path)

    try:
        conditions = []
        parameters = []

        for keyword in keywords:
            conditions.append("""
                (
                    LOWER(name) LIKE ?
                    OR LOWER(organization) LIKE ?
                    OR LOWER(category) LIKE ?
                    OR LOWER(description) LIKE ?
                    OR LOWER(eligibility) LIKE ?
                    OR LOWER(location) LIKE ?
                )
            """)

            pattern = f"%{keyword}%"
            parameters.extend([pattern] * 6)

        score = " + ".join(
            f"CASE WHEN {condition} THEN 1 ELSE 0 END"
            for condition in conditions
        )

        sql = f"""
            SELECT *
            FROM (
                SELECT *, ({score}) AS relevance_score
                FROM resources
                WHERE is_active = 1
            )
            WHERE relevance_score > 0
            ORDER BY relevance_score DESC, name ASC
            LIMIT ?
        """

        parameters.append(limit)

        rows = connection.execute(
            sql, parameters
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
