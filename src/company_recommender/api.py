
from fastapi import FastAPI, HTTPException
from company_recommender.database import get_connection

app = FastAPI(
    title="OneCredit Company Recommendation API",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Company Recommendation API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/companies/{registration_number}/similar")
def similar_companies(registration_number: str, limit: int = 5):

    limit = max(1, min(limit, 20))

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT registration_number, company_name,
                       nature_of_business, state, industry, embedding
                FROM companies
                WHERE registration_number = %s
            """, (registration_number,))

            company = cur.fetchone()

            if company is None:
                raise HTTPException(
                    status_code=404,
                    detail="Company not found"
                )

            embedding = company[5]

            if embedding is None:
                raise HTTPException(
                    status_code=422,
                    detail="Company has no embedding"
                )

            cur.execute("""
                SELECT
                    registration_number,
                    company_name,
                    nature_of_business,
                    state,
                    industry,
                    1 - (embedding <=> %s) AS similarity
                FROM companies
                WHERE registration_number <> %s
                  AND embedding IS NOT NULL
                ORDER BY embedding <=> %s
                LIMIT %s
            """, (embedding, registration_number, embedding, limit))

            results = cur.fetchall()

    return {
        "company": {
            "registration_number": company[0],
            "company_name": company[1],
        },
        "recommendations": [
            {
                "registration_number": row[0],
                "company_name": row[1],
                "nature_of_business": row[2],
                "state": row[3],
                "industry": row[4],
                "similarity": round(float(row[5]), 4),
            }
            for row in results
        ]
}
