# Interview Cheat Sheet: Marketplace Search Service

## 30-Second Pitch
"I built a merchant discovery API that searches, filters, and ranks results using a weighted scoring algorithm. It combines multiple signals like text relevance, popularity, and price compatibility to surface the best matches—similar to how real marketplace platforms rank search results."

---

## Quick Stats
- **Stack**: Python, FastAPI, SQLAlchemy, Pydantic, SQLite
- **Tests**: 43 passing (unit + integration)
- **Endpoints**: 3 (`/search`, `/merchant/{id}`, `/health`)
- **Seed Data**: 30 merchants across 6 categories

---

## Architecture (Talk Track)

```
Request → Rate Limiter → Router → Search Service → Ranking Service
                                        ↓
                                   SQLAlchemy ORM → SQLite
```

**Key components:**
1. **API Layer** - FastAPI with Pydantic validation
2. **Service Layer** - Business logic separated from routes
3. **Ranking Module** - Configurable weighted scoring
4. **Middleware** - Sliding window rate limiter

---

## The Ranking Algorithm (The Interesting Part)

```python
score = (0.35 × text_match) + (0.20 × category) + (0.25 × popularity)
      + (0.10 × financing) + (0.10 × price_compatibility)
```

**Five signals:**
| Signal | Weight | What it measures |
|--------|--------|------------------|
| Text Match | 35% | Query relevance (fuzzy matching) |
| Category | 20% | Exact/partial category match |
| Popularity | 25% | Merchant popularity score |
| Financing | 10% | Availability boost when required |
| Price Range | 10% | Target price within merchant's range |

**Why these weights?**
- Text match highest because user intent matters most
- Popularity second because social proof drives conversions
- Category ensures filtering works with ranking
- Financing/price are tie-breakers

---

## Technical Decisions & Tradeoffs

| Decision | Why | Production Alternative |
|----------|-----|----------------------|
| SQLite | Simple, portable, no setup | PostgreSQL with full-text search |
| In-memory rate limiting | Works for single instance | Redis for distributed |
| Rank in Python | Flexibility, easy to tune | Database-side scoring for scale |
| Custom fuzzy match | No dependencies | `rapidfuzz` or Elasticsearch |
| Sync SQLAlchemy | Simpler code | Async for high concurrency |

---

## Common Interview Questions

### "Why FastAPI over Flask/Django?"
- Automatic OpenAPI docs
- Native async support
- Pydantic validation built-in
- Type hints throughout

### "How would you scale this?"
1. Replace SQLite with PostgreSQL
2. Add Redis for rate limiting + caching
3. Use Elasticsearch for text search
4. Move ranking to async workers for large result sets
5. Add read replicas for search queries

### "How does the fuzzy matching work?"
Simple subsequence matching—counts characters from query that appear in order within the merchant name. Not Levenshtein (which counts edits), but fast and good enough for autocomplete-style matching.

### "Why not use ML for ranking?"
For a portfolio project, explainable weights are better. In production, you'd likely:
- Start with rule-based (like this)
- Collect click/conversion data
- Train a learning-to-rank model
- A/B test against baseline

### "What's the rate limiter algorithm?"
Sliding window—stores timestamps per IP, removes expired ones, counts remaining. O(n) cleanup but simple. Production would use token bucket or leaky bucket with Redis.

### "How would you add personalization?"
- User preference signals (past purchases, browsing history)
- Collaborative filtering ("users like you also bought")
- Add user_id to ranking function, fetch preferences, add new weight

---

## Code Locations (Quick Reference)

| Component | File |
|-----------|------|
| Ranking logic | `app/services/ranking.py` |
| Search + filtering | `app/services/search.py` |
| API endpoints | `app/routers/search.py` |
| Rate limiter | `app/middleware/rate_limit.py` |
| Merchant model | `app/models/merchant.py` |
| Config/weights | `app/config.py` |

---

## Commands to Demo

```bash
# Setup
pip install -r requirements.txt
python -m scripts.seed_data

# Run
uvicorn app.main:app --reload

# Test
pytest tests/ -v

# API calls
curl "localhost:8000/api/v1/search?query=electronics"
curl "localhost:8000/api/v1/search?category=Fashion&financing_required=true"
curl "localhost:8000/api/v1/merchant/1"
```

---

