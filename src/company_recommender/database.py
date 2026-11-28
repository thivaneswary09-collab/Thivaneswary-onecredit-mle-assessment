
"""Database connections and queries."""

import os

import psycopg
from pgvector.psycopg import register_vector


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/companies"
)


def get_connection():
    """Connect to PostgreSQL and register pgvector."""
    connection = psycopg.connect(DATABASE_URL)
    register_vector(connection)
    return connection


def create_tables():
    """Create the pgvector extension and companies table."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE EXTENSION IF NOT EXISTS vector;"
            )

            cur.execute("""
                CREATE TABLE IF NOT EXISTS companies (
                    registration_number TEXT PRIMARY KEY,
                    company_name TEXT,
                    nature_of_business TEXT,
                    state TEXT,
                    industry TEXT,
                    updated_at TIMESTAMPTZ,
                    embedding VECTOR(384)
                );
            """)

def find_similar_companies(query_embedding: list[float], limit: int = 5):
    """Find companies with the most similar business embeddings."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    registration_number,
                    company_name,
                    nature_of_business,
                    state,
                    industry,
                    1 - (embedding <=> %s::vector) AS similarity
                FROM companies
                WHERE embedding IS NOT NULL
                ORDER BY embedding <=> %s::vector ASC
                LIMIT %s;
                """,
                (query_embedding, query_embedding, limit),
            )

            return cur.fetchall()
