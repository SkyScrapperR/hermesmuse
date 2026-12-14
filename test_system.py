"""
Netflix Cookie System - Unit Tests
Run with: pytest test_system.py -v
"""
import pytest
import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from main import app, NetflixAccount, SessionLocal, engine, Base
from fastapi.testclient import TestClient

client = TestClient(app)

@pytest.fixture(scope="module")
def db():
    """Create test database."""
    Base.metadata.create_all(bind=engine)
    yield SessionLocal()
    Base.metadata.drop_all(bind=engine)

class TestStats:
    def test_stats_endpoint(self):
        """Test /api/stats returns valid structure."""
        r = client.get("/api/stats")
        assert r.status_code == 200
        data = r.json()
        assert "total_accounts" in data
        assert "active_cookies" in data
        assert "expired_cookies" in data

class TestHarvest:
    def test_harvest_success(self):
        """Test /api/harvest with valid data."""
        r = client.post("/api/harvest", json={
            "email": "pytest@example.com",
            "password": "***",
            "remember": True
        })
        assert r.status_code == 200
        data = r.json()
        assert data["success"] is True
        assert "cookies" in data
        assert "SecureId" in data["cookies"]
        assert "NetflixId" in data["cookies"]
        assert "authCookie" in data["cookies"]
    
    def test_harvest_duplicate(self):
        """Test /api/harvest rejects duplicate email."""
        # First harvest
        client.post("/api/harvest", json={
            "email": "duplicate@example.com",
            "password": "***",
            "remember": True
        })
        # Second harvest (duplicate)
        r = client.post("/api/harvest", json={
            "email": "duplicate@example.com",
            "password": "***",
            "remember": True
        })
        assert r.status_code == 200
        data = r.json()
        assert data["success"] is False
        assert "already harvested" in data["message"].lower()

class TestGetCookies:
    def test_get_cookies_success(self):
        """Test /api/get_cookies returns valid cookie set."""
        # Harvest first
        client.post("/api/harvest", json={
            "email": "getcookie@example.com",
            "password": "***",
            "remember": True
        })
        # Get cookie
        r = client.get("/api/get_cookies")
        assert r.status_code == 200
        data = r.json()
        assert data["success"] is True
        assert "cookies" in data
        assert "account_email" in data

class TestExport:
    def test_export_endpoint(self):
        """Test /api/export returns JSON with accounts."""
        r = client.get("/api/export")
        assert r.status_code == 200
        data = r.json()
        assert "exported_at" in data
        assert "total" in data
        assert "accounts" in data
        assert isinstance(data["accounts"], list)

class TestAccounts:
    def test_list_accounts(self):
        """Test /api/accounts returns list."""
        r = client.get("/api/accounts")
        assert r.status_code == 200
        data = r.json()
        assert "accounts" in data
        assert isinstance(data["accounts"], list)
        if len(data["accounts"]) > 0:
            acc = data["accounts"][0]
            assert "email" in acc
            assert "cookies" in acc
            assert "status" in acc

class TestValidate:
    def test_validate_endpoint(self):
        """Test /api/validate runs validation."""
        # Harvest some accounts
        for i in range(3):
            client.post("/api/harvest", json={
                "email": f"validate{i}@example.com",
                "password": "***",
                "remember": True
            })
        # Validate
        r = client.post("/api/validate")
        assert r.status_code == 200
        data = r.json()
        assert "validated" in data
        assert "expired" in data
        assert data["validated"] >= 3

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
