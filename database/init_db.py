"""
Database initialization script.
Creates tables and seeds sample data.
"""
import os
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
from main import NetflixAccount, User, SessionLocal, engine, Base

def init_db():
    """Initialize database with sample data."""
    print("=== Initializing Database ===\n")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created")
    
    db = SessionLocal()
    try:
        # Check if already has data
        count = db.query(NetflixAccount).count()
        if count > 0:
            print(f"⚠️ Database already has {count} accounts. Skipping seed.")
            return
        
        # Seed sample accounts
        sample_accounts = [
            {
                "email": "demo1@example.com",
                "password": "***",
                "cookies": {
                    "SecureId": "sim_demo1_abc123",
                    "NetflixId": "v&ft_demo1_xyz789",
                    "authCookie": "13|1702345678|demo1token"
                }
            },
            {
                "email": "demo2@example.com",
                "password": "***",
                "cookies": {
                    "SecureId": "sim_demo2_def456",
                    "NetflixId": "v&ft_demo2_uvw012",
                    "authCookie": "13|1702345679|demo2token"
                }
            },
            {
                "email": "demo3@example.com",
                "password": "***",
                "cookies": {
                    "SecureId": "sim_demo3_ghi789",
                    "NetflixId": "v&ft_demo3_jkl012",
                    "authCookie": "13|1702345680|demo3token"
                }
            }
        ]
        
        import bcrypt
        for acc in sample_accounts:
            password_hash = bcrypt.hashpw(
                acc["password"].encode(),
                bcrypt.gensalt()
            ).decode()
            
            account = NetflixAccount(
                email=acc["email"],
                password_hash=password_hash,
                cookies=json.dumps(acc["cookies"]),
                status="active",
                created_at=datetime.utcnow()
            )
            db.add(account)
            print(f"✅ Seeded: {acc['email']}")
        
        db.commit()
        print(f"\n✅ Database initialized with {len(sample_accounts)} sample accounts")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
