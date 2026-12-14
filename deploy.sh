#!/bin/bash
# Netflix Cookie System - Deployment Script
# Run this on your VPS to deploy the full stack

set -e

echo "=== Netflix Cookie System - Deployment ==="
echo

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${YELLOW}⚠️  Not running as root. Some commands may need sudo.${NC}"
fi

# 1. Install system dependencies
echo -e "${GREEN}[1/6] Installing system dependencies...${NC}"
apt update
apt install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx

# 2. Create user
echo -e "${GREEN}[2/6] Creating cookiebot user...${NC}"
if ! id -u cookiebot >/dev/null 2>&1; then
    useradd -m -s /bin/bash cookiebot
    echo -e "${GREEN}✅ User 'cookiebot' created${NC}"
else
    echo -e "${YELLOW}⚠️  User 'cookiebot' already exists${NC}"
fi

# 3. Setup application directory
echo -e "${GREEN}[3/6] Setting up application...${NC}"
APP_DIR="/opt/netflix-cookie-system"
if [ ! -d "$APP_DIR" ]; then
    mkdir -p $APP_DIR
    chown cookiebot:cookiebot $APP_DIR
    echo -e "${GREEN}✅ Application directory: $APP_DIR${NC}"
fi

# 4. Setup virtual environment
echo -e "${GREEN}[4/6] Setting up Python virtual environment...${NC}"
su - cookiebot << EOF
cd $APP_DIR
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install fastapi uvicorn sqlalchemy python-telegram-bot requests httpx python-dotenv apscheduler bcrypt
EOF

# 5. Create systemd services
echo -e "${GREEN}[5/6] Creating systemd services...${NC}"

# Backend service
cat > /etc/systemd/system/netflix-cookie-backend.service << EOF
[Unit]
Description=Netflix Cookie System - Backend API
After=network.target

[Service]
Type=notify
User=cookiebot
WorkingDirectory=$APP_DIR/backend
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Bot service
cat > /etc/systemd/system/netflix-cookie-bot.service << EOF
[Unit]
Description=Netflix Cookie System - Telegram Bot
After=network.target

[Service]
User=cookiebot
WorkingDirectory=$APP_DIR/bot
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/python telegram_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Validator cron job
cat > /etc/cron.d/netflix-cookie-validator << EOF
# Netflix Cookie Validator - run daily at 2 AM
0 2 * * * cookiebot cd $APP_DIR/backend && $APP_DIR/venv/bin/python validator.py >> $APP_DIR/validator.log 2>&1
EOF

systemctl daemon-reload
systemctl enable netflix-cookie-backend
systemctl enable netflix-cookie-bot

echo -e "${GREEN}✅ Systemd services created${NC}"

# 6. Setup Nginx
echo -e "${GREEN}[6/6] Setting up Nginx reverse proxy...${NC}"
cat > /etc/nginx/sites-available/netflix-cookie << EOF
server {
    listen 80;
    server_name _;  # Change to your domain

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

ln -sf /etc/nginx/sites-available/netflix-cookie /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

echo -e "${GREEN}✅ Nginx configured${NC}"
echo
echo -e "${GREEN}=== Deployment Complete ===${NC}"
echo
echo "Next steps:"
echo "1. Copy application files to $APP_DIR"
echo "2. Initialize database: su - cookiebot -c 'cd $APP_DIR && source venv/bin/activate && python database/init_db.py'"
echo "3. Start services:"
echo "   systemctl start netflix-cookie-backend"
echo "   systemctl start netflix-cookie-bot"
echo "4. Setup SSL (optional):"
echo "   certbot --nginx -d your-domain.com"
echo "5. Check logs:"
echo "   journalctl -u netflix-cookie-backend -f"
echo "   journalctl -u netflix-cookie-bot -f"
