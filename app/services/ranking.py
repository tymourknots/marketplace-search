from dataclasses import dataclass
from typing import Optional

from app.config import settings
from app.models.merchant import Merchant


@dataclass
class RankingWeights:
    text_match: float = settings.text_match_weight
    category_match: float = settings.category_match_weight
    popularity: float = settings.popularity_weight
    financing: float = settings.financing_weight
    price_range: float = settings.price_weight


class RankingService:
    def __init__(self, weights: Optional[RankingWeights] = None):
        self.weights = weights or RankingWeights()

    def calculate_score(
        self,
        merchant: Merchant,
        query: Optional[str] = None,
        target_category: Optional[str] = None,
        target_price: Optional[float] = None,
        financing_required: bool = False,
    ) -> float:
        """
        Calculate a ranking score for a merchant based on multiple signals.

        Score components:
        1. Text match score (query vs name) - fuzzy matching
        2. Category match bonus
        3. Popularity weight (normalized)
        4. Financing availability boost
        5. Price range compatibility
        """
        scores = {
            "text_match": self._calculate_text_match(merchant.name, query),
            "category_match": self._calculate_category_match(
                merchant.category, target_category
            ),
            "popularity": self._calculate_popularity_score(merchant.popularity_score),
            "financing": self._calculate_financing_score(
                merchant.financing_available, financing_required
            ),
            "price_range": self._calculate_price_score(
                merchant.min_price, merchant.max_price, target_price
            ),
        }

        total_score = (
            self.weights.text_match * scores["text_match"]
            + self.weights.category_match * scores["category_match"]
            + self.weights.popularity * scores["popularity"]
            + self.weights.financing * scores["financing"]
            + self.weights.price_range * scores["price_range"]
        )

        return round(total_score, 4)

    def _calculate_text_match(
        self, merchant_name: str, query: Optional[str]
    ) -> float:
        """
        Calculate text match score using fuzzy matching.
        Returns value between 0 and 1.
        """
        if not query:
            return 0.5  # Neutral score when no query

        query_lower = query.lower()
        name_lower = merchant_name.lower()

        # Exact match
        if query_lower == name_lower:
            return 1.0

        # Contains full query
        if query_lower in name_lower:
            return 0.9

        # Word-level matching
        query_words = set(query_lower.split())
        name_words = set(name_lower.split())

        if query_words & name_words:  # Any word matches
            matching_words = len(query_words & name_words)
            return 0.6 + (0.3 * matching_words / len(query_words))

        # Character-level fuzzy matching (simple Levenshtein-inspired)
        score = self._fuzzy_match(query_lower, name_lower)
        return score * 0.5  # Scale down fuzzy matches

    def _fuzzy_match(self, query: str, text: str) -> float:
        """Simple fuzzy matching based on common subsequence."""
        if not query or not text:
            return 0.0

        # Count matching characters in order
        matches = 0
        text_idx = 0
        for char in query:
            while text_idx < len(text):
                if text[text_idx] == char:
                    matches += 1
                    text_idx += 1
                    break
                text_idx += 1

        return matches / len(query) if query else 0.0

    def _calculate_category_match(
        self, merchant_category: str, target_category: Optional[str]
    ) -> float:
        """
        Calculate category match score.
        Returns 1.0 for exact match, 0.5 for no target, 0.0 for mismatch.
        """
        if not target_category:
            return 0.5  # Neutral when no target category

        if merchant_category.lower() == target_category.lower():
            return 1.0

        # Partial match (category contains target or vice versa)
        if (
            target_category.lower() in merchant_category.lower()
            or merchant_category.lower() in target_category.lower()
        ):
            return 0.7

        return 0.0

    def _calculate_popularity_score(self, popularity: float) -> float:
        """
        Normalize popularity score to 0-1 range.
        Assumes popularity_score is 0-100.
        """
        return min(max(popularity / 100.0, 0.0), 1.0)

    def _calculate_financing_score(
        self, has_financing: bool, financing_required: bool
    ) -> float:
        """
        Calculate financing score.
        Boost merchants with financing when required.
        """
        if financing_required:
            return 1.0 if has_financing else 0.0
        # Small boost for having financing even when not required
        return 0.7 if has_financing else 0.5

    def _calculate_price_score(
        self,
        min_price: float,
        max_price: float,
        target_price: Optional[float],
    ) -> float:
        """
        Calculate price compatibility score.
        Returns higher scores for merchants whose price range includes target.
        """
        if target_price is None:
            return 0.5  # Neutral when no target price

        # Target is within range
        if min_price <= target_price <= max_price:
            return 1.0

        # Calculate distance from range
        if target_price < min_price:
            distance = min_price - target_price
            range_size = max_price - min_price if max_price > min_price else 1
        else:
            distance = target_price - max_price
            range_size = max_price - min_price if max_price > min_price else 1

        # Score decreases with distance, normalized by range size
        score = max(0.0, 1.0 - (distance / (range_size + target_price)))
        return score
