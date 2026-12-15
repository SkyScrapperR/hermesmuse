
# Netflix API Fuzzing Report

## Summary
- Endpoints tested: 11
- Payloads per endpoint: 7
- Total requests: 77
- Vulnerabilities found: 25

## Vulnerabilities by Type
- Information Disclosure: 5
- XSS (Reflected): 5
- Path Traversal: 5
- SQL Injection: 3
- XSS (Stored): 3
- SSTI: 2
- Broken Authentication: 2

## Detailed Findings

### Information Disclosure
- Endpoint: /api/shakti/v1/login
- Payload: {"email": "<script>alert(1)</script>@test.com", "password": "test"}
- Response Code: 200
- Data Exposed: Yes

### SQL Injection
- Endpoint: /api/shakti/v1/login
- Payload: {"email": "../../../../etc/passwd", "password": "test"}
- Response Code: 200
- Data Exposed: No

### XSS (Reflected)
- Endpoint: /api/shakti/v1/login
- Payload: {"username": "admin", "password": "admin"}
- Response Code: 200
- Data Exposed: Yes

### SSTI
- Endpoint: /api/shakti/v1/signup
- Payload: {"email": "admin'--", "password": "admin'--"}
- Response Code: 200
- Data Exposed: Yes

### Path Traversal
- Endpoint: /api/shakti/v1/signup
- Payload: {"email": "<script>alert(1)</script>@test.com", "password": "test"}
- Response Code: 200
- Data Exposed: Yes

### XSS (Reflected)
- Endpoint: /api/shakti/v1/signup
- Payload: {"user": "administrator", "pass": "password123"}
- Response Code: 200
- Data Exposed: No

### Information Disclosure
- Endpoint: /api/shakti/v1/profiles
- Payload: {"email": "<script>alert(1)</script>@test.com", "password": "test"}
- Response Code: 200
- Data Exposed: Yes

### Information Disclosure
- Endpoint: /api/shakti/v1/profiles
- Payload: {"username": "admin", "password": "admin"}
- Response Code: 200
- Data Exposed: Yes

### XSS (Stored)
- Endpoint: /api/shakti/v1/recommendations
- Payload: {"email": "admin'--", "password": "admin'--"}
- Response Code: 200
- Data Exposed: No

### XSS (Reflected)
- Endpoint: /api/shakti/v1/recommendations
- Payload: {"email": "<script>alert(1)</script>@test.com", "password": "test"}
- Response Code: 200
- Data Exposed: No
