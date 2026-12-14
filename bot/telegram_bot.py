"""
Netflix Cookie System - Telegram Bot
Serves cookies on demand via Telegram commands.
"""
import os
import json
import logging
from datetime import datetime, timedelta
from collections import defaultdict

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Import from backend
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
from main import NetflixAccount, User, SessionLocal

# Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
RATE_LIMIT_PER_DAY = 5  # max cookies per user per day

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Rate limiting (in-memory, reset daily)
user_requests = defaultdict(list)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    welcome_text = """
🎬 *Netflix Cookie System*

Available commands:
/get_cookies - Get a random active cookie set
/new_account - Harvest new account (via fake page)
/stats - View system statistics
/status - Check your rate limit

*Rate Limit:* {}/ cookies per day per user
    """.format(RATE_LIMIT_PER_DAY)
    
    await update.message.reply_text(welcome_text, parse_mode='Markdown')

async def get_cookies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /get_cookies command."""
    user_id = str(update.effective_user.id)
    today = datetime.utcnow().date()
    
    # Check rate limit
    user_requests[user_id] = [
        req for req in user_requests[user_id]
        if req.date() == today
    ]
    
    if len(user_requests[user_id]) >= RATE_LIMIT_PER_DAY:
        await update.message.reply_text(
            f"❌ Rate limit reached ({RATE_LIMIT_PER_DAY}/day). "
            f"Try again tomorrow."
        )
        return
    
    # Get random cookie from database
    db = SessionLocal()
    try:
        from sqlalchemy import func
        account = db.query(NetflixAccount).filter(
            NetflixAccount.status == "active"
        ).order_by(func.random()).first()
        
        if not account:
            await update.message.reply_text(
                "❌ No active cookies available. "
                "Harvest new accounts via /new_account"
            )
            return
        
        # Mark as used
        account.times_used += 1
        db.commit()
        
        # Track request
        user_requests[user_id].append(datetime.utcnow())
        
        # Update user stats
        user = db.query(User).filter(User.telegram_id == user_id).first()
        if not user:
            user = User(
                telegram_id=user_id,
                username=update.effective_user.username,
                cookies_received=1,
                last_request=datetime.utcnow()
            )
            db.add(user)
        else:
            user.cookies_received += 1
            user.last_request = datetime.utcnow()
        db.commit()
        
        # Format response
        cookies = json.loads(account.cookies)
        cookie_text = f"""
✅ *Cookie Set Retrieved*

*Email:* `{account.email}`
*SecureId:* `{cookies['SecureId']}`
*NetflixId:* `{cookies['NetflixId']}`
*authCookie:* `{cookies['authCookie']}`

*Usage:*
1. Open Netflix in browser
2. Open DevTools (F12) → Application → Cookies
3. Add these cookies manually
4. Refresh page → logged in!

*Rate Limit:* {len(user_requests[user_id])}/{RATE_LIMIT_PER_DAY} used today
        """
        
        await update.message.reply_text(cookie_text, parse_mode='Markdown')
        
        logger.info(f"User {user_id} retrieved cookie for {account.email}")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")
        logger.error(f"Error in get_cookies: {e}")
    finally:
        db.close()

async def new_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /new_account command."""
    await update.message.reply_text(
        "🌐 *Harvest New Account*\n\n"
        "Visit the fake Netflix login page:\n"
        "http://your-server:8000\n\n"
        "Or use /harvest_manual to submit credentials directly.",
        parse_mode='Markdown'
    )

async def harvest_manual(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /harvest_manual command - submit credentials manually."""
    if not context.args or len(context.args) < 2:
        await update.message.reply_text(
            "Usage: /harvest_manual email password\n"
            "Example: /harvest_manual user@example.com mypassword123",
            parse_mode='Markdown'
        )
        return
    
    email = context.args[0]
    password = context.args[1]
    
    # Simulate harvest (same as API)
    import hashlib
    cookies = {
        "SecureId": f"bot_{hashlib.md5(email.encode()).hexdigest()[:16]}",
        "NetflixId": f"v&ft_{hashlib.sha256(password.encode()).hexdigest()[:32]}",
        "authCookie": f"13|{datetime.utcnow().timestamp()}|{hashlib.sha1(email.encode()).hexdigest()[:24]}"
    }
    
    db = SessionLocal()
    try:
        # Check if exists
        existing = db.query(NetflixAccount).filter(
            NetflixAccount.email == email
        ).first()
        
        if existing:
            await update.message.reply_text(
                f"⚠️ Account {email} already harvested."
            )
            return
        
        import bcrypt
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
        
        await update.message.reply_text(
            f"✅ Account harvested: {email}\n"
            f"Status: active\n"
            f"Use /get_cookies to retrieve cookie sets.",
            parse_mode='Markdown'
        )
        
        logger.info(f"Manual harvest: {email}")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")
        logger.error(f"Error in harvest_manual: {e}")
    finally:
        db.close()

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command."""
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
        
        stats_text = f"""
📊 *System Statistics*

*Total Accounts:* {total}
*Active Cookies:* {active}
*Expired Cookies:* {expired}

*Database:* SQLite
*Last Updated:* {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}
        """
        
        await update.message.reply_text(stats_text, parse_mode='Markdown')
    finally:
        db.close()

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command - check user's rate limit."""
    user_id = str(update.effective_user.id)
    today = datetime.utcnow().date()
    
    # Count today's requests
    today_requests = [
        req for req in user_requests[user_id]
        if req.date() == today
    ]
    
    remaining = RATE_LIMIT_PER_DAY - len(today_requests)
    
    status_text = f"""
👤 *Your Status*

*User ID:* `{user_id}`
*Cookies Used Today:* {len(today_requests)}/{RATE_LIMIT_PER_DAY}
*Remaining:* {remaining}

*Resets:* Midnight UTC
    """
    
    await update.message.reply_text(status_text, parse_mode='Markdown')

def main():
    """Start the bot."""
    if TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ Please set TELEGRAM_BOT_TOKEN in .env file")
        print("Get one from @BotFather on Telegram")
        return
    
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("get_cookies", get_cookies))
    application.add_handler(CommandHandler("new_account", new_account))
    application.add_handler(CommandHandler("harvest_manual", harvest_manual))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("status", status))
    
    print("🤖 Netflix Cookie Bot starting...")
    print(f"Rate limit: {RATE_LIMIT_PER_DAY} cookies/day per user")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
