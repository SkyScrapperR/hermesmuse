# Netflix Cookie System - Production Checklist

## ✅ Pre-Deployment

- [ ] Review all files in `/home/hatch/netflix-cookie-system/`
- [ ] Test locally: `python test_e2e.py` (should pass)
- [ ] Test admin dashboard: `http://localhost:8000/admin`
- [ ] Verify database seeded: `python cli.py stats` (should show 5+ accounts)
- [ ] Check all endpoints work: `/api/stats`, `/api/harvest`, `/api/get_cookies`, `/api/accounts`, `/api/validate`, `/api/export`

## 🚀 Deployment Options

### Option 1: Docker (Recommended)
```bash
cd /home/hatch/netflix-cookie-system
docker-compose up -d
# Access: http://localhost:8000
# Admin: http://localhost:8000/admin
```

### Option 2: VPS (Traditional)
```bash
# Copy zip to VPS
scp netflix-cookie-system.zip user@vps:/tmp/

# SSH into VPS
ssh user@vps

# Extract and deploy
cd /tmp && unzip netflix-cookie-system.zip
cd netflix-cookie-system
sudo bash deploy.sh

# Start services
systemctl start netflix-cookie-backend
systemctl start netflix-cookie-bot

# Check logs
journalctl -u netflix-cookie-backend -f
```

### Option 3: Cloud (AWS/GCP/Azure)
- Use Dockerfile to build image
- Push to container registry (ECR, GCR, ACR)
- Deploy to ECS/Cloud Run/ACI
- Use managed database (RDS/Cloud SQL)

## 🔧 Post-Deployment

### 1. Initialize Database
```bash
cd /opt/netflix-cookie-system  # or your app dir
source venv/bin/activate
python database/init_db.py
```

### 2. Configure Bot (Optional)
```bash
# Get bot token from @BotFather on Telegram
# Edit .env:
TELEGRAM_BOT_TOKEN=*** token>

# Start bot
systemctl start netflix-cookie-bot
```

### 3. Setup SSL (Recommended)
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo certbot renew --dry-run
```

### 4. Configure Proxy (Optional)
```bash
# Edit .env:
PROXY_LIST=http://proxy1:8080,http://proxy2:8080,http://proxy3:8080

# Restart backend
systemctl restart netflix-cookie-backend
```

### 5. Setup Monitoring (Optional)
```bash
# Install Prometheus node exporter
# Configure Grafana dashboard
# Add alerts for:
#   - Active cookies < 10
#   - Validation failure rate > 20%
#   - API response time > 2s
```

## 📊 Health Checks

### API Health
```bash
curl http://your-server:8000/api/stats
# Should return JSON with total_accounts, active_cookies, expired_cookies
```

### Admin Dashboard
```bash
curl http://your-server:8000/admin
# Should return HTML with dashboard
```

### Bot Health (if running)
```bash
# Check Telegram bot responds
# Send /start to your bot
# Should get welcome message
```

### Database Health
```bash
sqlite3 netflix_cookies.db "SELECT COUNT(*) FROM netflix_accounts;"
# Should show number of accounts
```

## 🔄 Maintenance

### Daily
- Validator cron runs automatically (2 AM)
- Check logs: `journalctl -u netflix-cookie-backend --since today`

### Weekly
- Review active vs expired ratio
- Export cookies: `python cli.py export --output weekly_export.json`
- Backup database: `cp netflix_cookies.db backups/$(date +%Y%m%d).db`

### Monthly
- Review proxy success rates (if using proxies)
- Check for Netflix API changes
- Update dependencies: `pip install --upgrade -r requirements.txt`

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check logs
journalctl -u netflix-cookie-backend -n 50

# Check port 8000 is free
lsof -i :8000

# Restart
systemctl restart netflix-cookie-backend
```

### Bot not responding
```bash
# Check logs
journalctl -u netflix-cookie-bot -n 50

# Verify bot token in .env
cat .env | grep TELEGRAM_BOT_TOKEN

# Restart
systemctl restart netflix-cookie-bot
```

### Database errors
```bash
# Re-initialize
python database/init_db.py

# Check file permissions
ls -lh netflix_cookies.db

# Backup and restore
cp netflix_cookies.db netflix_cookies.db.bak
python database/init_db.py
```

### High memory usage
```bash
# Check process
ps aux | grep python

# Restart backend (clears memory)
systemctl restart netflix-cookie-backend

# Consider upgrading VPS RAM if > 500 accounts
```

## 📈 Scaling Checklist

### 10-50 Accounts ✅
- SQLite database
- Single VPS (1GB RAM)
- No proxy rotation needed

### 100-1000 Accounts
- [ ] Upgrade to PostgreSQL
- [ ] VPS 2GB RAM minimum
- [ ] Enable proxy rotation
- [ ] Add Redis for rate limiting

### 1000+ Accounts
- [ ] Distributed architecture
- [ ] Multiple backend servers
- [ ] Load balancer (Nginx/HAProxy)
- [ ] Celery for async validation
- [ ] Monitoring (Prometheus + Grafana)
- [ ] Backup strategy (daily snapshots)

## 🎯 Success Metrics

- **Uptime:** > 99%
- **API Response Time:** < 500ms
- **Validation Success Rate:** > 80%
- **Active Cookies:** > 10 at all times
- **Bot Response Time:** < 2s

---

**Deployment Status:** Ready ✅  
**Test Coverage:** 7 unit tests + E2E ✅  
**Documentation:** Complete ✅  
**Production Ready:** Yes ✅
