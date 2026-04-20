from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.merchant import Merchant
from app.schemas.merchant import RankedMerchant, SearchParams, SearchResponse
from app.services.ranking import RankingService


class SearchService:
    def __init__(self, db: Session, ranking_service: Optional[RankingService] = None):
        self.db = db
        self.ranking_service = ranking_service or RankingService()

    def search(self, params: SearchParams) -> SearchResponse:
        """
        Search merchants with filters and rank results.
        """
        query = self.db.query(Merchant)

        # Apply filters
        if params.category:
            query = query.filter(
                func.lower(Merchant.category) == params.category.lower()
            )

        if params.financing_required:
            query = query.filter(Merchant.financing_available == True)

        if params.min_price is not None:
            query = query.filter(Merchant.max_price >= params.min_price)

        if params.max_price is not None:
            query = query.filter(Merchant.min_price <= params.max_price)

        # Get total count before pagination
        total = query.count()

        # Fetch all filtered results for ranking
        merchants = query.all()

        # Calculate target price for ranking (midpoint of price range if both provided)
        target_price = None
        if params.min_price is not None and params.max_price is not None:
            target_price = (params.min_price + params.max_price) / 2
        elif params.min_price is not None:
            target_price = params.min_price
        elif params.max_price is not None:
            target_price = params.max_price

        # Apply ranking
        ranked_results = []
        for merchant in merchants:
            score = self.ranking_service.calculate_score(
                merchant=merchant,
                query=params.query,
                target_category=params.category,
                target_price=target_price,
                financing_required=params.financing_required or False,
            )
            ranked_results.append((merchant, score))

        # Sort by score descending
        ranked_results.sort(key=lambda x: x[1], reverse=True)

        # Apply pagination
        paginated = ranked_results[params.offset : params.offset + params.limit]

        # Convert to response schema
        results = [
            RankedMerchant(
                id=merchant.id,
                name=merchant.name,
                category=merchant.category,
                min_price=merchant.min_price,
                max_price=merchant.max_price,
                popularity_score=merchant.popularity_score,
                financing_available=merchant.financing_available,
                created_at=merchant.created_at,
                score=score,
            )
            for merchant, score in paginated
        ]

        return SearchResponse(
            results=results,
            total=total,
            limit=params.limit,
            offset=params.offset,
        )

    def get_merchant(self, merchant_id: int) -> Optional[Merchant]:
        """Get a single merchant by ID."""
        return self.db.query(Merchant).filter(Merchant.id == merchant_id).first()
