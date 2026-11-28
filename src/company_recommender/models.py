from pydantic import BaseModel

class CompanyRecommendation(BaseModel):
    registration_number: str
    company_name: str
    nature_of_business: str | None
    state: str | None
    industry: str | None
    similarity: float

class RecommendationResponse(BaseModel):
    company: dict
    recommendations: list[CompanyRecommendation]