## Buzzwords to Drop Naturally
- "Weighted scoring / ranking signals"
- "Fuzzy matching"
- "Sliding window rate limiting"
- "Separation of concerns"
- "Dependency injection" (FastAPI's `Depends`)
- "Pydantic validation at the boundary"
- "Repository pattern" (SearchService wraps DB access)

  Core Components

  - app/main.py - FastAPI application entry point
  - app/config.py - Configuration with environment variable support
  - app/database.py - SQLAlchemy setup with session management
  - app/models/merchant.py - Merchant model with all required fields
  - app/schemas/merchant.py - Pydantic schemas for validation

  Services (The Heart)

  - app/services/ranking.py - Core ranking module with 5 weighted signals:
    - Text match (0.35) - fuzzy matching
    - Category match (0.20)
    - Popularity (0.25)
    - Financing (0.10)
    - Price range (0.10)
  - app/services/search.py - Search service combining filtering + ranking

  API Layer

  - app/routers/search.py - REST endpoints (/api/v1/search, /api/v1/merchant/{id})
  - app/middleware/rate_limit.py - In-memory sliding window rate limiter

  Infrastructure

  - Dockerfile & docker-compose.yml - Containerization
  - .github/workflows/ci.yml - CI pipeline (pytest + Docker build)
  - scripts/seed_data.py - Seeds 30 realistic merchants

  Documentation

  - README.md - Comprehensive documentation
  - docs/uml_diagram.puml - Architecture diagram

  To Run

  pip install -r requirements.txt
  python -m scripts.seed_data
  uvicorn app.main:app --reload


  ● Alright, let's trace a request from start to finish.

  ---
  Step 1: Request comes in

  Someone hits:
  GET /api/v1/search?query=electronics&max_price=500

  This lands in app/routers/search.py. FastAPI automatically:
  - Parses the query params (query, max_price)
  - Validates them using Pydantic (is max_price a number? is it positive?)
  - Rejects bad requests with a 422 error

  @router.get("/api/v1/search")
  def search_merchants(
      query: Optional[str] = None,
      max_price: Optional[float] = Query(None, ge=0),  # ge=0 means "must be >= 0"
      ...
  )

  ---
  Step 2: Search Service queries the database

  The router calls SearchService.search() in app/services/search.py.

  First, it builds a database query with filters:

  query = self.db.query(Merchant)  # Start with "SELECT * FROM merchants"

  if params.category:
      query = query.filter(Merchant.category == params.category)  # Add WHERE clause

  if params.max_price:
      query = query.filter(Merchant.min_price <= params.max_price)  # Only merchants selling within budget

  This gets us a list of merchants that match the filters. But they're in no particular order.

  ---
  Step 3: Ranking Service scores each merchant

  Now the interesting part. For each merchant, we calculate a score.

  app/services/ranking.py has a calculate_score() method:

  def calculate_score(self, merchant, query, target_price, ...):

      # Score each signal from 0.0 to 1.0
      text_score = self._calculate_text_match(merchant.name, query)      # "electronics" vs "TechZone Electronics"
      category_score = self._calculate_category_match(...)               # Did they filter by category?
      popularity_score = merchant.popularity_score / 100                 # Normalize 85 -> 0.85
      financing_score = ...                                              # Bonus if they offer financing
      price_score = self._calculate_price_score(...)                     # Is target price in their range?

      # Weighted sum
      total = (0.35 * text_score) + (0.25 * popularity_score) + ...

      return total  # e.g., 0.74

  Example for "TechZone Electronics":
  - Text match: "electronics" is in the name → 0.9
  - Popularity: 85/100 → 0.85
  - Price: $500 is within $50-$2000 → 1.0
  - Financing: has it → 0.7

  Score = (0.35 × 0.9) + (0.25 × 0.85) + (0.10 × 1.0) + (0.10 × 0.7) + ... = 0.74

  ---
  Step 4: Sort by score, return results

  Back in the search service:

  # Score everyone
  ranked = []
  for merchant in merchants:
      score = self.ranking_service.calculate_score(merchant, ...)
      ranked.append((merchant, score))

  # Sort highest score first
  ranked.sort(key=lambda x: x[1], reverse=True)

  # Apply pagination (limit=20, offset=0)
  page = ranked[offset : offset + limit]

  ---
  Step 5: Response goes out

  Pydantic serializes it to JSON:

  {
    "results": [
      {
        "id": 1,
        "name": "TechZone Electronics",
        "category": "Electronics",
        "score": 0.74,
        ...
      },
      ...
    ],
    "total": 30,
    "limit": 20,
    "offset": 0
  }

  ---
  Bonus: Rate limiting

  Before any of this, the request passes through app/middleware/rate_limit.py.

  It tracks requests per IP address:
  # Simplified logic
  requests_from_this_ip = count_recent_requests(client_ip, last_60_seconds)

  if requests_from_this_ip > 100:
      return 429 Too Many Requests

  # Otherwise, let it through

  ---
  The flow in one picture

  User Request
       ↓
  [Rate Limiter] — too many requests? → 429 error
       ↓
  [Router] — validate params with Pydantic
       ↓
  [Search Service] — query DB with filters
       ↓
  [Ranking Service] — score each merchant
       ↓
  Sort by score → paginate → return JSON

  That's the whole thing.