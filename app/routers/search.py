from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.merchant import MerchantResponse, SearchParams, SearchResponse
from app.services.search import SearchService

router = APIRouter(prefix="/api/v1", tags=["search"])


@router.get("/search", response_model=SearchResponse)
def search_merchants(
    query: Optional[str] = Query(None, description="Search query for merchant name"),
    category: Optional[str] = Query(None, description="Filter by category"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price filter"),
    financing_required: Optional[bool] = Query(
        None, description="Filter for financing availability"
    ),
    limit: int = Query(default=20, ge=1, le=100, description="Number of results"),
    offset: int = Query(default=0, ge=0, description="Pagination offset"),
    db: Session = Depends(get_db),
):
    """
    Search and rank merchants based on query and filters.

    The results are ranked using a weighted scoring algorithm that considers:
    - Text match relevance
    - Category match
    - Popularity score
    - Financing availability
    - Price range compatibility
    """
    params = SearchParams(
        query=query,
        category=category,
        min_price=min_price,
        max_price=max_price,
        financing_required=financing_required,
        limit=limit,
        offset=offset,
    )

    search_service = SearchService(db)
    return search_service.search(params)


@router.get("/merchant/{merchant_id}", response_model=MerchantResponse)
def get_merchant(merchant_id: int, db: Session = Depends(get_db)):
    """
    Get details for a specific merchant by ID.
    """
    search_service = SearchService(db)
    merchant = search_service.get_merchant(merchant_id)

    if not merchant:
        raise HTTPException(status_code=404, detail="Merchant not found")

    return merchant
