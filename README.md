# Marketplace Search + Ranking Service

A Python backend service that powers merchant discovery by searching, filtering, and ranking merchants based on user intent and multiple business signals.

## Problem Statement

In a marketplace with thousands of merchants, users need an efficient way to discover relevant merchants based on their search queries and preferences. This service provides:

- **Full-text search** across merchant names
- **Filtering** by category, price range, and financing availability
- **Intelligent ranking** that considers multiple signals to surface the most relevant results

## API Design

### Endpoints

#### Search Merchants
```
GET /api/v1/search
```

Query Parameters:
| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | string | Search query for merchant name |
| `category` | string | Filter by category |
| `min_price` | float | Minimum price filter |
| `max_price` | float | Maximum price filter |
| `financing_required` | boolean | Filter for financing availability |
| `limit` | integer | Number of results (default: 20, max: 100) |
| `offset` | integer | Pagination offset |

Response:
```json
{
  "results": [
    {
      "id": 1,
      "name": "TechZone Electronics",
      "category": "Electronics",
      "min_price": 50.0,
      "max_price": 2000.0,
      "popularity_score": 85.0,
      "financing_available": true,
      "created_at": "2024-01-15T10:30:00",
      "score": 0.8725
    }
  ],
  "total": 100,
  "limit": 20,
  "offset": 0
}
```

#### Get Merchant Details
```
GET /api/v1/merchant/{merchant_id}
```

#### Health Check
```
GET /health
```

## Ranking Approach

The ranking system uses a weighted scoring algorithm that considers five signals:

```
score = (
    text_match_weight × text_match_score +
    category_match_weight × category_bonus +
    popularity_weight × normalized_popularity +
    financing_weight × financing_boost +
    price_weight × price_compatibility
)
```

### Default Weights
| Signal | Weight | Description |
|--------|--------|-------------|
| Text Match | 0.35 | Query relevance to merchant name |
| Category Match | 0.20 | Exact/partial category match |
| Popularity | 0.25 | Normalized merchant popularity |
| Financing | 0.10 | Financing availability boost |
| Price Range | 0.10 | Price compatibility with user target |

### Signal Details

1. **Text Match Score**: Uses fuzzy matching with exact match (1.0), contains (0.9), word overlap (0.6-0.9), and character subsequence matching.

2. **Category Match**: Returns 1.0 for exact match, 0.7 for partial match, 0.0 for mismatch.

3. **Popularity**: Normalized 0-100 score to 0-1 range.

4. **Financing**: Returns 1.0 if required and available, 0.7 if available but not required.

5. **Price Range**: Returns 1.0 if target price is within range, decreases based on distance.

## Tradeoffs Made

1. **SQLite vs PostgreSQL**: Using SQLite for simplicity and portability. For production, PostgreSQL with full-text search would be more appropriate.

2. **In-memory rate limiting**: Simple sliding window implementation. For distributed systems, Redis-based rate limiting would be needed.

3. **Fuzzy matching**: Custom implementation vs. using libraries like `rapidfuzz`. The current approach is sufficient for demonstration but may need optimization for large datasets.

4. **Ranking in application**: Fetching all filtered results and ranking in Python. For large datasets, this should be moved to the database layer.

5. **Synchronous processing**: Using sync SQLAlchemy for simplicity. Async could improve performance under high load.

## How Claude Code Was Used

Claude Code assisted in:
- Designing the project architecture and folder structure
- Implementing the ranking algorithm with configurable weights
- Writing comprehensive test suites for all components
- Creating Docker configuration for containerization
- Setting up CI/CD pipeline with GitHub Actions
- Generating this documentation

## How This Maps to Marketplace Discovery

This service demonstrates core concepts used in real marketplace platforms:

| Feature | Production Equivalent |
|---------|----------------------|
| Text search | Elasticsearch/Algolia |
| Ranking signals | ML-based personalization |
| Rate limiting | API gateway (Kong, AWS API Gateway) |
| Filtering | Faceted search |
| SQLite | Distributed databases |

## Quick Start

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Seed the database
python -m scripts.seed_data

# Run the server
uvicorn app.main:app --reload

# Run tests
pytest tests/ -v
```

### Docker

```bash
# Build and run
docker-compose up --build

# Or build manually
docker build -t marketplace-search .
docker run -p 8000:8000 marketplace-search
```

### API Examples

```bash
# Search for electronics
curl "http://localhost:8000/api/v1/search?query=electronics"

# Filter by category with financing
curl "http://localhost:8000/api/v1/search?category=Fashion&financing_required=true"

# Get merchant details
curl "http://localhost:8000/api/v1/merchant/1"

# Health check
curl "http://localhost:8000/health"
```

## Project Structure

```
marketplace-search/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # SQLAlchemy setup
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── routers/             # API endpoints
│   ├── services/            # Business logic
│   └── middleware/          # Custom middleware
├── scripts/                 # Utility scripts
├── tests/                   # Test suite
├── docs/                    # Documentation
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## License

MIT
