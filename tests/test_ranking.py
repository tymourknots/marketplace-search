import pytest

from app.models.merchant import Merchant
from app.services.ranking import RankingService, RankingWeights


@pytest.fixture
def ranking_service():
    """Create a ranking service with default weights."""
    return RankingService()


@pytest.fixture
def custom_ranking_service():
    """Create a ranking service with custom weights."""
    weights = RankingWeights(
        text_match=0.5,
        category_match=0.2,
        popularity=0.1,
        financing=0.1,
        price_range=0.1,
    )
    return RankingService(weights=weights)


@pytest.fixture
def sample_merchant():
    """Create a sample merchant for testing."""
    return Merchant(
        id=1,
        name="TechZone Electronics",
        category="Electronics",
        min_price=50,
        max_price=2000,
        popularity_score=85,
        financing_available=True,
    )


class TestTextMatchScoring:
    def test_exact_match_scores_highest(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_text_match(
            sample_merchant.name, "TechZone Electronics"
        )
        assert score == 1.0

    def test_partial_match_scores_high(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_text_match(sample_merchant.name, "TechZone")
        assert score >= 0.8

    def test_word_match_scores_moderate(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_text_match(sample_merchant.name, "Electronics")
        assert 0.5 < score < 1.0

    def test_no_match_scores_low(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_text_match(sample_merchant.name, "Fashion")
        assert score < 0.5

    def test_no_query_returns_neutral(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_text_match(sample_merchant.name, None)
        assert score == 0.5


class TestCategoryMatchScoring:
    def test_exact_category_match(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_category_match(
            sample_merchant.category, "Electronics"
        )
        assert score == 1.0

    def test_case_insensitive_match(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_category_match(
            sample_merchant.category, "electronics"
        )
        assert score == 1.0

    def test_no_match_scores_zero(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_category_match(
            sample_merchant.category, "Fashion"
        )
        assert score == 0.0

    def test_no_target_returns_neutral(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_category_match(
            sample_merchant.category, None
        )
        assert score == 0.5


class TestPopularityScoring:
    def test_high_popularity_scores_high(self, ranking_service):
        score = ranking_service._calculate_popularity_score(85)
        assert score == 0.85

    def test_max_popularity_capped(self, ranking_service):
        score = ranking_service._calculate_popularity_score(150)
        assert score == 1.0

    def test_zero_popularity(self, ranking_service):
        score = ranking_service._calculate_popularity_score(0)
        assert score == 0.0


class TestFinancingScoring:
    def test_financing_required_and_available(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_financing_score(
            sample_merchant.financing_available, financing_required=True
        )
        assert score == 1.0

    def test_financing_required_but_not_available(self, ranking_service):
        score = ranking_service._calculate_financing_score(
            has_financing=False, financing_required=True
        )
        assert score == 0.0

    def test_financing_not_required_but_available(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_financing_score(
            sample_merchant.financing_available, financing_required=False
        )
        assert score == 0.7

    def test_financing_not_required_and_not_available(self, ranking_service):
        score = ranking_service._calculate_financing_score(
            has_financing=False, financing_required=False
        )
        assert score == 0.5


class TestPriceScoring:
    def test_target_within_range(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_price_score(
            sample_merchant.min_price, sample_merchant.max_price, target_price=500
        )
        assert score == 1.0

    def test_target_below_range(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_price_score(
            sample_merchant.min_price, sample_merchant.max_price, target_price=25
        )
        assert 0 < score < 1.0

    def test_target_above_range(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_price_score(
            sample_merchant.min_price, sample_merchant.max_price, target_price=3000
        )
        assert 0 < score < 1.0

    def test_no_target_returns_neutral(self, ranking_service, sample_merchant):
        score = ranking_service._calculate_price_score(
            sample_merchant.min_price, sample_merchant.max_price, target_price=None
        )
        assert score == 0.5


class TestOverallScoring:
    def test_calculate_score_returns_weighted_sum(self, ranking_service, sample_merchant):
        score = ranking_service.calculate_score(
            merchant=sample_merchant,
            query="TechZone",
            target_category="Electronics",
            target_price=500,
            financing_required=True,
        )
        # Score should be high due to good matches
        assert 0.7 < score <= 1.0

    def test_calculate_score_with_no_criteria(self, ranking_service, sample_merchant):
        score = ranking_service.calculate_score(merchant=sample_merchant)
        # Should return neutral-ish score
        assert 0.3 < score < 0.7

    def test_custom_weights_affect_score(self, custom_ranking_service, sample_merchant):
        # With text_match weight at 0.5, exact query match should heavily influence score
        score = custom_ranking_service.calculate_score(
            merchant=sample_merchant,
            query="TechZone Electronics",
        )
        assert score > 0.5

    def test_poor_matches_score_low(self, ranking_service, sample_merchant):
        score = ranking_service.calculate_score(
            merchant=sample_merchant,
            query="Fashion Boutique",
            target_category="Fashion",
            target_price=10,
            financing_required=False,
        )
        assert score < 0.5
