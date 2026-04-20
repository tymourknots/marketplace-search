#!/usr/bin/env python3
"""
Seed script to populate the database with sample merchants.
Run with: python -m scripts.seed_data
"""

import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import SessionLocal, engine, Base
from app.models.merchant import Merchant

# Sample merchant data across various categories
MERCHANTS = [
    # Electronics
    {"name": "TechZone Electronics", "category": "Electronics", "min_price": 50, "max_price": 2000, "popularity_score": 85, "financing_available": True},
    {"name": "Digital Dreams", "category": "Electronics", "min_price": 100, "max_price": 5000, "popularity_score": 72, "financing_available": True},
    {"name": "Gadget Galaxy", "category": "Electronics", "min_price": 25, "max_price": 1500, "popularity_score": 68, "financing_available": False},
    {"name": "Smart Home Solutions", "category": "Electronics", "min_price": 75, "max_price": 800, "popularity_score": 55, "financing_available": True},
    {"name": "Audio Experts", "category": "Electronics", "min_price": 30, "max_price": 3000, "popularity_score": 62, "financing_available": False},

    # Fashion
    {"name": "Urban Style Co", "category": "Fashion", "min_price": 20, "max_price": 500, "popularity_score": 91, "financing_available": False},
    {"name": "Luxe Fashion House", "category": "Fashion", "min_price": 100, "max_price": 2500, "popularity_score": 78, "financing_available": True},
    {"name": "Streetwear Central", "category": "Fashion", "min_price": 30, "max_price": 300, "popularity_score": 83, "financing_available": False},
    {"name": "Classic Menswear", "category": "Fashion", "min_price": 50, "max_price": 800, "popularity_score": 65, "financing_available": True},
    {"name": "Sustainable Threads", "category": "Fashion", "min_price": 40, "max_price": 400, "popularity_score": 58, "financing_available": False},

    # Home & Garden
    {"name": "Home Essentials Plus", "category": "Home", "min_price": 15, "max_price": 1200, "popularity_score": 76, "financing_available": True},
    {"name": "Modern Living Store", "category": "Home", "min_price": 50, "max_price": 3000, "popularity_score": 69, "financing_available": True},
    {"name": "Garden Paradise", "category": "Home", "min_price": 10, "max_price": 500, "popularity_score": 52, "financing_available": False},
    {"name": "Furniture Factory Outlet", "category": "Home", "min_price": 100, "max_price": 5000, "popularity_score": 81, "financing_available": True},
    {"name": "Kitchen & Beyond", "category": "Home", "min_price": 25, "max_price": 800, "popularity_score": 63, "financing_available": False},

    # Sports & Outdoors
    {"name": "Athletic Gear Pro", "category": "Sports", "min_price": 20, "max_price": 600, "popularity_score": 88, "financing_available": False},
    {"name": "Outdoor Adventures", "category": "Sports", "min_price": 30, "max_price": 1500, "popularity_score": 74, "financing_available": True},
    {"name": "Fitness First", "category": "Sports", "min_price": 15, "max_price": 2000, "popularity_score": 79, "financing_available": True},
    {"name": "Cycling World", "category": "Sports", "min_price": 50, "max_price": 4000, "popularity_score": 61, "financing_available": True},
    {"name": "Sports Nutrition Hub", "category": "Sports", "min_price": 10, "max_price": 200, "popularity_score": 56, "financing_available": False},

    # Beauty & Personal Care
    {"name": "Beauty Boutique", "category": "Beauty", "min_price": 10, "max_price": 300, "popularity_score": 86, "financing_available": False},
    {"name": "Skincare Specialists", "category": "Beauty", "min_price": 20, "max_price": 500, "popularity_score": 71, "financing_available": False},
    {"name": "Fragrance World", "category": "Beauty", "min_price": 30, "max_price": 400, "popularity_score": 64, "financing_available": False},
    {"name": "Natural Beauty Co", "category": "Beauty", "min_price": 15, "max_price": 200, "popularity_score": 59, "financing_available": False},
    {"name": "Salon Supplies Direct", "category": "Beauty", "min_price": 5, "max_price": 1000, "popularity_score": 47, "financing_available": True},

    # Books & Media
    {"name": "Book Haven", "category": "Books", "min_price": 5, "max_price": 100, "popularity_score": 82, "financing_available": False},
    {"name": "Media Megastore", "category": "Books", "min_price": 10, "max_price": 200, "popularity_score": 67, "financing_available": False},
    {"name": "Academic Resources", "category": "Books", "min_price": 20, "max_price": 500, "popularity_score": 54, "financing_available": True},
    {"name": "Comic Universe", "category": "Books", "min_price": 5, "max_price": 150, "popularity_score": 73, "financing_available": False},
    {"name": "Vinyl Records & More", "category": "Books", "min_price": 15, "max_price": 300, "popularity_score": 49, "financing_available": False},
]


def seed_database():
    """Create tables and seed with sample data."""
    # Create tables
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Check if data already exists
        existing_count = db.query(Merchant).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} merchants. Skipping seed.")
            return

        # Add merchants
        for merchant_data in MERCHANTS:
            merchant = Merchant(**merchant_data)
            db.add(merchant)

        db.commit()
        print(f"Successfully seeded {len(MERCHANTS)} merchants.")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
