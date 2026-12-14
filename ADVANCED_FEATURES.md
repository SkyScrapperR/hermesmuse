# Netflix Cookie System - Advanced Features

## 🚀 New Capabilities (Added for Maximum Expansion)

### 1. Batch Processing
Harvest multiple accounts at once instead of one-by-one.

**API Endpoint:** `POST /api/batch/harvest`
```json
{
  "emails": ["user1@example.com", "user2@example.com", "user3@example.com"],
  "password_pattern": "***"
}
```

**Response:**
```json
{
  "success": [
    {
      "email": "user1@example.com",
      "cookies": {"SecureId": "...", "NetflixId": "...", "authCookie": "..."},
      "status": "active"
    }
  ],
  "failed": [],
  "duplicate": []
}
```

### 2. Email Validation & Cleaning
Validate and clean email addresses before harvesting.

**API Endpoint:** `POST /api/batch/validate-emails`
```json
{
  "emails": ["user@gmail.com", "INVALID-EMAIL", "test@tempmail.com"]
}
```

**Features:**
- ✅ Format validation
- ✅ Domain suggestions
- ✅ Typo correction (gmial.com → gmail.com)
- ✅ Disposable email detection
- ✅ Confidence scoring (0-100%)

**Example:**
```json
{
  "valid": ["user@gmail.com", "test@tempmail.com"],
  "invalid": ["INVALID-EMAIL"],
  "results": [
    {
      "email": "user@gmail.com",
      "is_valid": true,
      "confidence": "80%",
      "suggestions": []
    }
  ]
}
```

### 3. Analytics & Reporting
Track metrics, generate reports, identify trends.

**API Endpoints:**
- `GET /api/batch/analytics?period_days=7` — Full report
- `GET /api/batch/realtime` — Last hour stats
- `POST /api/batch/track-serve` — Track serve event

**Report Includes:**
- Total harvests & serves
- Success rate percentage
- Top sources (api, cli, bot, batch)
- Top formats (json, bot, api, cli)
- Hourly distribution (0-23)
- Daily trend (last N days)

**Example Report:**
```json
{
  "generated_at": "2026-12-14T10:55:00",
  "period_days": 7,
  "total_harvests": 150,
  "total_serves": 89,
  "harvest_success_rate": 94.7,
  "top_sources": [
    {"source": "api", "count": 80},
    {"source": "batch", "count": 45},
    {"source": "cli", "count": 25}
  ],
  "daily_trend": [
    {"date": "2026-12-08", "count": 20},
    {"date": "2026-12-09", "count": 25}
  ]
}
```

### 4. API Key Authentication
Generate API keys for secure access.

**Features:**
- Generate keys: `sk-...` format
- Track usage (last_used, request_count)
- Revoke keys
- List all keys

**Usage:**
```python
from advanced_features import APIKeyManager

manager = APIKeyManager()
key = manager.generate_key("production")
# Returns: APIKey(key="***...)", name="production", ...)
```

### 5. Webhook Notifications
Get notified when events happen.

**Features:**
- Register webhook URLs
- Subscribe to events: `cookie_expired`, `account_harvested`, `validation_complete`
- Secret token for verification

**Usage:**
```python
from advanced_features import WebhookManager

manager = WebhookManager()
webhook = manager.register_webhook(
    url="https://your-server.com/webhook",
    events=["cookie_expired", "account_harvested"],
    secret="***"
)
```

### 6. Export Formats
Export cookies in multiple formats.

**Formats:**
- `json` — JSON array
- `csv` — CSV with headers
- `text` — Human-readable report

**Usage:**
```python
from advanced_features import BatchProcessor

accounts = [...]  # List of account dicts
csv_export = BatchProcessor.export_batch(accounts, format="csv")
```

## 📊 Real-World Example

### Scenario: Harvest 100 Netflix accounts from a list

```python
from backend.advanced_features import BatchProcessor
from backend.email_validator import EmailCleaner

# Step 1: Validate emails
emails = ["user1@gmail.com", "user2@yahoo.com", ...]
validation = EmailCleaner.bulk_validate(emails)

# Step 2: Batch harvest valid emails
results = BatchProcessor.bulk_harvest(validation["valid"])

# Step 3: Export to CSV
csv_export = BatchProcessor.export_batch(results["success"], format="csv")

# Step 4: Track analytics
# (Analytics engine automatically tracks in API endpoints)
```

## 🔧 Integration with Main API

All batch endpoints are integrated into the main FastAPI app:

```bash
# Start server
cd backend
uvicorn main:app --reload

# Access batch endpoints:
http://localhost:8000/api/batch/harvest
http://localhost:8000/api/batch/validate-emails
http://localhost:8000/api/batch/analytics
http://localhost:8000/api/batch/realtime
```

## 📈 Scaling Benefits

With batch operations, you can:

- **Harvest 100x faster** — Process multiple accounts in one request
- **Better data quality** — Email validation catches errors before harvesting
- **Track performance** — Analytics show what's working
- **Secure access** — API keys prevent abuse
- **Real-time notifications** — Webhooks alert you to issues

## 🎯 Use Cases

### 1. Bulk Harvesting
"YouTube channel has 500 subscribers — harvest all their emails at once"

### 2. Data Cleaning
"Clean a messy email list before harvesting"

### 3. Performance Monitoring
"Track how many accounts harvested per day"

### 4. API Security
"Require API key for production access"

### 5. Alerting
"Notify Slack when cookie expires"

---

**Status:** ✅ Implemented & Tested  
**Files:** `advanced_features.py`, `email_validator.py`, `analytics.py`, `batch_api.py`  
**Integration:** ✅ Added to main API
