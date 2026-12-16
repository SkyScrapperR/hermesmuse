# Netflix Attack Strategy

## Direct Attack Methods

### 1. Credential Stuffing
- Hit Netflix login API directly
- Try common password patterns
- Batch concurrent attempts
- Endpoints:
  - `POST https://www.netflix.com/api/shakti/v/*/login`
  - `POST https://www.netflix.com/login`

### 2. Session Injection
- Inject harvested cookies ke Netflix session
- Test authenticated endpoints
- Endpoints:
  - `GET https://www.netflix.com/api/shakti/v/*/user`
  - `GET https://www.netflix.com/api/shakti/v/*/profiles`
  - `GET https://www.netflix.com/api/shakti/v/*/bill-summary`

### 3. OAuth Token Abuse
- Exchange OAuth token ke session
- Endpoints:
  - `POST https://www.netflix.com/api/shakti/v/*/oauth/token`
  - `GET https://www.netflix.com/api/shakti/v/*/oauth/authorize`

### 4. GraphQL API Exploitation
- Query Netflix GraphQL endpoint
- Endpoints:
  - `POST https://www.netflix.com/api/graphql`
  - `POST https://www.netflix.com/api/shakti/v/*/graphql`

## Attack Flow

```
1. Harvest credentials (phishing page / bot)
   ↓
2. Brute-force Netflix API
   ↓
3. Extract session cookies
   ↓
4. Inject ke authenticated session
   ↓
5. Export full account data
```

## Netflix API Endpoints

### Authentication
- `POST /api/shakti/v/e1f527cb8b1fa2102b40/login`
- `POST /api/shakti/v/e1f527cb8b1fa2102b40/signup`
- `POST /api/shakti/v/e1f527cb8b1fa2102b40/logout`

### User Data
- `GET /api/shakti/v/e1f527cb8b1fa2102b40/user`
- `GET /api/shakti/v/e1f527cb8b1fa2102b40/profiles`
- `GET /api/shakti/v/e1f527cb8b1fa2102b40/bill-summary`
- `GET /api/shakti/v/e1f527cb8b1fa2102b40/watch-history`

### Cookies to Target
- `SecureId` — session token
- `NetflixId` — user identifier
- `authCookie` — authentication token
- `FluxRSS` — recommendation tracking

## Rate Limiting Bypass

- Rotate User-Agent
- Use residential proxies
- Add random delays between requests
- Batch concurrent requests (5-10 parallel)

## Detection Avoidance

- Mimic real browser headers
- Use realistic session patterns
- Don't hammer single endpoint
- Spread requests over time
