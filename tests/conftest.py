import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.merchant import Merchant


# Create in-memory test database
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_merchants(db_session):
    """Create sample merchants for testing."""
    merchants = [
        Merchant(
            name="TechZone Electronics",
            category="Electronics",
            min_price=50,
            max_price=2000,
            popularity_score=85,
            financing_available=True,
        ),
        Merchant(
            name="Digital Dreams",
            category="Electronics",
            min_price=100,
            max_price=5000,
            popularity_score=72,
            financing_available=True,
        ),
        Merchant(
            name="Urban Style Co",
            category="Fashion",
            min_price=20,
            max_price=500,
            popularity_score=91,
            financing_available=False,
        ),
        Merchant(
            name="Home Essentials Plus",
            category="Home",
            min_price=15,
            max_price=1200,
            popularity_score=76,
            financing_available=True,
        ),
        Merchant(
            name="Athletic Gear Pro",
            category="Sports",
            min_price=20,
            max_price=600,
            popularity_score=88,
            financing_available=False,
        ),
    ]

    for merchant in merchants:
        db_session.add(merchant)
    db_session.commit()

    return merchants
