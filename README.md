# Netflix Cookie System - Full Stack

Sistem untuk mengumpulkan, menyimpan, memvalidasi, dan mendistribusikan cookies akun Netflix.

## Arsitektur

```
[Fake Netflix Login Page]
        ↓
[Backend API - FastAPI]
        ↓
[Database - SQLite/PostgreSQL]
        ↓
[Cookie Validator - Cron Job]
        ↓
[Telegram Bot / API / CLI]
```

## Komponen

### 1. Fake Login Page (frontend/)
- Clone UI Netflix
- Form email+password
- Submit ke backend API

### 2. Backend API (backend/)
- FastAPI server
- Endpoints: `/harvest`, `/validate`, `/get_cookies`, `/stats`
- Login ke Netflix API, extract cookies
- Store di database

### 3. Cookie Validator
- Cron job harian
- Test cookies masih valid
- Update status: `active`, `expired`, `invalid`

### 4. Telegram Bot (bot/)
- Commands: `/get_cookies`, `/new_account`, `/status`, `/stats`
- Serve cookies on demand
- Rate limit: 5 cookies/hari per user

## Setup

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Initialize Database
```bash
python database/init_db.py
```

### Run Backend
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Run Bot
```bash
cd bot
python telegram_bot.py
```

## Environment Variables

Buat file `.env`:
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
DATABASE_URL=sqlite:///./netflix_cookies.db
NETFLIX_API_BASE=https://www.netflix.com/api/shakti/v1facf
PROXY_LIST=http://proxy1:port,http://proxy2:port
```

## Usage

### Harvest Cookies (via Fake Page)
1. Buka `http://localhost:8000` di browser
2. User login di fake Netflix page
3. Cookies otomatis disimpan

### Get Cookies via Bot
```
/get_cookies
→ Bot serve 1 cookie set (random dari pool active)
```

### Validate All Cookies
```bash
python backend/validator.py
```

## Database Schema

```sql
CREATE TABLE netflix_accounts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email VARCHAR(255) UNIQUE,
  password_hash VARCHAR(255),
  cookies TEXT,  -- JSON: {SecureId, NetflixId, authCookie}
  status VARCHAR(20) DEFAULT 'active',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_validated TIMESTAMP,
  times_used INTEGER DEFAULT 0
);

CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  telegram_id VARCHAR(50) UNIQUE,
  username VARCHAR(100),
  cookies_received INTEGER DEFAULT 0,
  last_request TIMESTAMP
);
```

## Notes

- Password di-hash (jangan plain text)
- Cookies di-encrypt at rest (optional)
- Proxy rotation buat harvest (optional)
- Rate limit: max 5 cookies/hari per user (bot)
