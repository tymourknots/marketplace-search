import pytest


class TestSearchEndpoint:
    def test_search_returns_results(self, client, sample_merchants):
        response = client.get("/api/v1/search")
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "total" in data
        assert data["total"] == 5

    def test_search_with_query(self, client, sample_merchants):
        response = client.get("/api/v1/search?query=TechZone")
        assert response.status_code == 200
        data = response.json()
        # TechZone Electronics should be ranked first
        assert data["results"][0]["name"] == "TechZone Electronics"

    def test_search_filter_by_category(self, client, sample_merchants):
        response = client.get("/api/v1/search?category=Electronics")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        for result in data["results"]:
            assert result["category"] == "Electronics"

    def test_search_filter_by_financing(self, client, sample_merchants):
        response = client.get("/api/v1/search?financing_required=true")
        assert response.status_code == 200
        data = response.json()
        # Only merchants with financing should be returned
        for result in data["results"]:
            assert result["financing_available"] is True

    def test_search_filter_by_price_range(self, client, sample_merchants):
        response = client.get("/api/v1/search?min_price=50&max_price=1000")
        assert response.status_code == 200
        data = response.json()
        # All returned merchants should have overlapping price ranges
        for result in data["results"]:
            assert result["max_price"] >= 50
            assert result["min_price"] <= 1000

    def test_search_pagination(self, client, sample_merchants):
        # Get first 2 results
        response = client.get("/api/v1/search?limit=2&offset=0")
        assert response.status_code == 200
        data = response.json()
        assert len(data["results"]) == 2
        assert data["limit"] == 2
        assert data["offset"] == 0
        first_page_ids = [r["id"] for r in data["results"]]

        # Get next 2 results
        response = client.get("/api/v1/search?limit=2&offset=2")
        data = response.json()
        assert len(data["results"]) == 2
        second_page_ids = [r["id"] for r in data["results"]]

        # Ensure different results
        assert not set(first_page_ids) & set(second_page_ids)

    def test_search_results_include_score(self, client, sample_merchants):
        response = client.get("/api/v1/search?query=Electronics")
        assert response.status_code == 200
        data = response.json()
        for result in data["results"]:
            assert "score" in result
            assert isinstance(result["score"], float)

    def test_search_results_sorted_by_score(self, client, sample_merchants):
        response = client.get("/api/v1/search?query=Electronics")
        assert response.status_code == 200
        data = response.json()
        scores = [r["score"] for r in data["results"]]
        assert scores == sorted(scores, reverse=True)

    def test_search_empty_results(self, client, sample_merchants):
        response = client.get("/api/v1/search?category=NonExistent")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["results"] == []

    def test_search_combined_filters(self, client, sample_merchants):
        response = client.get(
            "/api/v1/search?query=Electronics&category=Electronics&financing_required=true"
        )
        assert response.status_code == 200
        data = response.json()
        for result in data["results"]:
            assert result["category"] == "Electronics"
            assert result["financing_available"] is True


class TestSearchValidation:
    def test_invalid_limit(self, client, sample_merchants):
        response = client.get("/api/v1/search?limit=0")
        assert response.status_code == 422

    def test_limit_exceeds_max(self, client, sample_merchants):
        response = client.get("/api/v1/search?limit=200")
        assert response.status_code == 422

    def test_negative_offset(self, client, sample_merchants):
        response = client.get("/api/v1/search?offset=-1")
        assert response.status_code == 422

    def test_negative_price(self, client, sample_merchants):
        response = client.get("/api/v1/search?min_price=-10")
        assert response.status_code == 422
