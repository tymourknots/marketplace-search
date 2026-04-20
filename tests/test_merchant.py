import pytest


class TestMerchantEndpoint:
    def test_get_merchant_success(self, client, sample_merchants):
        # Get the first merchant's ID
        merchant_id = sample_merchants[0].id
        response = client.get(f"/api/v1/merchant/{merchant_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == merchant_id
        assert data["name"] == "TechZone Electronics"
        assert data["category"] == "Electronics"

    def test_get_merchant_not_found(self, client, sample_merchants):
        response = client.get("/api/v1/merchant/9999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Merchant not found"

    def test_get_merchant_response_structure(self, client, sample_merchants):
        merchant_id = sample_merchants[0].id
        response = client.get(f"/api/v1/merchant/{merchant_id}")
        assert response.status_code == 200
        data = response.json()

        # Verify all expected fields are present
        assert "id" in data
        assert "name" in data
        assert "category" in data
        assert "min_price" in data
        assert "max_price" in data
        assert "popularity_score" in data
        assert "financing_available" in data
        assert "created_at" in data

    def test_get_merchant_data_types(self, client, sample_merchants):
        merchant_id = sample_merchants[0].id
        response = client.get(f"/api/v1/merchant/{merchant_id}")
        data = response.json()

        assert isinstance(data["id"], int)
        assert isinstance(data["name"], str)
        assert isinstance(data["category"], str)
        assert isinstance(data["min_price"], (int, float))
        assert isinstance(data["max_price"], (int, float))
        assert isinstance(data["popularity_score"], (int, float))
        assert isinstance(data["financing_available"], bool)
        assert isinstance(data["created_at"], str)


class TestHealthEndpoint:
    def test_health_check(self, client, sample_merchants):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}
