# Deploy ke Render / Railway

## Render.com (Recommended - Free Tier)

### Cara 1: Via Dashboard (Paling Gampang)
1. Buka https://render.com dan login/sign up
2. New → Web Service
3. Connect GitHub repo (atau upload zip)
4. Settings:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements-prod.txt`
   - **Start Command:** `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Plan:** Free
5. Deploy!

### Cara 2: Via render.yaml (Blueprint)
1. Push repo ke GitHub
2. Render → New → Blueprint
3. Connect repo → Render baca `render.yaml` otomatis
4. Deploy

### Cara 3: Via API pakai Personal Access Token
1. Buka https://dashboard.render.com/user/settings/api-keys
2. Create API Key
3. Pakai API:
```bash
curl -X POST https://api.render.com/v1/services \
  -H "Authorization: Bearer $RENDER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "netflix-cookie-system",
    "env": "python",
    "plan": "free",
    "repoUrl": "https://github.com/yourusername/netflix-cookie-system",
    "startCommand": "cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT"
  }'
```

---

## Railway.app (Alternatif - Free Tier Terbatas)

### Via Dashboard
1. Buka https://railway.app dan login
2. New Project → Deploy from GitHub repo
3. Settings:
   - **Build:** `pip install -r requirements-prod.txt`
   - **Start:** `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Deploy!

### Via CLI + Token
1. Install: `npm i -g @railway/cli`
2. Login: `railway login --browserless` (pakai token)
3. Init: `railway init`
4. Deploy: `railway up`

---

## Important Notes

### Database
- **Free tier:** SQLite cukup (persistent disk terbatas)
- **Production:** Upgrade ke PostgreSQL (Render/Railway keduanya offer free PostgreSQL)

### Backend Still Runs Locally
Deploy ini cuma frontend + API. Backend Python tetap bisa jalan lokal:
```bash
cd /home/hatch/netflix-cookie-system/backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Custom Domain
Render & Railway offer free custom domain:
- Render: `your-app.onrender.com`
- Railway: `your-app.up.railway.app`

Bisa pakai domain sendiri juga (Render/Railway support CNAME).

---

## Quick Deploy Command (Kalau Punya Token)

```bash
# Render
export RENDER_API_KEY="***"
curl -X POST https://api.render.com/v1/services \
  -H "Authorization: Bearer $RENDER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name":"netflix-cookie-system","env":"python","plan":"free","startCommand":"cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT"}'

# Railway
export RAILWAY_TOKEN="***"
railway login --token $RAILWAY_TOKEN
railway init
railway up
```
