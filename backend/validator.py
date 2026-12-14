"""
Netflix Cookie Validator
Cron job to validate stored cookies and update status.
"""
import os
import json
import requests
from datetime import datetime
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker

from main import NetflixAccount, SessionLocal, engine

NETFLIX_API_BASE = os.getenv(
    "NETFLIX_API_BASE",
    "https://www.netflix.com/api/shakti/v1facf"
)

def validate_cookie(cookies: dict) -> bool:
    """
    Validate Netflix cookies by making an API request.
    In production: actually call Netflix API with cookies.
    For demo: simulate validation.
    """
    # Simulate API call
    # In production:
    # response = requests.get(
    #     f"{NETFLIX_API_BASE}/account",
    #     cookies=cookies,
    #     timeout=10
    # )
    # return response.status_code == 200
    
    # Demo: assume cookies valid if they have required keys
    required_keys = ["SecureId", "NetflixId", "authCookie"]
    return all(key in cookies for key in required_keys)

def validate_all_cookies():
    """Validate all stored cookies and update status."""
    db = SessionLocal()
    try:
        accounts = db.query(NetflixAccount).all()
        
        for account in accounts:
            cookies = json.loads(account.cookies)
            is_valid = validate_cookie(cookies)
            
            if is_valid:
                account.status = "active"
                account.last_validated = datetime.utcnow()
            else:
                account.status = "expired"
            
            db.commit()
            print(f"Validated {account.email}: {account.status}")
        
        print(f"\n✅ Validation complete: {len(accounts)} accounts checked")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Validation error: {e}")
    finally:
        db.close()

def cleanup_expired():
    """Remove expired cookies older than 30 days."""
    db = SessionLocal()
    try:
        cutoff = datetime.utcnow() - __import__('datetime').timedelta(days=30)
        expired = db.query(NetflixAccount).filter(
            NetflixAccount.status == "expired",
            NetflixAccount.last_validated < cutoff
        ).all()
        
        for account in expired:
            db.delete(account)
            print(f"Deleted expired account: {account.email}")
        
        db.commit()
        print(f"\n✅ Cleanup complete: {len(expired)} expired accounts removed")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Cleanup error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("=== Netflix Cookie Validator ===\n")
    validate_all_cookies()
    cleanup_expired()
