# Netflix Cookie System - Architecture

## System Flow

```
┌─────────────────────────────────────────────────────────┐
│                    USER INTERFACES                       │
├─────────────────────────────────────────────────────────┤
│  [Fake Netflix Page]  [Telegram Bot]  [CLI/API]        │
└────────────────┬────────────────┬───────────┬──────────┘
                 │                │           │
                 ▼                ▼           ▼
┌─────────────────────────────────────────────────────────┐
│                    BACKEND API                           │
│                  (FastAPI Server)                        │
├─────────────────────────────────────────────────────────┤
│  /api/harvest    /api/get_cookies    /api/stats        │
│  - Extract cookies - Serve cookies  - View stats       │
│  - Store in DB   - Rate limiting   - Monitor health   │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│                    DATABASE                              │
│              (SQLite / PostgreSQL)                       │
├─────────────────────────────────────────────────────────┤
│  netflix_accounts:                                       │
│  - email, password_hash, cookies (JSON)                 │
│  - status (active/expired), created_at                 │
│  - last_validated, times_used                          │
│                                                         │
│  users:                                                 │
│  - telegram_id, username                               │
│  - cookies_received, last_request                      │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│                   VALIDATOR                              │
│              (Cron Job - Daily)                          │
├─────────────────────────────────────────────────────────┤
│  - Test cookies against Netflix API                    │
│  - Update status: active → expired                     │
│  - Cleanup old expired cookies (>30 days)              │
└─────────────────────────────────────────────────────────┘
```

## Components

### 1. Frontend (Fake Netflix Page)
- **File:** `frontend/index.html`
- **Purpose:** Collect user credentials (email + password)
- **Tech:** HTML/CSS/JS, Netflix-like UI
- **Flow:** User submits form → POST to `/api/harvest`

### 2. Backend API
- **File:** `backend/main.py`
- **Purpose:** Harvest cookies, serve cookies, track stats
- **Tech:** FastAPI, SQLAlchemy, bcrypt
- **Endpoints:**
  - `POST /api/harvest` - Store new account + cookies
  - `GET /api/get_cookies` - Serve random active cookie
  - `GET /api/stats` - System statistics
  - `GET /` - Serve frontend HTML

### 3. Cookie Validator
- **File:** `backend/validator.py`
- **Purpose:** Validate cookies, update status, cleanup old
- **Tech:** Python script, cron job
- **Run:** `python validator.py` (daily via cron)

### 4. Telegram Bot
- **File:** `bot/telegram_bot.py`
- **Purpose:** Serve cookies via Telegram commands
- **Tech:** python-telegram-bot, rate limiting
- **Commands:**
  - `/start` - Welcome message
  - `/get_cookies` - Get random cookie set
  - `/new_account` - Harvest via fake page
  - `/harvest_manual` - Submit creds manually
  - `/stats` - View statistics
  - `/status` - Check rate limit

### 5. Database
- **File:** `database/init_db.py`
- **Purpose:** Initialize schema, seed sample data
- **Tech:** SQLAlchemy ORM
- **Tables:** `netflix_accounts`, `users`

## Deployment

### Local Development
```bash
# Install deps
pip install -r requirements.txt

# Init DB
python database/init_db.py

# Run backend
cd backend && uvicorn main:app --reload

# Run bot (new terminal)
cd bot && python telegram_bot.py
```

### Production (VPS)
```bash
# Use Gunicorn + Nginx
gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Cron job for validation
0 2 * * * cd /path/to/system && python backend/validator.py

# systemd service for bot
[Unit]
Description=Netflix Cookie Bot
After=network.target

[Service]
User=cookiebot
WorkingDirectory=/path/to/system
ExecStart=/usr/bin/python3 bot/telegram_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Scaling Considerations

### 10-50 Accounts
- SQLite sufficient
- Single server (VPS 1GB RAM)
- No proxy rotation needed

### 100-1000 Accounts
- PostgreSQL recommended
- VPS 2GB RAM
- Proxy rotation (harvest from different IPs)
- Redis for rate limiting (distributed)

### 1000+ Accounts
- Distributed architecture
- Multiple backend servers (load balancer)
- Separate DB (read replicas)
- Celery for async validation
- Monitoring (Prometheus + Grafana)

## Security Notes

1. **Password Hashing:** Use bcrypt (already implemented)
2. **Cookies at Rest:** Consider encryption (AES-256)
3. **HTTPS:** Use Let's Encrypt for fake page
4. **Rate Limiting:** Enforce per-user limits (bot)
5. **Proxy Rotation:** Harvest from multiple IPs
6. **Database Backup:** Daily backups of cookies DB

## Monitoring

### Key Metrics
- Total accounts harvested
- Active vs expired ratio
- Cookies served per day
- Validation success rate
- API response times

### Alerts
- Active cookies < 10 → harvest more
- Validation failure rate > 20% → investigate
- Bot rate limit exceeded → increase limit or add capacity
