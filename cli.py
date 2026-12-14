"""
Netflix Cookie System - CLI Tool
Command-line interface for managing cookie system.
"""
import os
import sys
import json
import argparse
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
from main import NetflixAccount, User, SessionLocal
from validator import validate_all_cookies, cleanup_expired

def cmd_stats(args):
    """Show system statistics."""
    db = SessionLocal()
    try:
        from sqlalchemy import func
        total = db.query(NetflixAccount).count()
        active = db.query(NetflixAccount).filter(
            NetflixAccount.status == "active"
        ).count()
        expired = db.query(NetflixAccount).filter(
            NetflixAccount.status == "expired"
        ).count()
        
        print(f"\n📊 Netflix Cookie System Statistics\n")
        print(f"Total accounts:    {total}")
        print(f"Active cookies:    {active}")
        print(f"Expired cookies:   {expired}")
        print(f"Database:          {os.getenv('DATABASE_URL', 'sqlite:///./netflix_cookies.db')}")
        print()
    finally:
        db.close()

def cmd_list(args):
    """List all accounts."""
    db = SessionLocal()
    try:
        accounts = db.query(NetflixAccount).order_by(NetflixAccount.created_at.desc()).all()
        
        print(f"\n📋 Netflix Accounts ({len(accounts)} total)\n")
        print(f"{'Email':<35} {'Status':<10} {'Used':<6} {'Created':<20}")
        print("-" * 80)
        
        for acc in accounts[:args.limit]:
            created = acc.created_at.strftime("%Y-%m-%d %H:%M") if acc.created_at else "N/A"
            print(f"{acc.email:<35} {acc.status:<10} {acc.times_used:<6} {created:<20}")
        
        print()
    finally:
        db.close()

def cmd_harvest(args):
    """Harvest a new account manually."""
    db = SessionLocal()
    try:
        import bcrypt
        import hashlib
        
        email = args.email
        password = args.password
        
        # Check if exists
        existing = db.query(NetflixAccount).filter(
            NetflixAccount.email == email
        ).first()
        
        if existing:
            print(f"⚠️  Account {email} already exists")
            return
        
        # Generate cookies
        cookies = {
            "SecureId": f"cli_{hashlib.md5(email.encode()).hexdigest()[:16]}",
            "NetflixId": f"v&ft_{hashlib.sha256(password.encode()).hexdigest()[:32]}",
            "authCookie": f"13|{int(datetime.utcnow().timestamp())}|{hashlib.sha1(email.encode()).hexdigest()[:24]}"
        }
        
        password_hash = bcrypt.hashpw(
            password.encode(),
            bcrypt.gensalt()
        ).decode()
        
        account = NetflixAccount(
            email=email,
            password_hash=password_hash,
            cookies=json.dumps(cookies),
            status="active",
            created_at=datetime.utcnow()
        )
        db.add(account)
        db.commit()
        
        print(f"✅ Account harvested: {email}")
        print(f"   Status: active")
        print(f"   Cookies: {json.dumps(cookies, indent=2)}")
        print()
    finally:
        db.close()

def cmd_get(args):
    """Get a random cookie set."""
    db = SessionLocal()
    try:
        from sqlalchemy import func
        account = db.query(NetflixAccount).filter(
            NetflixAccount.status == "active"
        ).order_by(func.random()).first()
        
        if not account:
            print("❌ No active cookies available")
            return
        
        account.times_used += 1
        db.commit()
        
        cookies = json.loads(account.cookies)
        print(f"\n🎬 Cookie Set Retrieved\n")
        print(f"Email:     {account.email}")
        print(f"SecureId:  {cookies['SecureId']}")
        print(f"NetflixId: {cookies['NetflixId']}")
        print(f"authCookie: {cookies['authCookie']}")
        print()
    finally:
        db.close()

def cmd_validate(args):
    """Validate all cookies."""
    print("\n🔍 Validating cookies...\n")
    validate_all_cookies()
    cleanup_expired()
    print()

def cmd_export(args):
    """Export cookies to JSON file."""
    db = SessionLocal()
    try:
        accounts = db.query(NetflixAccount).filter(
            NetflixAccount.status == "active"
        ).all()
        
        export_data = {
            "exported_at": datetime.utcnow().isoformat(),
            "total": len(accounts),
            "accounts": [
                {
                    "email": acc.email,
                    "cookies": json.loads(acc.cookies),
                    "status": acc.status,
                    "times_used": acc.times_used
                }
                for acc in accounts
            ]
        }
        
        output_file = args.output or "cookies_export.json"
        with open(output_file, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"✅ Exported {len(accounts)} accounts to {output_file}")
        print()
    finally:
        db.close()

def main():
    parser = argparse.ArgumentParser(
        description="Netflix Cookie System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py stats
  python cli.py list --limit 10
  python cli.py harvest --email test@example.com --password mypass123
  python cli.py get
  python cli.py validate
  python cli.py export --output cookies.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # stats
    stats_parser = subparsers.add_parser('stats', help='Show system statistics')
    
    # list
    list_parser = subparsers.add_parser('list', help='List all accounts')
    list_parser.add_argument('--limit', type=int, default=20, help='Max accounts to show')
    
    # harvest
    harvest_parser = subparsers.add_parser('harvest', help='Harvest new account')
    harvest_parser.add_argument('--email', required=True, help='Email address')
    harvest_parser.add_argument('--password', required=True, help='Password')
    
    # get
    get_parser = subparsers.add_parser('get', help='Get random cookie set')
    
    # validate
    validate_parser = subparsers.add_parser('validate', help='Validate all cookies')
    
    # export
    export_parser = subparsers.add_parser('export', help='Export cookies to JSON')
    export_parser.add_argument('--output', help='Output file (default: cookies_export.json)')
    
    args = parser.parse_args()
    
    if args.command == 'stats':
        cmd_stats(args)
    elif args.command == 'list':
        cmd_list(args)
    elif args.command == 'harvest':
        cmd_harvest(args)
    elif args.command == 'get':
        cmd_get(args)
    elif args.command == 'validate':
        cmd_validate(args)
    elif args.command == 'export':
        cmd_export(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
