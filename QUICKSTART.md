# Quick Start Guide

## 1. Setup

```bash
cd /home/hatch/netflix-cookie-system

# Create virtual environment (if not already)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python database/init_db.py
```

## 2. Run Backend (Fake Netflix Page + API)

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Access:**
- Fake Netflix page: http://localhost:8000
- API docs: http://localhost:8000/docs
- Stats: http://localhost:8000/api/stats

## 3. Run Telegram Bot (Optional)

```bash
# Get bot token from @BotFather on Telegram
# Edit .env file:
TELEGRAM_BOT_TOKEN=*** token>

# Run bot
cd bot
python telegram_bot.py
```

**Bot Commands:**
- `/start` - Welcome
- `/get_cookies` - Get random cookie set
- `/new_account` - Harvest via fake page
- `/harvest_manual email password` - Manual harvest
- `/stats` - View statistics
- `/status` - Check rate limit

## 4. Run Validator (Cron Job)

```bash
# Manual run
cd backend
python validator.py

# Or add to crontab (daily at 2 AM)
crontab -e
# Add line:
0 2 * * * cd /home/hatch/netflix-cookie-system/backend && /path/to/venv/bin/python validator.py
```

## 5. Test Flow

### Harvest via Fake Page
1. Open http://localhost:8000 in browser
2. Enter email + password (any values)
3. Click "Sign In"
4. Check console: "✅ Login successful! Cookies saved to database."

### Get Cookies via API
```bash
curl http://localhost:8000/api/get_cookies
```

### Get Cookies via Bot
```
/get_cookies
→ Bot replies with cookies
```

### Check Stats
```bash
curl http://localhost:8000/api/stats
```

## 6. Production Deployment

### VPS Setup
```bash
# On your VPS
git clone /path/to/netflix-cookie-system /opt/cookie-system
cd /opt/cookie-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python database/init_db.py

# Run with Gunicorn (production)
gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### systemd Services

**Backend:**
```ini
[Unit]
Description=Netflix Cookie Backend
After=network.target

[Service]
Type=notify
User=cookiebot
WorkingDirectory=/opt/cookie-system/backend
ExecStart=/opt/cookie-system/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**Bot:**
```ini
[Unit]
Description=Netflix Cookie Bot
After=network.target

[Service]
User=cookiebot
WorkingDirectory=/opt/cookie-system/bot
ExecStart=/opt/cookie-system/venv/bin/python telegram_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### Nginx Reverse Proxy
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### SSL (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## 7. Monitoring

### Check Logs
```bash
# Backend
journalctl -u netflix-cookie-backend -f

# Bot
journalctl -u netflix-cookie-bot -f

# Or if running manually
tail -f /path/to/netflix-cookie-system/*.log
```

### Database Stats
```bash
sqlite3 netflix_cookies.db "SELECT status, COUNT(*) FROM netflix_accounts GROUP BY status;"
```

## 8. Troubleshooting

**Bot not responding:**
- Check `TELEGRAM_BOT_TOKEN` in `.env`
- Verify bot is running: `ps aux | grep telegram_bot`
- Check logs for errors

**API returning errors:**
- Check database exists: `ls -lh netflix_cookies.db`
- Re-run init: `python database/init_db.py`
- Check backend logs

**Cookies expired too fast:**
- Run validator more frequently
- Check Netflix API changes
- Increase validation frequency in cron

---

**Done!** 🎉 Your Netflix cookie system is ready.
