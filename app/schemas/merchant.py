from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class MerchantBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., min_length=1, max_length=100)
    min_price: float = Field(..., ge=0)
    max_price: float = Field(..., ge=0)
    popularity_score: float = Field(default=0.0, ge=0, le=100)
    financing_available: bool = False


class MerchantCreate(MerchantBase):
    pass


class MerchantResponse(MerchantBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class RankedMerchant(MerchantResponse):
    score: float = Field(..., description="Ranking score based on search criteria")


class SearchParams(BaseModel):
    query: Optional[str] = Field(None, description="Search query for merchant name")
    category: Optional[str] = Field(None, description="Filter by category")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price filter")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price filter")
    financing_required: Optional[bool] = Field(
        None, description="Filter for financing availability"
    )
    limit: int = Field(default=20, ge=1, le=100, description="Number of results")
    offset: int = Field(default=0, ge=0, description="Pagination offset")


class SearchResponse(BaseModel):
    results: list[RankedMerchant]
    total: int
    limit: int
    offset: int
